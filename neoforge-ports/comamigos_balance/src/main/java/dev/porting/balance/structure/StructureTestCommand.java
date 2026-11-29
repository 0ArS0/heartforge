package dev.porting.balance.structure;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.context.CommandContext;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;

/**
 * /heartforge (or /comamigos) structtest <halfSizeChunks> [off]
 * Simulates structure placement around 0,0 (using the same code path worldgen uses) and reports how many structures
 * would start and the smallest distance between two of them. "off" runs it with the spacing rule bypassed.
 */
public final class StructureTestCommand {
    private StructureTestCommand() {}

    public static void register(CommandDispatcher<CommandSourceStack> d) {
        for (String root : new String[]{"heartforge", "comamigos"}) {
            d.register(Commands.literal(root)      // the root stays open: players use /heartforge morte, impulso...
                    .then(Commands.literal("structtest").requires(s -> s.hasPermission(2))
                            .then(Commands.argument("half", IntegerArgumentType.integer(16, 2000))
                                    .executes(c -> run(c, false))
                                    .then(Commands.literal("off").executes(c -> run(c, true))))));
        }
    }

    record Hit(String set, int x, int z) {}

    private static int run(CommandContext<CommandSourceStack> c, boolean off) {
        int half = IntegerArgumentType.getInteger(c, "half");
        ServerLevel level = c.getSource().getServer().overworld();
        ChunkGeneratorStructureState state = level.getChunkSource().getGeneratorState();
        long seed = state.getLevelSeed();
        StructureSpacing.Index idx = StructureSpacing.index(state);
        List<Hit> hits = new ArrayList<>();
        Map<String, Integer> perSet = new HashMap<>();
        boolean old = StructureSpacing.bypass;
        StructureSpacing.bypass = off;
        try {
            for (StructureSpacing.Entry e : idx.ordered) {
                if (e.exempt() || e.placement() == null) continue;
                int sp = e.spacing();
                for (int rx = Math.floorDiv(-half, sp); rx <= Math.floorDiv(half, sp); rx++) {
                    for (int rz = Math.floorDiv(-half, sp); rz <= Math.floorDiv(half, sp); rz++) {
                        ChunkPos p = StructureSpacing.candidateIfGenerates(e, state, rx, rz, seed);
                        if (p == null || Math.abs(p.x) > half || Math.abs(p.z) > half) continue;
                        hits.add(new Hit(e.id(), p.x, p.z));
                        perSet.merge(e.id(), 1, Integer::sum);
                    }
                }
            }
        } finally {
            StructureSpacing.bypass = old;
        }
        // nearest pair via spatial hashing (cells of 16 chunks)
        Map<Long, List<Hit>> grid = new HashMap<>();
        for (Hit h : hits) grid.computeIfAbsent(key(Math.floorDiv(h.x, 16), Math.floorDiv(h.z, 16)), k -> new ArrayList<>()).add(h);
        double best = Double.MAX_VALUE;
        Hit ba = null, bb = null;
        int closePairs = 0;
        int lim = 12;
        for (Hit a : hits) {
            int gx = Math.floorDiv(a.x, 16), gz = Math.floorDiv(a.z, 16);
            for (int ox = -1; ox <= 1; ox++) for (int oz = -1; oz <= 1; oz++) {
                List<Hit> cell = grid.get(key(gx + ox, gz + oz));
                if (cell == null) continue;
                for (Hit b : cell) {
                    if (a == b) continue;
                    double dist = Math.sqrt((double) (a.x - b.x) * (a.x - b.x) + (double) (a.z - b.z) * (a.z - b.z));
                    if (dist < lim) closePairs++;
                    if (dist < best) { best = dist; ba = a; bb = b; }
                }
            }
        }
        final String bestS = ba == null ? "n/a" : String.format("%.1f chunks (%s @%d,%d  x  %s @%d,%d)", best, ba.set, ba.x, ba.z, bb.set, bb.x, bb.z);
        final int pairs = closePairs / 2;
        final int total = hits.size();
        final String mode = off ? "REGRA DESLIGADA" : "regra ligada";
        c.getSource().sendSuccess(() -> Component.literal("[structtest " + mode + "] area " + (2 * half * 16) + " blocos: "
                + total + " estruturas, " + pairs + " pares a <12 chunks, menor distancia " + bestS), false);
        StringBuilder sb = new StringBuilder("[structtest " + mode + "] por tipo:");
        perSet.entrySet().stream().sorted(Map.Entry.<String, Integer>comparingByValue().reversed())
                .forEach(en -> sb.append(' ').append(en.getKey()).append('=').append(en.getValue()));
        org.slf4j.LoggerFactory.getLogger("comamigos_balance").info(sb.toString());
        return total;
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }
}
