package dev.porting.balance.guardian;

import com.mojang.serialization.MapCodec;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Where a guardian stands when nobody is there. Unseen, buried in the floor of his place: it brings him when somebody comes near, forgets him when
 * everybody leaves, and remembers forever that he fell. When he falls the place answers: the flame of the tower goes out.
 */
public final class Seat extends BlockEntity {
    static final double CALLS = 96, FORGETS = 128;
    private Guardian guardian;
    private boolean fallen;
    private long fell;                                                            // when that was
    private int spring;                                                           // how far the thaw has gone, in thirds of a block
    private int dims;                                                             // ticks until the lights go out

    public Seat(BlockPos pos, BlockState state) { super(Guardians.SEAT_TYPE.get(), pos, state); }

    private boolean knight() { return getBlockState().is(Guardians.SEAT_KNIGHT.get()); }
    private boolean straw() { return getBlockState().is(Guardians.SEAT_STRAW.get()); }
    private boolean king() { return getBlockState().is(Guardians.SEAT_KING.get()); }
    private boolean crowned() { return getBlockState().is(Guardians.SEAT_CROWNED.get()); }

    static void tick(Level l, BlockPos pos, BlockState state, Seat seat) {
        ServerLevel level = (ServerLevel) l;
        if (seat.dims > 0 && --seat.dims == 0) seat.dim(level);
        if (seat.spring > 0 && seat.spring < 90 && ++seat.spring % 3 == 0) {
            if (seat.king()) seat.fills(level, seat.spring / 3);
            else if (seat.straw()) seat.reaps(level, seat.spring / 3);
            else seat.thaw(level, seat.spring / 3);
        }
        if (seat.fallen || level.getGameTime() % 20 != (pos.hashCode() & 15)) return;
        Guardian g = seat.guardian;
        if (g != null && g.isRemoved()) g = seat.guardian = null;
        double near = Double.MAX_VALUE;
        for (var p : level.players()) if (!p.isSpectator()) near = Math.min(near, p.distanceToSqr(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5));
        if (g == null) {
            if (near > CALLS * CALLS || level.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) return;
            g = (seat.knight() ? Guardians.KNIGHT : seat.crowned() ? Guardians.CROWNED : seat.straw() ? Guardians.STRAW : seat.king() ? Guardians.KING : state.is(Guardians.SEAT_SKY.get()) ? Guardians.SKY : state.is(Guardians.SEAT_FORGE.get()) ? Guardians.FORGE : Guardians.RINGER).get().create(level);
            if (g == null) return;
            float yaw = state.getValue(BlockStateProperties.HORIZONTAL_FACING).toYRot();
            g.moveTo(pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5, yaw, 0);
            g.settle(pos.above(), yaw, seat);
            if (level.addFreshEntity(g)) seat.guardian = g;
        } else if (near > FORGETS * FORGETS && g.idle()) {
            g.discard();
            seat.guardian = null;
        }
    }

    void fallen(Guardian who) {
        fallen = true;
        fell = level == null ? 0 : level.getGameTime();
        guardian = null;
        dims = 150;
        setChanged();
    }

    /** Only the Forge: the fire under her never goes out whole. Three days after she fell it takes again, for who was not there. */
    void kindles() {
        if (!fallen || level == null || level.getGameTime() - fell < 72000) return;
        fallen = false;
        setChanged();
    }

