package dev.porting.balance.guardian;

import com.mojang.serialization.MapCodec;
import dev.porting.balance.ComamigosBalance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.portal.DimensionTransition;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The crack. What slept in the stone leaves one where she dies, and it stays: on the other side is the place where the hearts are made, which is in no land at
 * all. There is another by the door of that place, and it gives back whoever goes through it to where they came from.
 */
public final class Rift extends Block {
    public static final ResourceKey<Level> FORGE = ResourceKey.create(Registries.DIMENSION, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "a_forja"));
    private static final MapCodec<Rift> CODEC = simpleCodec(Rift::new);
    private static final VoxelShape SHAPE = Block.box(5, 0, 5, 11, 16, 11);
    /** Where the seat stands. The place around it has been made twice: in a world where the first one was already set down, that one stays, with its own door. */
    private static final BlockPos SEAT = new BlockPos(0, 65, -2), DOOR = SEAT.offset(0, 1, 46), FIRST_DOOR = SEAT.offset(0, 1, 38);
    /** Under the lowest floor there is. */
    private static final int LOST = SEAT.getY() - 30;
    private static final String BACK = "comamigos_fenda", WAITS = "comamigos_fenda_ate";
    static final int HIGH = 4;

    public Rift(Properties p) { super(p); }

    @Override protected MapCodec<? extends Block> codec() { return CODEC; }
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return SHAPE; }
    @Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return Shapes.empty(); }

    @Override public void animateTick(BlockState s, Level l, BlockPos p, RandomSource r) {
        for (int i = 0; i < 3; i++) l.addParticle(r.nextInt(4) == 0 ? ParticleTypes.FLAME : ParticleTypes.REVERSE_PORTAL, p.getX() + 0.5 + r.nextGaussian() * 0.25, p.getY() + r.nextDouble(), p.getZ() + 0.5 + r.nextGaussian() * 0.25, r.nextGaussian() * 0.02, 0.01, r.nextGaussian() * 0.02);
        if (r.nextInt(90) == 0) l.playLocalSound(p, SoundEvents.RESPAWN_ANCHOR_AMBIENT, SoundSource.BLOCKS, 0.7f, 0.5f, false);
    }

    /** She leaves it open, as high as two men, on ground that holds it. */
    static void opens(ServerLevel level, Vec3 where) {
        BlockPos at = BlockPos.containing(where);
        int down = 0;
        while (down < 12 && level.getBlockState(at.below()).getCollisionShape(level, at.below()).isEmpty()) { at = at.below(); down++; }
        if (down == 12) {                                                          // she died over the edge of the world: the crack brings its own ground
            at = BlockPos.containing(where);
            for (BlockPos q : BlockPos.betweenClosed(at.offset(-2, -1, -2), at.offset(2, -1, 2))) if (level.getBlockState(q).canBeReplaced()) level.setBlockAndUpdate(q, Blocks.OBSIDIAN.defaultBlockState());
        }
        stands(level, at);
    }

    private static void stands(ServerLevel level, BlockPos at) {
        for (int i = 0; i < HIGH; i++) if (level.getBlockState(at.above(i)).canBeReplaced()) level.setBlockAndUpdate(at.above(i), Guardians.RIFT.get().defaultBlockState());
        level.sendParticles(ParticleTypes.REVERSE_PORTAL, at.getX() + 0.5, at.getY() + 2, at.getZ() + 0.5, 260, 0.5, 1.6, 0.5, 0.4);
        level.playSound(null, at, SoundEvents.END_PORTAL_SPAWN, SoundSource.BLOCKS, 2f, 0.6f);
    }

    @Override protected void entityInside(BlockState s, Level l, BlockPos p, Entity e) {
        if (!(e instanceof ServerPlayer who) || who.isPassenger() || who.isSpectator() || who.isOnPortalCooldown()) return;
        ServerLevel from = who.serverLevel();
        if (who.getPersistentData().getLong(WAITS) > from.getServer().overworld().getGameTime()) return;
        who.getPersistentData().putLong(WAITS, from.getServer().overworld().getGameTime() + 60);
        if (from.dimension() == FORGE) { leaves(who); return; }
        ServerLevel to = from.getServer().getLevel(FORGE);
        if (to == null) return;
        ready(to);
        CompoundTag back = new CompoundTag();
        Vec3 side = who.position().subtract(Vec3.atBottomCenterOf(p)).multiply(1, 0, 1);
        side = side.lengthSqr() < 1e-4 ? new Vec3(0, 0, 1) : side.normalize();
        Vec3 near = Vec3.atBottomCenterOf(p).add(side.scale(1.6));
        if (!from.noCollision(who.getDimensions(who.getPose()).makeBoundingBox(near.x, who.getY(), near.z))) near = Vec3.atBottomCenterOf(p);
        back.putString("in", from.dimension().location().toString());
        back.putDouble("x", near.x);
        back.putDouble("y", who.getY());
        back.putDouble("z", near.z);
        who.getPersistentData().put(BACK, back);
        from.playSound(null, p, SoundEvents.PORTAL_TRAVEL, SoundSource.PLAYERS, 0.5f, 0.6f);
        who.changeDimension(new DimensionTransition(to, Vec3.atBottomCenterOf(door(to)).add((who.getRandom().nextDouble() - 0.5) * 3, 0, -2.5), Vec3.ZERO, 180, 0, DimensionTransition.DO_NOTHING));
        who.resetFallDistance();
    }

    /** To where they came in by; who has no such place goes to where they would wake. */
    private static void leaves(ServerPlayer who) {
        CompoundTag back = who.getPersistentData().getCompound(BACK);
        ResourceLocation in = ResourceLocation.tryParse(back.getString("in"));
        ServerLevel to = in == null || back.isEmpty() ? null : who.server.getLevel(ResourceKey.create(Registries.DIMENSION, in));
        who.changeDimension(to == null ? who.findRespawnPositionAndUseSpawnBlock(true, DimensionTransition.DO_NOTHING)
                : new DimensionTransition(to, new Vec3(back.getDouble("x"), back.getDouble("y"), back.getDouble("z")), Vec3.ZERO, who.getYRot(), 0, DimensionTransition.DO_NOTHING));
        who.resetFallDistance();
    }

    /** The place is set down the first time somebody goes there. */
    private static void ready(ServerLevel level) {
        if (level.getBlockState(SEAT).is(Guardians.SEAT_FORGE.get())) {
            if (level.players().isEmpty() && level.getBlockEntity(SEAT) instanceof Seat s) s.kindles();
            return;
        }
        var made = level.getStructureManager().get(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "moradas/nave"));
        if (made.isEmpty()) return;
        var seats = made.get().filterBlocks(BlockPos.ZERO, new StructurePlaceSettings(), Guardians.SEAT_FORGE.get());
        if (seats.isEmpty()) return;
        BlockPos corner = SEAT.subtract(seats.getFirst().pos());
        made.get().placeInWorld(level, corner, corner, new StructurePlaceSettings().setKnownShape(true), level.random, Block.UPDATE_CLIENTS);
        stands(level, DOOR);
    }

    private static BlockPos door(ServerLevel level) { return level.getBlockState(DOOR).is(Guardians.RIFT.get()) ? DOOR : FIRST_DOOR; }

    /** Nobody builds there, and nobody breaks it: the place is not theirs. What falls out of it comes back in. */
    public static void listen(net.neoforged.bus.api.IEventBus bus) {
        bus.addListener(net.neoforged.neoforge.event.level.BlockEvent.BreakEvent.class, e -> { if (holds(e.getLevel(), e.getPlayer())) e.setCanceled(true); });
        bus.addListener(net.neoforged.neoforge.event.level.BlockEvent.EntityPlaceEvent.class, e -> { if (e.getEntity() instanceof Player p && holds(e.getLevel(), p)) e.setCanceled(true); });
        bus.addListener(net.neoforged.neoforge.event.entity.living.MobSpawnEvent.PositionCheck.class, e -> {      // other mods put creatures of theirs in every land there is
            var why = e.getSpawnType();
            if (e.getLevel().getLevel().dimension() == FORGE && (why == net.minecraft.world.entity.MobSpawnType.NATURAL || why == net.minecraft.world.entity.MobSpawnType.CHUNK_GENERATION))
                e.setResult(net.neoforged.neoforge.event.entity.living.MobSpawnEvent.PositionCheck.Result.FAIL);
        });
        bus.addListener(net.neoforged.neoforge.event.level.ExplosionEvent.Detonate.class, e -> { if (e.getLevel().dimension() == FORGE) e.getAffectedBlocks().clear(); });
        bus.addListener(net.neoforged.neoforge.event.tick.EntityTickEvent.Post.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p && p.level().dimension() == FORGE && p.getY() < LOST) {
                BlockPos door = door(p.serverLevel());
                p.teleportTo(door.getX() + 0.5, door.getY(), door.getZ() - 2.5);
                p.resetFallDistance();
            }
        });
    }

    private static boolean holds(net.minecraft.world.level.LevelAccessor l, Player p) { return l instanceof Level level && level.dimension() == FORGE && !p.isCreative(); }

    /** The stone that fell opens: what slept in it comes out. */
    public static void wakes(ServerLevel level, Vec3 at) {
        Guardian g = Guardians.STONE.get().create(level);
        if (g == null) return;
        Player whom = level.getNearestPlayer(at.x, at.y, at.z, 60, q -> !q.isSpectator());
        if (whom != null) {                                                        // on their side of it: where the stone stood another of its own pillars grows
            Vec3 to = whom.position().subtract(at).multiply(1, 0, 1), one = at.add(to.normalize().scale(Math.min(6, to.length())));
            BlockPos q = BlockPos.containing(one);
            for (int i = 2; i > -4; i--) if (level.getBlockState(q.above(i)).isAir() && level.getBlockState(q.above(i - 1)).isFaceSturdy(level, q.above(i - 1), net.minecraft.core.Direction.UP)) { at = new Vec3(one.x, q.getY() + i, one.z); break; }
        }
        BlockPos b = BlockPos.containing(at);
        int down = 0;
        while (down < 10 && level.getBlockState(b.below()).getCollisionShape(level, b.below()).isEmpty()) { b = b.below(); down++; }
        if (down == 10) b = BlockPos.containing(at);
        Player p = level.getNearestPlayer(b.getX(), b.getY(), b.getZ(), 60, q -> !q.isSpectator());
        float yaw = p == null ? 0 : (float) (net.minecraft.util.Mth.atan2(p.getZ() - b.getZ() - 0.5, p.getX() - b.getX() - 0.5) * net.minecraft.util.Mth.RAD_TO_DEG) - 90;
        g.moveTo(b.getX() + 0.5, b.getY(), b.getZ() + 0.5, yaw, 0);
        g.settle(b, yaw, null);
        g.borns();
        level.addFreshEntity(g);
    }
}
