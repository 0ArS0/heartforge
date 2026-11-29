package dev.porting.balance.tier;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.RandomAccessFile;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import java.util.zip.GZIPInputStream;
import java.util.zip.InflaterInputStream;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.server.ServerAboutToStartEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * One-shot admin tool: forget the overworld chunks no player has ever been near, so they generate again with the
 * current mods (new structures, cave decoration). Armed by the file world/heartforge_regen.txt (its first line = margin
 * in chunks, default 8); runs before the levels load, then renames the file to .done and writes
 * heartforge_regen_report.txt. Terrain comes back identical (same seed, same terrain mods).
 * "Visited" = InhabitedTime > 0 (players keep chunks within their simulation distance ticking). Kept: every visited
 * chunk plus a margin round it, and anything it can't read (external/oversized chunks). Forgetting a chunk = clearing
 * its entry in the region header (region, entities and poi files), the data sectors are simply reused later.
 */
public final class RegenUnvisited {
    private RegenUnvisited() {}

    private static final Logger LOG = LoggerFactory.getLogger("heartforge-regen");
    private static final Pattern NAME = Pattern.compile("r\\.(-?\\d+)\\.(-?\\d+)\\.mca");

    public static void register(IEventBus bus) {
        bus.addListener(ServerAboutToStartEvent.class, e -> {
            Path root = e.getServer().getWorldPath(LevelResource.ROOT);
            Path flag = root.resolve("heartforge_regen.txt");
            if (!Files.exists(flag)) return;
            try {
                int margin = 8;
                List<String> lines = Files.readAllLines(flag);
                if (!lines.isEmpty() && !lines.get(0).isBlank()) margin = Integer.parseInt(lines.get(0).trim());
                String report = run(root, margin);
                Files.writeString(root.resolve("heartforge_regen_report.txt"), report);
                Files.move(flag, root.resolve("heartforge_regen.done"), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                LOG.info(report);
            } catch (Exception ex) {
                LOG.error("regen failed, world left untouched where not yet processed", ex);
            }
        });
    }

    private static long key(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xffffffffL);
    }

    private static List<Path> regions(Path dir) throws IOException {
        if (!Files.isDirectory(dir)) return List.of();
        try (Stream<Path> s = Files.list(dir)) {
            return s.filter(p -> NAME.matcher(p.getFileName().toString()).matches()).toList();
        }
    }

