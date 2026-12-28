package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.zip.GZIPInputStream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.registries.DeferredBlock;

/**
 * The great forms of the lair, from Toca to Trono: a sculpture that fills many blocks (looks3d/covil.py --export; the altars: altares_pecas.py --export). The Coração de Brasa
 * stands in the middle of its floor and every other block of it is a PartBlock, whose state says which piece it is and which way the whole
 * looks. The file has, for each block, a 4x4x4 mask of what is solid, its light, and what is seen of it (client.LairClient draws that).
 */
public final class LairForm {
    /** One face: corners in px inside the block, direction (east, west, up, down, south, north), material, shade 0-15. */
    public record Quad(byte x0, byte y0, byte z0, byte x1, byte y1, byte z1, byte dir, byte mat, byte shade) {}

    public final int wide, high;
    private final long[] solid;
    private final byte[] light;

    private static final LairForm[][] FORMS = new LairForm[Kin.values().length][6];
    static final java.util.Map<Kin, List<DeferredBlock<PartBlock>>> PARTS = new java.util.EnumMap<>(Kin.class);
    private static final Long2ObjectOpenHashMap<VoxelShape> SHAPES = new Long2ObjectOpenHashMap<>();
    private static Kin whose;
    private static int making;                                                       // the form of the block being built: its properties depend on it

    private LairForm(DataInputStream in) throws IOException {
        wide = in.readByte();
        high = in.readByte();
        int n = wide * high * wide;
        solid = new long[n];
        light = new byte[n];
        for (int i = 0; i < n; i++) {
            solid[i] = in.readLong();
            light[i] = in.readByte();
        }
    }

    private static DataInputStream open(String name) throws IOException {
        InputStream in = LairForm.class.getResourceAsStream("/assets/" + ComamigosBalance.MOD_ID + "/lair/" + name + ".bin");
        if (in == null) throw new IOException("missing lair form " + name);
        return new DataInputStream(new BufferedInputStream(new GZIPInputStream(in)));
    }

    public static synchronized LairForm of(Kin kin, int form) {
        LairForm[] mine = FORMS[kin.ordinal()];
        if (mine[form] == null)
            try (DataInputStream in = open(kin.file(form))) {
                mine[form] = new LairForm(in);
            } catch (IOException e) {
                throw new IllegalStateException(e);
            }
        return mine[form];
    }

