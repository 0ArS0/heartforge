package dev.porting.balance.tier;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.RandomAccessFile;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import java.util.zip.GZIPInputStream;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.server.ServerAboutToStartEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * One-shot admin tool, sister of {@link RegenUnvisited}: forgets exactly the chunks named in a list made outside the
 * game (heartforge-pack-tools/regenerar), so that they generate again. What is not in the list stays, and so does
 * whatever was touched since the list was made; any doubt about the list itself means nothing at all is written.
 *
 * Armed by world/heartforge_regen_lista.txt: first line "simular" (counts and writes the report, touches nothing) or
 * "apagar", second line the SHA-256 of world/heartforge_regen_lista.bin. Runs before the levels load, writes
 * heartforge_regen_lista_relatorio.txt and renames the arming file, so it never runs twice by itself.
 *
 * The list, gzipped, big-endian: UTF "heartforge-regen-1", UTF folder of the dimension ("" = overworld, "DIM-1"), long
 * seed of the world, int moment of the copy the list was made from (epoch seconds), int n, n times (int x, int z, int
 * when that chunk was last saved), UTF "fim".
 */
public final class RegenByList {
    private RegenByList() {}

    private static final Logger LOG = LoggerFactory.getLogger("heartforge-regen");
    private static final String ARM = "heartforge_regen_lista.txt", LIST = "heartforge_regen_lista.bin", REPORT = "heartforge_regen_lista_relatorio.txt";
    /** Chunks round where somebody stands or wakes up that stay, whatever the list says. */
    private static final int ROUND_PEOPLE = 4;
    /** Less than this share of the list still as it was in the copy = this is not the world the list was made for. */
    private static final double SAME = 0.6;