    private static String run(Path root, int margin) throws Exception {
        long t0 = System.currentTimeMillis();
        Path region = root.resolve("region");
        List<Path> files = regions(region);
        Set<Long> visited = ConcurrentHashMap.newKeySet();
        Set<Long> present = ConcurrentHashMap.newKeySet();
        AtomicLong unreadable = new AtomicLong();
        AtomicLong done = new AtomicLong();
        int threads = Math.max(2, Runtime.getRuntime().availableProcessors() - 1);
        ExecutorService pool = Executors.newFixedThreadPool(threads);
        // ---- pass 1: which chunks exist, which were visited
        for (Path f : files) {
            pool.submit(() -> {
                Matcher m = NAME.matcher(f.getFileName().toString());
                m.matches();
                int rx = Integer.parseInt(m.group(1)), rz = Integer.parseInt(m.group(2));
                try (RandomAccessFile raf = new RandomAccessFile(f.toFile(), "r")) {
                    if (raf.length() < 8192) return;
                    byte[] head = new byte[4096];
                    raf.readFully(head);
                    for (int i = 0; i < 1024; i++) {
                        int loc = ((head[i * 4] & 0xff) << 24) | ((head[i * 4 + 1] & 0xff) << 16) | ((head[i * 4 + 2] & 0xff) << 8) | (head[i * 4 + 3] & 0xff);
                        if (loc == 0) continue;
                        int cx = rx * 32 + (i & 31), cz = rz * 32 + (i >> 5);
                        long k = key(cx, cz);
                        present.add(k);
                        long inhabited = inhabited(raf, (loc >>> 8) * 4096L);
                        if (inhabited != 0) {                 // > 0 visited; -1 unreadable: keep it too
                            visited.add(k);
                            if (inhabited < 0) unreadable.incrementAndGet();
                        }
                    }
                } catch (Exception ex) {
                    LOG.warn("skip {}: {}", f.getFileName(), ex.toString());
                    synchronized (visited) {                  // unreadable file: keep all of it
                        for (int i = 0; i < 1024; i++) visited.add(key(rx * 32 + (i & 31), rz * 32 + (i >> 5)));
                    }
                }
                long d = done.incrementAndGet();
                if (d % 200 == 0) LOG.info("regen scan {}/{}", d, files.size());
            });
        }
        pool.shutdown();
        pool.awaitTermination(6, TimeUnit.HOURS);
        // ---- keep = visited + margin
        Set<Long> keep = ConcurrentHashMap.newKeySet();
        for (long k : visited) {
            int cx = (int) (k >> 32), cz = (int) k;
            for (int dx = -margin; dx <= margin; dx++)
                for (int dz = -margin; dz <= margin; dz++) keep.add(key(cx + dx, cz + dz));
        }
        // ---- pass 2: clear header entries of forgotten chunks in region / entities / poi
        long[] cleared = new long[3];
        String[] dirs = {"region", "entities", "poi"};
        for (int d = 0; d < 3; d++) {
            for (Path f : regions(root.resolve(dirs[d]))) {
                Matcher m = NAME.matcher(f.getFileName().toString());
                m.matches();
                int rx = Integer.parseInt(m.group(1)), rz = Integer.parseInt(m.group(2));
                try (RandomAccessFile raf = new RandomAccessFile(f.toFile(), "rw")) {
                    if (raf.length() < 8192) continue;
                    byte[] head = new byte[8192];
                    raf.readFully(head);
                    boolean changed = false;
                    for (int i = 0; i < 1024; i++) {
                        int cx = rx * 32 + (i & 31), cz = rz * 32 + (i >> 5);
                        if (keep.contains(key(cx, cz))) continue;
                        if (head[i * 4] == 0 && head[i * 4 + 1] == 0 && head[i * 4 + 2] == 0 && head[i * 4 + 3] == 0) continue;
                        for (int b = 0; b < 4; b++) {
                            head[i * 4 + b] = 0;
                            head[4096 + i * 4 + b] = 0;
                        }
                        cleared[d]++;
                        changed = true;
                    }
                    if (changed) {
                        raf.seek(0);
                        raf.write(head);
                    }
                }
            }
        }
        return String.format("Heartforge regen: %d region files, %d chunks present, %d visited (%d unreadable kept), margin %d -> "
                        + "%d kept; cleared %d chunks, %d entity chunks, %d poi chunks in %d s",
                files.size(), present.size(), visited.size(), unreadable.get(), margin, keep.size(),
                cleared[0], cleared[1], cleared[2], (System.currentTimeMillis() - t0) / 1000);
    }

    /** InhabitedTime of the chunk stored at offset, or -1 when it can't be read (oversized/external, odd compression). */
    private static long inhabited(RandomAccessFile raf, long offset) {
        try {
            synchronized (raf) {
                raf.seek(offset);
                int len = raf.readInt();
                int type = raf.readUnsignedByte();
                if ((type & 128) != 0 || len <= 1 || len > 1 << 24) return -1;
                byte[] data = new byte[len - 1];
                raf.readFully(data);
                InputStream in = new ByteArrayInputStream(data);
                if (type == 1) in = new GZIPInputStream(in);
                else if (type == 2) in = new InflaterInputStream(in);
                else if (type != 3) return -1;
                CompoundTag tag = NbtIo.read(new DataInputStream(in), NbtAccounter.unlimitedHeap());
                return Math.max(0L, tag.getLong("InhabitedTime"));
            }
        } catch (Exception ex) {
            return -1;
        }
    }
}