    /** What is seen of a sculpture, block by block. */
    public static Quad[][] quads(String name) {
        try (DataInputStream in = open(name)) {
            Quad[][] out = new Quad[of(in)][];
            for (int n = in.readInt(); n > 0; n--) {
                int at = in.readShort();
                Quad[] q = new Quad[in.readInt()];
                byte[] b = new byte[8];
                for (int i = 0; i < q.length; i++) {
                    in.readFully(b);
                    q[i] = new Quad(b[0], b[1], b[2], b[3], b[4], b[5], b[6], (byte) (b[7] >> 4 & 15), (byte) (b[7] & 15));
                }
                out[at] = q;
            }
            return out;
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    private static int of(DataInputStream in) throws IOException { return new LairForm(in).solid.length; }

    public int index(int x, int y, int z) { return (x * high + y) * wide + z; }

    // ---- turning: 0 = looks south, then clockwise
    public static int turns(Direction facing) { return facing.get2DDataValue(); }

    static BlockPos turn(int x, int y, int z, int turns) {
        for (int i = 0; i < turns; i++) { int t = x; x = -z; z = t; }
        return new BlockPos(x, y, z);
    }

    // ---- the blocks
    static void register(Kin kin) {
        List<DeferredBlock<PartBlock>> mine = new java.util.ArrayList<>();
        PARTS.put(kin, mine);
        for (int f = 2; f <= 5; f++) {
            int form = f;
            mine.add(Lair.BLOCKS.registerBlock(kin.part + f, p -> { whose = kin; making = form; return new PartBlock(p, kin, form); },
                    BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(5f, 1200f).sound(Lair.sound(kin)).noOcclusion().noLootTable().dynamicShape()
                            .pushReaction(net.minecraft.world.level.material.PushReaction.BLOCK).isValidSpawn((s, l, p, t) -> false)
                            .isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false).isRedstoneConductor((s, l, p) -> false)
                            .lightLevel(s -> ((PartBlock) s.getBlock()).light(s))));
        }
    }

    /** The state of each block of a form around its heart, but the heart itself. y < 0: every layer. */
    static void each(Kin kin, int form, BlockPos heart, Direction facing, int onlyY, java.util.function.BiConsumer<BlockPos, BlockState> f) {
        LairForm m = of(kin, form);
        PartBlock b = PARTS.get(kin).get(form - 2).get();
        int half = m.wide / 2;
        for (int y = Math.max(0, onlyY); y < (onlyY < 0 ? m.high : Math.min(m.high, onlyY + 1)); y++)
            for (int x = 0; x < m.wide; x++)
                for (int z = 0; z < m.wide; z++)
                    if (m.solid[m.index(x, y, z)] != 0 && (y > 0 || x != half || z != half))
                        f.accept(heart.offset(turn(x - half, y, z - half, turns(facing))),
                                b.defaultBlockState().setValue(b.x, x).setValue(b.y, y).setValue(b.z, z).setValue(PartBlock.FACING, facing));
    }

    /** The first block that is in the way of a form, or null. */
    static BlockPos obstacle(Level l, Kin kin, int form, BlockPos heart, Direction facing) {
        BlockPos[] bad = {null};
        each(kin, form, heart, facing, -1, (at, s) -> {
            if (bad[0] != null) return;
            BlockState now = l.getBlockState(at);
            if (l.isOutsideBuildHeight(at) || !now.canBeReplaced() && !(now.getBlock() instanceof PartBlock p && p.kin == kin && heart.equals(p.heart(at, now)))) bad[0] = at;
        });
        return bad[0];
    }

    /** Takes away every block that belongs to this heart. */
    static void clear(Level l, BlockPos heart, Kin kin) {
        for (BlockPos at : BlockPos.betweenClosed(heart.offset(-5, 0, -5), heart.offset(5, 11, 5))) {
            BlockState s = l.getBlockState(at);
            if (s.getBlock() instanceof PartBlock p && p.kin == kin && heart.equals(p.heart(at, s))) l.setBlock(at, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16 | 32);
        }
    }

    /** The solid part of one block of a form. */
    static VoxelShape shape(Kin kin, int form, int x, int y, int z, Direction facing) {
        LairForm m = of(kin, form);
        long bits = m.solid[m.index(x, y, z)];
        int turns = turns(facing);
        long key = bits * 31 + turns;
        synchronized (SHAPES) {
            return SHAPES.computeIfAbsent(key, k -> {
                VoxelShape out = Shapes.empty();
                for (int j = 0; j < 4; j++)
                    for (int i = 0; i < 4; i++) {
                        int from = -1;
                        for (int n = 0; n <= 4; n++) {                               // runs along z, then turned
                            boolean on = n < 4 && (bits >>> (i * 16 + j * 4 + n) & 1) != 0;
                            if (on && from < 0) from = n;
                            if (on || from < 0) continue;
                            double x0 = i * 4 - 8, x1 = x0 + 4, z0 = from * 4 - 8, z1 = n * 4 - 8;
                            for (int t = 0; t < turns; t++) { double a = x0, b = x1; x0 = -z1; x1 = -z0; z0 = a; z1 = b; }
                            out = Shapes.joinUnoptimized(out, Block.box(x0 + 8, j * 4, z0 + 8, x1 + 8, j * 4 + 4, z1 + 8), BooleanOp.OR);
                            from = -1;
                        }
                    }
                return out.optimize();
            });
        }
    }

    static int light(Kin kin, int form, int x, int y, int z) {
        LairForm m = of(kin, form);
        return m.light[m.index(x, y, z)];
    }

    public static final class PartBlock extends Block {
        public static final net.minecraft.world.level.block.state.properties.DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
        public final Kin kin;
        public final int form;
        IntegerProperty x, y, z;

        PartBlock(Properties p, Kin kin, int form) {
            super(p);
            this.kin = kin;
            this.form = form;
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.SOUTH));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            LairForm m = of(whose, making);
            x = IntegerProperty.create("x", 0, m.wide - 1);
            y = IntegerProperty.create("y", 0, m.high - 1);
            z = IntegerProperty.create("z", 0, m.wide - 1);
            b.add(FACING, x, y, z);
        }

