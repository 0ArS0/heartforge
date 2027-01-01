package dev.porting.balance.structure;

import dev.porting.balance.BalanceConfig;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.mixin.ChunkGeneratorStructureStateAccessor;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacement;

/**
 * Global minimum distance between structures.
 *
 * <p>Sets are put in a strict priority order (priority class, then bigger spacing, then id). A candidate of set A is
 * rejected when a set B earlier in that order really generates within the radius, or when an earlier candidate of
 * A itself (smaller x, z) does. "Really generates" is evaluated recursively with the same rule, so a structure that
 * is itself removed does not block anything. The recursion only ever looks at strictly earlier (set, position) pairs,
 * so it terminates; results are memoized. Everything is a pure function of the seed, so the result is deterministic
 * and independent of chunk generation order. Vanilla exclusion zones are not used (all-vs-all they recurse forever).
 */
public final class StructureSpacing {
    public static final TagKey<StructureSet> EXEMPT =
            TagKey.create(Registries.STRUCTURE_SET, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "spacing_exempt"));

    /** Test hook: when true the rule is skipped (used by the comparison command). */
    public static volatile boolean bypass = false;

    private static final Map<ChunkGeneratorStructureState, Index> CACHE = Collections.synchronizedMap(new WeakHashMap<>());
    private static final int MEMO_LIMIT = 400_000;

    private StructureSpacing() {}

    record Entry(Holder<StructureSet> set, String id, RandomSpreadStructurePlacement placement, int spacing,
                 boolean exempt, int minOriginDistance, int priorityClass, int order) {
        Entry withOrder(int o) {
            return new Entry(set, id, placement, spacing, exempt, minOriginDistance, priorityClass, o);
        }
    }

    static int priorityClass(String id) {
        if (id.startsWith("comamigos_balance:")) return 1;                         // our own places came later: they give way, and never take another from the map
        for (String rule : BalanceConfig.priorityRules()) {
            int eq = rule.lastIndexOf('=');
            if (eq <= 0) continue;
            String pat = rule.substring(0, eq).trim();
            boolean match = pat.endsWith("*") ? id.startsWith(pat.substring(0, pat.length() - 1)) : id.equals(pat);
            if (match) {
                try { return Integer.parseInt(rule.substring(eq + 1).trim()); } catch (NumberFormatException ignored) { return 2; }
            }
        }
        return 2;
    }

    static final class Index {
        final List<Entry> ordered = new ArrayList<>(); // highest priority first
        final Map<StructurePlacement, Entry> byPlacement = new IdentityHashMap<>();
        final Map<Long, Boolean> memo = new ConcurrentHashMap<>();
    }

    static Index index(ChunkGeneratorStructureState state) {
        Index idx = CACHE.get(state);
        if (idx != null) return idx;
        idx = new Index();
        List<Entry> tmp = new ArrayList<>();
        Map<Entry, StructurePlacement> placementOf = new IdentityHashMap<>();
        for (Holder<StructureSet> h : state.possibleStructureSets()) {
            StructurePlacement p = h.value().placement();
            String id = h.unwrapKey().map(k -> k.location().toString()).orElse("?");
            int cls = priorityClass(id);
            boolean exempt = cls <= 0 || h.is(EXEMPT) || onlyNetherOrEnd(h.value());
            Entry e;
            if (p instanceof RandomSpreadStructurePlacement rs && rs.spacing() > 0) {
                e = new Entry(h, id, rs, rs.spacing(), exempt, minOriginDistance(rs), cls, 0);
            } else {
                e = new Entry(h, id, null, 0, true, 0, cls, 0); // rings etc: never touched
            }
            tmp.add(e);
            placementOf.put(e, p);
        }
        tmp.sort(Comparator.comparingInt(Entry::priorityClass).reversed()
                .thenComparing(Comparator.comparingInt(Entry::spacing).reversed())
                .thenComparing(Entry::id));
        for (int i = 0; i < tmp.size(); i++) {
            Entry e = tmp.get(i).withOrder(i);
            idx.ordered.add(e);
            idx.byPlacement.putIfAbsent(placementOf.get(tmp.get(i)), e);
        }
        CACHE.put(state, idx);
        return idx;
    }

    /** Nether/End structure sets keep their own rules. */
    private static boolean onlyNetherOrEnd(StructureSet set) {
        boolean any = false;
        for (StructureSet.StructureSelectionEntry s : set.structures()) {
            for (Holder<Biome> b : s.structure().value().biomes()) {
                any = true;
                if (!b.is(BiomeTags.IS_NETHER) && !b.is(BiomeTags.IS_END)) return false;
            }
        }
        return any;
    }

    /** Integrated API's advanced_random_spread has min_distance_from_world_origin; read it reflectively if present. */
    private static int minOriginDistance(RandomSpreadStructurePlacement p) {
        try {
            Method m = p.getClass().getMethod("minDistanceFromWorldOrigin");
            Object o = m.invoke(p);
            if (o instanceof Optional<?> opt && opt.isPresent() && opt.get() instanceof Integer i) return i;
        } catch (ReflectiveOperationException | RuntimeException ignored) {
        }
        return 0;
    }

    /** Called from the mixin: false if the rule removes this structure start. */
    public static boolean allowed(StructurePlacement self, ChunkGeneratorStructureState state, int cx, int cz) {
        if (bypass) return true;
        int r = BalanceConfig.structureMinDistanceChunks();
        if (r <= 0) return true;
        Index idx = index(state);
        Entry me = idx.byPlacement.get(self);
        if (me == null || me.exempt) return true;
        return allowedEntry(idx, me, state, cx, cz, state.getLevelSeed(), r);
    }

    private static boolean allowedEntry(Index idx, Entry me, ChunkGeneratorStructureState state, int cx, int cz, long seed, int r) {
        long key = ((long) me.order << 48) ^ (((long) cx & 0xFFFFFFL) << 24) ^ ((long) cz & 0xFFFFFFL);
        Boolean cached = idx.memo.get(key);
        if (cached != null) return cached;
        boolean res = computeAllowed(idx, me, state, cx, cz, seed, r);
        if (idx.memo.size() > MEMO_LIMIT) idx.memo.clear();
        idx.memo.put(key, res);
        return res;
    }

    private static boolean computeAllowed(Index idx, Entry me, ChunkGeneratorStructureState state, int cx, int cz, long seed, int r) {
        long r2 = (long) r * r;
        // Same set: neighbouring grid cells can still land close together; the candidate with the smaller (x, z) wins
        // if it really generates.
        {
            int sp = me.spacing;
            int rx0 = Math.floorDiv(cx - r, sp), rx1 = Math.floorDiv(cx + r, sp);
            int rz0 = Math.floorDiv(cz - r, sp), rz1 = Math.floorDiv(cz + r, sp);
            for (int rx = rx0; rx <= rx1; rx++) {
                for (int rz = rz0; rz <= rz1; rz++) {
                    ChunkPos c = me.placement.getPotentialStructureChunk(seed, rx * sp, rz * sp);
                    if (c.x == cx && c.z == cz) continue;
                    long dx = c.x - cx, dz = c.z - cz;
                    if (dx * dx + dz * dz > r2) continue;
                    boolean otherFirst = c.x < cx || (c.x == cx && c.z < cz);
                    if (otherFirst && generates(idx, me, state, c, seed, r)) return false;
                }
            }
        }
        for (int i = 0; i < me.order; i++) {
            Entry o = idx.ordered.get(i);
            if (o.exempt || o.placement == null) continue;
            int sp = o.spacing;
            int rx0 = Math.floorDiv(cx - r, sp), rx1 = Math.floorDiv(cx + r, sp);
            int rz0 = Math.floorDiv(cz - r, sp), rz1 = Math.floorDiv(cz + r, sp);
            for (int rx = rx0; rx <= rx1; rx++) {
                for (int rz = rz0; rz <= rz1; rz++) {
                    ChunkPos c = o.placement.getPotentialStructureChunk(seed, rx * sp, rz * sp);
                    long dx = c.x - cx, dz = c.z - cz;
                    if (dx * dx + dz * dz > r2) continue;
                    if (generates(idx, o, state, c, seed, r)) return false;
                }
            }
        }
        return true;
    }

    /** Does entry {@code e} really produce a structure at its candidate chunk {@code c} (estimate + the rule)? */
    private static boolean generates(Index idx, Entry e, ChunkGeneratorStructureState state, ChunkPos c, long seed, int r) {
        if (!couldGenerate(e, state, c, seed)) return false;
        return allowedEntry(idx, e, state, c.x, c.z, seed, r);
    }

    /** Cheap, non-recursive estimate of whether set {@code o} generates at its candidate chunk. */
    static boolean couldGenerate(Entry o, ChunkGeneratorStructureState state, ChunkPos c, long seed) {
        if (!o.placement.applyAdditionalChunkRestrictions(c.x, c.z, seed)) return false;
        if (o.minOriginDistance > 0) {
            long bx = c.getMiddleBlockX(), bz = c.getMiddleBlockZ();
            if (bx * bx + bz * bz < (long) o.minOriginDistance * o.minOriginDistance) return false;
        }
        BiomeSource src = ((ChunkGeneratorStructureStateAccessor) state).comamigos$biomeSource();
        Holder<Biome> biome = src.getNoiseBiome(QuartPos.fromBlock(c.getMiddleBlockX()), QuartPos.fromBlock(64),
                QuartPos.fromBlock(c.getMiddleBlockZ()), state.randomState().sampler());
        for (StructureSet.StructureSelectionEntry s : o.set.value().structures()) {
            if (s.structure().value().biomes().contains(biome)) return true;
        }
        return false;
    }

    /** For the test command: does set entry {@code e} produce a structure start at its candidate in this region? */
    static ChunkPos candidateIfGenerates(Entry e, ChunkGeneratorStructureState state, int rx, int rz, long seed) {
        ChunkPos c = e.placement.getPotentialStructureChunk(seed, rx * e.spacing, rz * e.spacing);
        if (!e.placement.isStructureChunk(state, c.x, c.z)) return null;
        if (!couldGenerate(e, state, c, seed)) return null;
        return c;
    }
}
