package dev.porting.balance.guardian;

import com.mojang.logging.LogUtils;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.function.Consumer;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureCheckResult;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacement;

/**
 * The nearest home of a guardian, without stopping the world. The game's own search does everything on the server thread, and for a place that is far or rare
 * that is minutes of everyone standing still. Here the land is asked aside (where it could be, whose biome it is, whether the ground serves), ring by ring,
 * and the server is only asked about the few that fit: whether that piece of the world was already made without it.
 */
public final class PlaceSearch {
    private static final int RINGS = 60;
    private static final long PATIENCE = 90_000_000_000L;

    private final ServerLevel level;
    private final Holder<Structure> place;
    private final RandomSpreadStructurePlacement spread;
    private final BlockPos from;
    private final Consumer<BlockPos> found;
    private final ChunkGenerator generator;
    private final ChunkGeneratorStructureState state;
    private final long start = System.nanoTime();
    private int ring, asked, lands, fits;
    private List<ChunkPos> late = new ArrayList<>();

    private PlaceSearch(ServerLevel level, Holder<Structure> place, RandomSpreadStructurePlacement spread, BlockPos from, Consumer<BlockPos> found) {
        this.level = level;
        this.place = place;
        this.spread = spread;
        this.from = from;
        this.found = found;
        this.generator = level.getChunkSource().getGenerator();
        this.state = level.getChunkSource().getGeneratorState();
    }

    /** False when it is no home of a guardian, and the game's own search has to do. Otherwise "found" is told on the server thread, with null when there is none. */
    public static boolean start(ServerLevel level, Holder<Structure> place, BlockPos from, Consumer<BlockPos> found) {
        if (!(place.value() instanceof Place)) return false;
        for (StructurePlacement p : level.getChunkSource().getGeneratorState().getPlacementsForStructure(place))
            if (p instanceof RandomSpreadStructurePlacement spread) {
                new PlaceSearch(level, place, spread, from, found).next();
                return true;
            }
        found.accept(null);
        return true;
    }

    private void next() {
        CompletableFuture.supplyAsync(this::look, Util.backgroundExecutor()).whenCompleteAsync((fit, wrong) -> {
            if (!level.getServer().isRunning()) return;
            if (wrong != null) LogUtils.getLogger().error("Heartforge: the search for a guardian's home failed", wrong);
            else for (ChunkPos c : fit) if (stands(c)) { tell(c.getMiddleBlockPosition(level.getSeaLevel())); return; }
            if (wrong != null || ring > RINGS || System.nanoTime() - start > PATIENCE) tell(null);
            else next();
        }, level.getServer());
    }

    private void tell(BlockPos where) {
        LogUtils.getLogger().info("Heartforge: {} from {} {}: {} ({} spots, {} in its land, {} fit, {} ms)", place.getRegisteredName(), from.getX(), from.getZ(),
                where == null ? "none" : where.getX() + " " + where.getZ() + " at " + (int) Math.sqrt(from.atY(0).distSqr(where.atY(0))), asked, lands, fits, (System.nanoTime() - start) / 1_000_000);
        found.accept(where);
    }

    /** One more ring; what may still be beaten by a corner of the next one waits for it. */
    private List<ChunkPos> look() {
        int cx = from.getX() >> 4, cz = from.getZ() >> 4, step = spread.spacing();
        List<ChunkPos> fit = late;
        late = new ArrayList<>();
        do {
            for (int i = -ring; i <= ring; i++)
                for (int j = -ring; j <= ring; j += Math.abs(i) == ring || ring == 0 ? 1 : 2 * ring) {
                    ChunkPos c = spread.getPotentialStructureChunk(state.getLevelSeed(), cx + i * step, cz + j * step);
                    asked++;
                    if (!spread.isStructureChunk(state, c.x, c.z) || !land(c)) continue;
                    lands++;
                    if (place.value().findValidGenerationPoint(new Structure.GenerationContext(level.registryAccess(), generator, generator.getBiomeSource(), state.randomState(),
                            level.getStructureManager(), state.getLevelSeed(), c, level, place.value().biomes()::contains)).isEmpty()) continue;
                    fits++;
                    fit.add(c);
                }
            ring++;
        } while (fit.isEmpty() && ring <= RINGS && System.nanoTime() - start < PATIENCE);
        double sure = (ring - 1) * (double) step * 16;             // nothing of the rings to come is nearer than this
        fit.sort(Comparator.comparingDouble(this::far));
        List<ChunkPos> now = new ArrayList<>();
        for (ChunkPos c : fit) (ring > RINGS || far(c) <= sure * sure ? now : late).add(c);
        return now;
    }

    private double far(ChunkPos c) { double x = c.getMiddleBlockX() - from.getX(), z = c.getMiddleBlockZ() - from.getZ(); return x * x + z * z; }

    /** Cheap, before the ground is asked nine times. */
    private boolean land(ChunkPos c) {
        Climate.Sampler climate = state.randomState().sampler();
        for (int y = level.getSeaLevel(); y < 200; y += 32)
            if (place.value().biomes().contains(generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(c.getMiddleBlockX()), QuartPos.fromBlock(y), QuartPos.fromBlock(c.getMiddleBlockZ()), climate))) return true;
        return false;
    }

    private boolean stands(ChunkPos c) {
        StructureCheckResult r = level.structureManager().checkStructurePresence(c, place.value(), spread, false);
        if (r != StructureCheckResult.CHUNK_LOAD_NEEDED) return r == StructureCheckResult.START_PRESENT;
        var start = level.getChunk(c.x, c.z, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(place.value());
        return start != null && start.isValid();
    }
}