        int light(BlockState s) { return LairForm.light(whose, making, s.getValue(x), s.getValue(y), s.getValue(z)); }

        public int cell(BlockState s) { return of(kin, form).index(s.getValue(x), s.getValue(y), s.getValue(z)); }

        BlockPos heart(BlockPos at, BlockState s) {
            int half = of(kin, form).wide / 2;
            BlockPos d = turn(s.getValue(x) - half, s.getValue(y), s.getValue(z) - half, turns(s.getValue(FACING)));
            return at.offset(-d.getX(), -d.getY(), -d.getZ());
        }

        @Override
        public String getDescriptionId() { return Lair.core(kin).getDescriptionId(); }

        @Override
        protected RenderShape getRenderShape(BlockState s) { return RenderShape.MODEL; }

        @Override
        protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return shape(kin, form, s.getValue(x), s.getValue(y), s.getValue(z), s.getValue(FACING));
        }

        @Override
        protected VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos p) { return Shapes.empty(); }

        @Override
        protected boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) { return true; }

        @Override
        protected boolean isPathfindable(BlockState s, PathComputationType t) { return false; }

        @Override
        public ItemStack getCloneItemStack(LevelReader l, BlockPos pos, BlockState s) { return new ItemStack(Lair.core(kin)); }

        @Override
        protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player who, BlockHitResult hit) {
            return Lair.touch(l, heart(pos, s), who, ItemStack.EMPTY);
        }

        @Override
        protected ItemInteractionResult useItemOn(ItemStack st, BlockState s, Level l, BlockPos pos, Player who, InteractionHand hand, BlockHitResult hit) {
            if (!(st.getItem() instanceof LairPiece) && !(kin == Kin.DRACONIC && LairCall.bone(st))) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
            Lair.touch(l, heart(pos, s), who, st);
            return ItemInteractionResult.sidedSuccess(l.isClientSide);
        }

        /** Break any of it and the whole of it comes down, giving the heart back. */
        @Override
        public BlockState playerWillDestroy(Level l, BlockPos pos, BlockState s, Player who) {
            BlockPos h = heart(pos, s);
            if (!l.isClientSide && l.getBlockState(h).is(Lair.core(kin))) l.destroyBlock(h, !who.isCreative(), who);
            return super.playerWillDestroy(l, pos, s, who);
        }

        @Override
        protected void onRemove(BlockState s, Level l, BlockPos pos, BlockState now, boolean moved) {
            super.onRemove(s, l, pos, now, moved);
            if (l.isClientSide || Lair.shaping || now.getBlock() instanceof PartBlock) return;
            BlockPos h = heart(pos, s);
            if (l.getBlockState(h).is(Lair.core(kin))) l.destroyBlock(h, true);
        }

        @Override
        public void animateTick(BlockState s, Level l, BlockPos pos, RandomSource r) {
            if (s.getLightEmission() < 11 || r.nextInt(kin == Kin.DRACONIC ? 24 : 48) != 0) return;
            l.addParticle(kin != Kin.DRACONIC ? kin.spark : r.nextInt(4) == 0 ? ParticleTypes.LAVA : ParticleTypes.SMALL_FLAME, pos.getX() + r.nextDouble(), pos.getY() + 0.3 + r.nextDouble() * 0.7, pos.getZ() + r.nextDouble(), 0, 0.01, 0);
        }
    }
}