    public static void register(IEventBus bus) {
        bus.addListener(ServerAboutToStartEvent.class, e -> {
            Path root = e.getServer().getWorldPath(LevelResource.ROOT).normalize(), arm = root.resolve(ARM);
            if (!Files.exists(arm)) return;
            String report, ending = ".recusado";
            try {
                List<String> how = Files.readAllLines(arm);
                String word = how.isEmpty() ? "" : how.get(0).trim();
                if (!word.equals("simular") && !word.equals("apagar")) throw new IOException("the first line must be simular or apagar");
                if (how.size() < 2) throw new IOException("the second line must be the SHA-256 of the list");
                report = run(root, how.get(1).trim(), word.equals("apagar"), e.getServer().getWorldData().worldGenOptions().seed());
                ending = word.equals("apagar") ? ".feito" : ".simulado";
            } catch (Exception ex) {
                report = "REFUSED, nothing more was touched: " + ex;
                LOG.error("regen by list refused", ex);
            }
            LOG.info(report);
            try {
                Files.writeString(root.resolve(REPORT), report + "\n");
                Files.move(arm, root.resolve(ARM + ending), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ex) {
                LOG.error("regen by list: could not put the order away", ex);
            }
        });
    }

    private record Region(int x, int z) {
        String file() { return "r." + x + "." + z + ".mca"; }
    }

    private static String run(Path root, String sha, boolean erase, long seed) throws Exception {
        long began = System.currentTimeMillis();
        byte[] raw = Files.readAllBytes(root.resolve(LIST));
        if (!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equalsIgnoreCase(sha)) throw new IOException("the list is not the one that was ordered (SHA-256 differs)");
        // ---- the whole list is read and believed before any file is opened for writing
        Map<Region, int[]> wanted = new HashMap<>();                         // per region: when each chunk was saved, 0 = not in the list
        String folder;
        int moment, n;
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(new java.io.ByteArrayInputStream(raw))))) {
            if (!in.readUTF().equals("heartforge-regen-1")) throw new IOException("not a list of this kind");
            folder = in.readUTF();
            if (!folder.isEmpty() && !folder.equals("DIM-1") && !folder.equals("DIM1")) throw new IOException("unknown dimension " + folder);
            if (in.readLong() != seed) throw new IOException("the list was made for another world (seed differs)");
            moment = in.readInt();
            n = in.readInt();
            for (int i = 0; i < n; i++) {
                int x = in.readInt(), z = in.readInt(), saved = in.readInt();
                if (saved <= 0) throw new IOException("chunk " + x + " " + z + " without its date");
                wanted.computeIfAbsent(new Region(x >> 5, z >> 5), k -> new int[1024])[(x & 31) + (z & 31) * 32] = saved;
            }
            if (!in.readUTF().equals("fim")) throw new IOException("the list is cut short");
        }
        Path dim = folder.isEmpty() ? root : root.resolve(folder);
        Set<Long> people = people(root, switch (folder) { case "DIM-1" -> "minecraft:the_nether"; case "DIM1" -> "minecraft:the_end"; default -> "minecraft:overworld"; });
        // ---- what is still as it was in the copy; the rest stays
        int same = 0, newer = 0, gone = 0, near = 0;
        Map<Region, boolean[]> forget = new HashMap<>();
        for (var w : wanted.entrySet()) {
            Region r = w.getKey();
            ByteBuffer land = header(dim.resolve("region").resolve(r.file())), beings = header(dim.resolve("entities").resolve(r.file()));
            boolean[] out = new boolean[1024];
            for (int i = 0; i < 1024; i++) {
                int saved = w.getValue()[i];
                if (saved == 0) continue;
                if (land == null || land.getInt(i * 4) == 0) { gone++; continue; }
                if (land.getInt(4096 + i * 4) != saved || beings != null && beings.getInt(i * 4) != 0 && beings.getInt(4096 + i * 4) > moment) { newer++; continue; }
                if (people.contains(key(r.x * 32 + (i & 31), r.z * 32 + (i >> 5)))) { near++; continue; }
                out[i] = true;
                same++;
            }
            forget.put(r, out);
        }
        String told = String.format("Heartforge regen by list (%s, %s): %d chunks in the list, %d to forget, %d kept because touched since, %d kept near somebody, %d already gone",
                folder.isEmpty() ? "overworld" : folder, erase ? "apagar" : "simular", n, same, newer, near, gone);
        if (same < (n - gone) * SAME) throw new IOException(told + "; too much has changed since the list was made, make it again");
        if (!erase) return told + "; NOTHING was touched, " + (System.currentTimeMillis() - began) / 1000 + " s";
        // ---- the land goes last: stopped half way, no being is left over for a chunk that will be born again
        int[] cleared = new int[3];
        String[] dirs = {"poi", "entities", "region"};
        for (int d = 0; d < 3; d++) {
            for (var f : forget.entrySet()) {
                Path file = dim.resolve(dirs[d]).resolve(f.getKey().file());
                ByteBuffer head = header(file);
                if (head == null) continue;
                int here = 0;
                for (int i = 0; i < 1024; i++) {
                    if (!f.getValue()[i] || head.getInt(i * 4) == 0) continue;
                    head.putInt(i * 4, 0).putInt(4096 + i * 4, 0);
                    here++;
                }
                if (here == 0) continue;
                try (RandomAccessFile raf = new RandomAccessFile(file.toFile(), "rw")) {
                    raf.write(head.array());
                }
                cleared[d] += here;
            }
        }
        return told + String.format("; cleared %d chunks, %d of beings, %d of points of interest in %d s", cleared[2], cleared[1], cleared[0], (System.currentTimeMillis() - began) / 1000);
    }

    /** The table at the head of a region file: where each of the 1024 chunks is, then when each was saved. Null = no such file, or an empty one. */
    private static ByteBuffer header(Path file) throws IOException {
        if (!Files.exists(file) || Files.size(file) < 8192) return null;
        byte[] head = new byte[8192];
        try (RandomAccessFile raf = new RandomAccessFile(file.toFile(), "r")) {
            raf.readFully(head);
        }
        return ByteBuffer.wrap(head);
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    /** Where everybody was left standing, and where they wake up. A file that cannot be read stops everything. */
    private static Set<Long> people(Path root, String dimension) throws IOException {
        Set<Long> out = new HashSet<>();
        List<Path> files = new ArrayList<>();
        try (Stream<Path> s = Files.list(root.resolve("playerdata"))) {
            s.filter(p -> p.getFileName().toString().matches("[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\\.dat")).forEach(files::add);
        }
        for (Path f : files) {
            CompoundTag t = NbtIo.readCompressed(f, NbtAccounter.unlimitedHeap());
            ListTag pos = t.getList("Pos", Tag.TAG_DOUBLE);
            if (t.getString("Dimension").equals(dimension) && pos.size() == 3) round(out, pos.getDouble(0), pos.getDouble(2));
            if (t.contains("SpawnX") && t.getString("SpawnDimension").equals(dimension)) round(out, t.getInt("SpawnX"), t.getInt("SpawnZ"));
        }
        return out;
    }

    private static void round(Set<Long> out, double x, double z) {
        int cx = (int) Math.floor(x) >> 4, cz = (int) Math.floor(z) >> 4;
        for (int i = -ROUND_PEOPLE; i <= ROUND_PEOPLE; i++) for (int j = -ROUND_PEOPLE; j <= ROUND_PEOPLE; j++) out.add(key(cx + i, cz + j));
    }
}
