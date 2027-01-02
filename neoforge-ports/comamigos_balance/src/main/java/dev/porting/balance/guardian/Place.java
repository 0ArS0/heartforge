package dev.porting.balance.guardian;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Arrays;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;

/**
 * Where a guardian lives: one large template set into the land. The game's own ways of fitting a structure work on its square box and leave straight
 * walls by a lake; here the ground runs out of the round edge of the template in a slope, up or down, until it meets the land.
 */
public class Place extends Structure {
    public static final MapCodec<Place> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(settingsCodec(i), ResourceLocation.CODEC.fieldOf("template").forGetter(s -> s.template),
            Codec.INT.optionalFieldOf("floor").forGetter(s -> s.floor), Codec.INT.optionalFieldOf("sunk", 0).forGetter(s -> s.sunk)).apply(i, Place::new));
    /** How far the slope goes beyond the template. */
    private static final int SKIRT = 18;

    private final ResourceLocation template;
    /** Fixed height of the lowest layer, for what stands in the water of a marsh; without it the place follows the land. */
    private final Optional<Integer> floor;
    /** How many layers of the template are under the ground. */
    private final int sunk;

    public Place(StructureSettings settings, ResourceLocation template, Optional<Integer> floor, int sunk) {
        super(settings);
        this.template = template;
        this.floor = floor;
        this.sunk = sunk;
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext c) {
        int x = c.chunkPos().getMiddleBlockX(), z = c.chunkPos().getMiddleBlockZ(), sea = c.chunkGenerator().getSeaLevel(), deep = 0;
        int[] h = new int[9];
        for (int i = 0; i < 9; i++) {
            h[i] = c.chunkGenerator().getFirstOccupiedHeight(x + (i % 3 - 1) * 26, z + (i / 3 - 1) * 26, Heightmap.Types.OCEAN_FLOOR_WG, c.heightAccessor(), c.randomState());
            if (h[i] < sea - 4) deep++;
        }
        Arrays.sort(h);
        int y = floor.orElse(h[4]);
        // not in a lake, not on the side of a mountain
        if (deep > 2 || h[7] - h[1] > 16 || Math.abs(h[4] - y) > 7 || floor.isEmpty() && y < sea - 1) return Optional.empty();
        Rotation turn = Rotation.getRandom(c.random());
        return Optional.of(new GenerationStub(new BlockPos(x, y, z), b -> b.addPiece(new Piece(c.structureTemplateManager(), template, new BlockPos(x, y, z), turn, floor.isPresent(), sunk))));
    }

    @Override
    public StructureType<?> type() {
        return Guardians.PLACE.get();
    }

    public static class Piece extends StructurePiece {
        private final StructureTemplate template;
        private final ResourceLocation name;
        private final BlockPos centre;
        private final Rotation turn;
        private final boolean marsh;
        private final int half, sunk;

        Piece(StructureTemplateManager m, ResourceLocation name, BlockPos centre, Rotation turn, boolean marsh, int sunk) {
            super(Guardians.PLACE_PIECE.get(), 0, box(m.getOrCreate(name), centre, sunk));
            this.template = m.getOrCreate(name);
            this.name = name;
            this.centre = centre;
            this.turn = turn;
            this.marsh = marsh;
            this.sunk = sunk;
            this.half = template.getSize().getX() / 2;
        }

        public Piece(StructurePieceSerializationContext c, CompoundTag t) {
            this(c.structureTemplateManager(), ResourceLocation.parse(t.getString("Template")), new BlockPos(t.getInt("CX"), t.getInt("CY"), t.getInt("CZ")),
                    Rotation.valueOf(t.getString("Turn")), t.getBoolean("Marsh"), t.getInt("Sunk"));
        }

        private static BoundingBox box(StructureTemplate t, BlockPos c, int sunk) {
            int r = t.getSize().getX() / 2 + SKIRT;
            return new BoundingBox(c.getX() - r, c.getY() - Math.max(8, sunk), c.getZ() - r, c.getX() + r, c.getY() + t.getSize().getY() - sunk, c.getZ() + r);
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext c, CompoundTag t) {
            t.putString("Template", name.toString());
            t.putInt("CX", centre.getX());
            t.putInt("CY", centre.getY());
            t.putInt("CZ", centre.getZ());
            t.putString("Turn", turn.name());
            t.putBoolean("Marsh", marsh);
            t.putInt("Sunk", sunk);
        }

        @Override
        public void postProcess(WorldGenLevel level, StructureManager structures, ChunkGenerator gen, RandomSource random, BoundingBox chunk, ChunkPos at, BlockPos pivot) {
            int r = half + SKIRT, sea = gen.getSeaLevel();
            for (int x = Math.max(chunk.minX(), centre.getX() - r); x <= Math.min(chunk.maxX(), centre.getX() + r); x++)
                for (int z = Math.max(chunk.minZ(), centre.getZ() - r); z <= Math.min(chunk.maxZ(), centre.getZ() + r); z++) column(level, x, z, sea);
            // turned about the corner the four middle blocks share: an even template has no middle block, so the turned one is moved back by one where needed
            BlockPos mid = new BlockPos(half, 0, half);
            int dx = turn == Rotation.CLOCKWISE_90 || turn == Rotation.CLOCKWISE_180 ? -1 : 0, dz = turn == Rotation.COUNTERCLOCKWISE_90 || turn == Rotation.CLOCKWISE_180 ? -1 : 0;
            StructurePlaceSettings s = new StructurePlaceSettings().setRotation(turn).setMirror(Mirror.NONE).setRotationPivot(mid).setBoundingBox(chunk).setLiquidSettings(LiquidSettings.IGNORE_WATERLOGGING);
            s.setKnownShape(name.getPath().endsWith("seara"));                     // the light is not there yet, and wheat asked about it would come loose
            BlockPos origin = centre.offset(dx - half, -sunk, dz - half);
            template.placeInWorld(level, origin, origin, s, random, Block.UPDATE_CLIENTS);
        }

        private void column(WorldGenLevel level, int x, int z, int sea) {
            double wx = x + 0.5 - centre.getX(), wz = z + 0.5 - centre.getZ(), far = Math.sqrt(wx * wx + wz * wz);
            double lx = switch (turn) { case CLOCKWISE_90 -> wz; case CLOCKWISE_180 -> -wx; case COUNTERCLOCKWISE_90 -> -wz; default -> wx; };
            double lz = switch (turn) { case CLOCKWISE_90 -> -wx; case CLOCKWISE_180 -> -wz; case COUNTERCLOCKWISE_90 -> wx; default -> wz; };
            double a = Math.atan2(lx, lz), edge = half - 2.5 + 1.6 * Math.sin(a * 7) * Math.cos(a * 4), d = far - edge;      // the edge lugar.py cuts the ground by
            if (d > SKIRT) return;
            int base = centre.getY(), land = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1, low = base, high = base;
            if (d > 0) {
                double w = Math.min(1, d / 5) * (1.4 * Math.sin(x * 0.37 + z * 0.21) + 1.1 * Math.sin(z * 0.43 - x * 0.17));
                low = Mth.floor(base + 0.5 - d * 0.30 - d * d * 0.055 + w);
                high = Mth.floor(base + 0.5 + d * 0.38 + d * d * 0.060 + w);
            }
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(x, land, z);
            BlockState top = level.getBlockState(p), soil = name.getPath().endsWith("poco") ? Blocks.SANDSTONE.defaultBlockState() : Blocks.DIRT.defaultBlockState(), wet = marsh ? Blocks.MUD.defaultBlockState() : Blocks.DIRT.defaultBlockState();
            if (land > high) {                                                     // a bank: the land is cut back
                for (int y = high + 1; y <= land; y++) level.setBlock(p.setY(y), marsh && y < sea ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
                level.setBlock(p.setY(high), high < sea - 1 ? wet : top, Block.UPDATE_CLIENTS);
            } else if (land < low) {                                               // a slope: earth under the edge
                boolean dry = low >= sea - 1;
                BlockState skin = !dry ? wet : land >= sea - 1 && !top.isAir() && top.getFluidState().isEmpty() ? top : name.getPath().endsWith("poco") ? Blocks.SAND.defaultBlockState() : Blocks.GRASS_BLOCK.defaultBlockState();
                for (int y = low; y > land; y--) level.setBlock(p.setY(y), y == low ? skin : low - y < 4 ? soil : Blocks.STONE.defaultBlockState(), Block.UPDATE_CLIENTS);
                if (land >= sea - 1) level.setBlock(p.setY(land), soil, Block.UPDATE_CLIENTS);
            }
        }
    }
}
