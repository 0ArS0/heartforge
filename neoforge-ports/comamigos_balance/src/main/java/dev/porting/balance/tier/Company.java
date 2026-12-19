package dev.porting.balance.tier;

import java.io.IOException;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;

/**
 * How many adventurers the world counts when it reinforces its creatures: everyone who walked it in the last seven
 * days, online or not (never fewer than those online now). Without this the creatures weaken whenever the others log
 * off, and the easy way to face anything is to wait until the server is empty.
 * "Walked it" = the player's save file was written in the period (it is written on logout and on every autosave).
 */
public final class Company {
    private Company() {}

    static final long ACTIVE_MILLIS = 7L * 24 * 60 * 60 * 1000;
    private static final long REFRESH_MILLIS = 5L * 60 * 1000;
    private static volatile int recent;
    private static volatile long readAt;
    private static volatile MinecraftServer readFor;

    public static int size(MinecraftServer server) {
        if (server == null) return 0;
        return Math.max(server.getPlayerList().getPlayerCount(), recent(server));
    }

    private static int recent(MinecraftServer server) {
        long now = System.currentTimeMillis();
        if (readFor == server && now - readAt < REFRESH_MILLIS) return recent;
        int n = 0;
        Path dir = server.getWorldPath(LevelResource.PLAYER_DATA_DIR);
        if (Files.isDirectory(dir)) {
            try (DirectoryStream<Path> files = Files.newDirectoryStream(dir, "*.dat")) {
                for (Path f : files) {
                    if (now - Files.getLastModifiedTime(f).toMillis() <= ACTIVE_MILLIS) n++;
                }
            } catch (IOException | RuntimeException unreadable) {
                n = recent; // keep the last good count
            }
        }
        recent = n;
        readAt = now;
        readFor = server;
        return n;
    }
}
