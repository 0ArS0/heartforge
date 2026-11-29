package dev.porting.balance.tier;

import java.lang.reflect.Method;
import java.util.List;
import java.util.Optional;
import java.util.function.Consumer;
import net.minecraft.server.level.ServerPlayer;

/**
 * Whoever leaves a company (walks out, is removed, or the company is dissolved) keeps the quest book as the company
 * had it at that moment. Without this the quest mod hands them back the book they had before joining, and everything
 * done together is gone for them (it happened to three players on 2026-11-15).
 * The quest and team mods are reached by reflection, so the pack still starts if either is missing or changes; in
 * that case this switches itself off with one line in the log.
 */
public final class QuestKeep {
    private QuestKeep() {}

    private static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();

    public static void register() {
        try {
            Class<?> teamEvent = Class.forName("dev.ftb.mods.ftbteams.api.event.TeamEvent");
            Object changed = teamEvent.getField("PLAYER_CHANGED").get(null);
            Consumer<Object> listener = QuestKeep::changed;
            Class.forName("dev.architectury.event.Event").getMethod("register", Object.class).invoke(changed, listener);
            LOG.info("Quest book follows whoever leaves a company");
        } catch (Throwable t) {
            LOG.warn("Quest keeping disabled: {}", t.toString());
        }
    }

    private static void changed(Object event) {
        try {
            Optional<?> prev = (Optional<?>) event.getClass().getMethod("getPreviousTeam").invoke(event);
            Object now = event.getClass().getMethod("getTeam").invoke(event);
            if (prev.isEmpty() || now == null) return;
            Class<?> team = Class.forName("dev.ftb.mods.ftbteams.api.Team");
            if (!(Boolean) team.getMethod("isPartyTeam").invoke(prev.get()) || !(Boolean) team.getMethod("isPlayerTeam").invoke(now)) return;
            Class<?> fileClass = Class.forName("dev.ftb.mods.ftbquests.quest.ServerQuestFile");
            Object file = fileClass.getField("INSTANCE").get(null);
            if (file == null) return;
            Method data = file.getClass().getMethod("getOrCreateTeamData", team);
            Object old = data.invoke(file, prev.get()), mine = data.invoke(file, now);
            Class<?> teamData = Class.forName("dev.ftb.mods.ftbquests.quest.TeamData");
            teamData.getMethod("mergeData", teamData).invoke(mine, old);            // only adds: earliest dates, highest counts
            teamData.getMethod("mergeClaimedRewards", teamData).invoke(mine, old);  // prizes already taken stay taken
            teamData.getMethod("clearCachedProgress").invoke(mine);
            teamData.getMethod("markDirty").invoke(mine);
            ServerPlayer player = (ServerPlayer) event.getClass().getMethod("getPlayer").invoke(event);
            if (player != null) {       // show it at once (offline players get it when they next arrive)
                Object msg = Class.forName("dev.ftb.mods.ftbquests.net.SyncTeamDataMessage").getConstructor(teamData).newInstance(mine);
                Class.forName("dev.architectury.networking.NetworkManager")
                        .getMethod("sendToPlayers", Iterable.class, net.minecraft.network.protocol.common.custom.CustomPacketPayload.class)
                        .invoke(null, List.of(player), msg);
            }
            LOG.info("Quest book of the company kept for {}", event.getClass().getMethod("getPlayerId").invoke(event));
        } catch (Throwable t) {
            LOG.warn("Quest book could not be kept on leaving a company: {}", t.toString());
        }
    }
}
