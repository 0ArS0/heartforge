package dev.porting.balance.tier;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.scores.PlayerTeam;
import net.minecraft.world.scores.Scoreboard;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Publishes each player's race as a vanilla scoreboard team "hf_<race path>" (e.g. hf_draconic, hf_fiend_two).
 * Teams are synced to every client, so the shared Figura avatar ("Heartforge") reads player:getTeamInfo() and shows
 * that race's horns/tails/ears. Teams carry no prefix, colour or rule change, so names and combat look the same.
 * Only players whose race changed are touched; players in a team we didn't create are left alone.
 */
public final class RaceTeams {
    private RaceTeams() {}

    static final String PREFIX = "hf_";

    public static void register(IEventBus bus) {
        bus.addListener(ServerTickEvent.Post.class, e -> {
            MinecraftServer s = e.getServer();
            if (s.getTickCount() % 20 != 13) return;
            Scoreboard sb = s.getScoreboard();
            for (ServerPlayer sp : s.getPlayerList().getPlayers()) {
                String race = OriginsCompat.race(sp);
                String path = EntRace.RACE.equals(race) ? EntRace.teamRace(sp) : race.substring(race.indexOf(':') + 1);   // Ent: leaf colour + forest mask
                if (path.equals("draconic")) path = "draconic_" + DragonBreath.brasa(sp);   // Dracônico: glow follows the Brasa
                if (path.startsWith("fiend")) path = "fiend_" + infusion(sp);   // Fiend (all three bloodlines): glow follows the Infusão
                int stage = FallenHeart.RACE.equals(race) ? FallenHeart.stage(sp) : WingLoad.raceTier(sp);   // Coração Caído: his own reconstruction
                String want = race.isEmpty() ? null : PREFIX + path + "." + stage;   // e.g. hf_draconic.2
                String name = sp.getScoreboardName();
                PlayerTeam cur = sb.getPlayersTeam(name);
                if (cur != null && cur.getName().equals(want)) continue;
                if (cur != null && !cur.getName().startsWith(PREFIX)) continue;   // someone else's team: leave it
                if (cur != null) sb.removePlayerFromTeam(name, cur);
                if (want == null) continue;
                PlayerTeam t = sb.getPlayerTeam(want);
                if (t == null) t = sb.addPlayerTeam(want);
                sb.addPlayerToTeam(name, t);
            }
        });
    }

    /** Fiend's Infusão Infernal for the looks: the hunger it feeds on (0-19%, 20-39%, 40-69%, 70%+ of the bar). */
    static int infusion(ServerPlayer sp) {
        float f = sp.getFoodData().getFoodLevel() / 20f;
        return f >= 0.7f ? 3 : f >= 0.4f ? 2 : f >= 0.2f ? 1 : 0;
    }
}