    /** What they asked of him comes at last, from where he lies to the edge of the ring: the snow goes, the ground is green, something flowers. */
    private void thaw(ServerLevel level, int r) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        Block[] bloom = {Blocks.SHORT_GRASS, Blocks.SHORT_GRASS, Blocks.SHORT_GRASS, Blocks.DANDELION, Blocks.AZURE_BLUET, Blocks.OXEYE_DAISY, Blocks.CORNFLOWER};
        for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
            double d = Math.sqrt(dx * dx + dz * dz);
            if (d > r || d <= r - 1) continue;
            for (int y = 14; y >= -4; y--) {
                p.setWithOffset(worldPosition, dx, y, dz);
                if (!level.isLoaded(p)) break;
                BlockState s = level.getBlockState(p), over = level.getBlockState(p.above());
                if (s.is(Blocks.SNOW)) level.setBlock(p, Blocks.AIR.defaultBlockState(), 2);
                else if (s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.PACKED_ICE) || s.is(Blocks.POWDER_SNOW)) {
                    boolean open = over.isAir();
                    level.setBlock(p, (y > 2 ? Blocks.MOSS_BLOCK : open ? Blocks.GRASS_BLOCK : Blocks.DIRT).defaultBlockState(), 2);
                    if (open && y <= 2 && level.random.nextInt(5) == 0) level.setBlock(p.above(), bloom[level.random.nextInt(bloom.length)].defaultBlockState(), 2);
                }
            }
            if (level.random.nextInt(4) == 0) level.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX() + 0.5, worldPosition.getY() + 1.6, p.getZ() + 0.5, 1, 0.3, 0.3, 0.3, 0);
        }
        if (r % 4 == 1) level.playSound(null, worldPosition, SoundEvents.GRASS_PLACE, SoundSource.BLOCKS, 2f, 0.7f);
    }

    /** He watched it for somebody, and now it can be had: what was left standing dry turns to ripe wheat, from where he stood to the fence. */
    private void reaps(ServerLevel level, int r) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
            double d = Math.sqrt(dx * dx + dz * dz);
            if (d > r || d <= r - 1) continue;
            for (int y = 5; y >= -3; y--) {
                p.setWithOffset(worldPosition, dx, y, dz);
                if (!level.isLoaded(p)) break;
                BlockState s = level.getBlockState(p);
                if (!s.is(Blocks.WHEAT)) continue;
                level.setBlock(p, s.setValue(net.minecraft.world.level.block.CropBlock.AGE, 7), 2);
                if (level.random.nextInt(6) == 0) level.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX() + 0.5, p.getY() + 0.8, p.getZ() + 0.5, 1, 0.3, 0.2, 0.3, 0);
                break;
            }
        }
        if (r % 4 == 1) level.playSound(null, worldPosition, SoundEvents.CROP_BREAK, SoundSource.BLOCKS, 2f, 0.6f);
    }

    /** What they carried him so far to find: the water comes back to the well, a hand deep, and no further than the first step. */
    private void fills(ServerLevel level, int r) {
        if (r > 16) return;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
            double d = Math.sqrt(dx * dx + dz * dz);
            if (d > r || d <= r - 1 || d > 15.2) continue;
            p.setWithOffset(worldPosition, dx, 1, dz);
            if (!level.isLoaded(p) || !level.getBlockState(p).isAir() || !level.getBlockState(p.below()).isFaceSturdy(level, p.below(), net.minecraft.core.Direction.UP)) continue;
            boolean kept = true;                                                  // never where it would run away
            for (var side : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                BlockPos q = p.relative(side);
                if (Math.hypot(q.getX() - worldPosition.getX(), q.getZ() - worldPosition.getZ()) > 15.2 && level.getBlockState(q).getCollisionShape(level, q).isEmpty() && !level.getBlockState(q).is(Blocks.WATER)) kept = false;
            }
            if (!kept) continue;
            level.setBlock(p, Blocks.WATER.defaultBlockState(), 2);
            if (level.random.nextInt(4) == 0) level.sendParticles(ParticleTypes.SPLASH, p.getX() + 0.5, p.getY() + 1, p.getZ() + 0.5, 4, 0.3, 0.1, 0.3, 0.05);
        }
        if (r % 4 == 1) level.playSound(null, worldPosition, SoundEvents.WATER_AMBIENT, SoundSource.BLOCKS, 3f, 0.8f);
    }

    /** The last flame: every fire of the tower, from the top to the ground. */
    private void dim(ServerLevel level) {
        if (crowned() || straw() || king()) spring = 1;
        if (!knight()) return;
        List<BlockPos> fires = new ArrayList<>();
        for (BlockPos p : BlockPos.betweenClosed(worldPosition.offset(-26, -4, -26), worldPosition.offset(26, 40, 26))) {
            if (!level.isLoaded(p)) continue;
            BlockState s = level.getBlockState(p);
            if (s.is(Blocks.FIRE) || s.is(Blocks.SHROOMLIGHT) || s.hasProperty(BlockStateProperties.LIT) && s.getValue(BlockStateProperties.LIT) && s.is(net.minecraft.tags.BlockTags.CAMPFIRES)) fires.add(p.immutable());
        }
        for (BlockPos p : fires) {
            BlockState s = level.getBlockState(p);
            level.setBlock(p, s.is(Blocks.FIRE) ? Blocks.AIR.defaultBlockState() : s.is(Blocks.SHROOMLIGHT) ? Blocks.BASALT.defaultBlockState() : s.setValue(BlockStateProperties.LIT, false), 3);
            level.sendParticles(ParticleTypes.LARGE_SMOKE, p.getX() + 0.5, p.getY() + 0.6, p.getZ() + 0.5, 6, 0.3, 0.3, 0.3, 0.01);
        }
        if (!fires.isEmpty()) level.playSound(null, fires.get(fires.size() / 2), SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 4f, 0.5f);
    }

    @Override protected void saveAdditional(CompoundTag tag, HolderLookup.Provider r) {
        super.saveAdditional(tag, r);
        if (fallen) tag.putBoolean("Fallen", true);
        if (fallen) tag.putLong("Fell", fell);
    }

    @Override protected void loadAdditional(CompoundTag tag, HolderLookup.Provider r) {
        super.loadAdditional(tag, r);
        fallen = tag.getBoolean("Fallen");
        fell = tag.getLong("Fell");
    }

    @Override public void setRemoved() {
        super.setRemoved();
        if (guardian != null && !guardian.isRemoved() && level != null && !level.isClientSide && guardian.idle()) guardian.discard();
    }

    public static final class SeatBlock extends BaseEntityBlock {
        private static final MapCodec<SeatBlock> CODEC = simpleCodec(SeatBlock::new);

        public SeatBlock(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(BlockStateProperties.HORIZONTAL_FACING, net.minecraft.core.Direction.SOUTH));
        }

        @Override protected MapCodec<? extends BaseEntityBlock> codec() { return CODEC; }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(BlockStateProperties.HORIZONTAL_FACING); }
        @Override protected BlockState rotate(BlockState s, net.minecraft.world.level.block.Rotation r) { return s.setValue(BlockStateProperties.HORIZONTAL_FACING, r.rotate(s.getValue(BlockStateProperties.HORIZONTAL_FACING))); }
        @Override protected BlockState mirror(BlockState s, net.minecraft.world.level.block.Mirror m) { return s.rotate(m.getRotation(s.getValue(BlockStateProperties.HORIZONTAL_FACING))); }
        @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) { return new Seat(pos, state); }
        @Override protected RenderShape getRenderShape(BlockState s) { return RenderShape.MODEL; }
        @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return Shapes.block(); }
        @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level l, BlockState s, BlockEntityType<T> t) {
            return l.isClientSide ? null : createTickerHelper(t, Guardians.SEAT_TYPE.get(), Seat::tick);
        }
    }
}
