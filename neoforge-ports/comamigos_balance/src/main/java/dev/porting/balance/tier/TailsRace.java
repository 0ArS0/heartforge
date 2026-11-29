package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.enderturret.tailslegacy.common.TailsPlatform;
import net.enderturret.tailslegacy.common.part.IPartInfo;
import net.enderturret.tailslegacy.common.part.PartsData;
import net.enderturret.tailslegacy.common.part.ServerPartInfo;
import net.enderturret.tailslegacy.common.part.ServerPlayerPartManager;
import net.enderturret.tailslegacy.neoforge.common.network.S2CPlayerDataMessage;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Tails Legacy parts forced by race: the race's horns/tail/ears are always shown; the player may add parts on the
 * slots the race leaves free (a hat, a muzzle...). Applied on login, race change and every client upload
 * (TailsC2SMixin). Only loaded when Tails Legacy is installed.
 */
public final class TailsRace {
    private TailsRace() {}

    private record P(String id, String sub, String tex, int[] tints) {}

    static int c(int r, int g, int b) {                       // Tails tints are packed ARGB
        return 0xFF000000 | (r << 16) | (g << 8) | b;
    }

    static final String N = "neoorigins:", F = "origins_fantasy:";
    private static final Map<String, List<P>> RACE = new HashMap<>();

    static {
        int[] dragonHorn = {c(52, 48, 44), c(28, 24, 22), c(12, 12, 12)};
        int[] dragonScale = {c(150, 30, 26), c(90, 16, 16), c(214, 170, 96)};   // red, matching the dragon wings
        put(N + "draconic", new P("horns/curved_horns", "default", "gradient", dragonHorn),
                new P("tail/dragon_tail", "finned_dragon_tail", "default", dragonScale));
        int[] ginger = {c(214, 140, 66), c(240, 230, 214), c(120, 70, 30)};
        put(N + "feline", new P("head/cat_ears", "default", "default", ginger), new P("tail/cat_tail", "default", "tabby", ginger));
        int[] hell = {c(40, 10, 12), c(150, 24, 24), c(18, 4, 4)};
        for (String f : List.of(F + "fiend", F + "fiend_two", F + "fiend_three"))
            put(f, new P("horns/devil_horns", "default", "gradient", hell), new P("tail/devil_tail", "with_tip", "default", hell));
        int[] skin = {c(232, 196, 166), c(210, 170, 140), c(190, 150, 120)};
        for (String e : List.of(F + "elf", F + "elf_two")) put(e, new P("head/elf_ears", "default", "default", skin));
        put(N + "avian", new P("tail/bird_tail", "default", "default", new int[]{c(236, 232, 224), c(150, 110, 70), c(60, 50, 40)}));
        int[] sea = {c(64, 120, 170), c(160, 210, 220), c(30, 60, 90)};
        put(N + "merling", new P("tail/shark_tail", "default", "default", sea), new P("head/axolotl_gills", "default", "default", sea));
        put(N + "siren", new P("tail/shark_tail", "default", "default", sea), new P("head/small_side_frills", "default", "default", sea));
        put(N + "hiveling", new P("tail/bee_abdomen", "with_stinger", "striped", new int[]{c(240, 190, 40), c(30, 24, 16), c(255, 240, 200)}));
        put(N + "arachnid", new P("tail/bee_abdomen", "no_stinger", "striped", new int[]{c(40, 32, 30), c(110, 20, 20), c(20, 16, 16)}));
        put(N + "gorgon", new P("tail/dragon_tail", "lizard_tail", "striped", new int[]{c(70, 110, 50), c(150, 160, 70), c(30, 40, 20)}));
        put(N + "sylvan", new P("head/leaves", "default", "default", new int[]{c(70, 140, 50), c(50, 100, 40), c(120, 90, 50)}));
        put(N + "sporeling", new P("head/mushrooms", "default", "spots", new int[]{c(190, 40, 40), c(240, 236, 226), c(200, 180, 150)}));
        put(N + "sculkborn", new P("head/sculk_shrieker", "default", "vanilla", new int[]{c(20, 40, 50), c(40, 200, 200), c(10, 20, 25)}));
    }

    private static void put(String race, P... parts) {
        RACE.put(race, List.of(parts));
    }

    /** Body slot a part occupies (one part per slot). */
    static String slot(String path) {
        int i = path.indexOf(':');
        String p = i >= 0 ? path.substring(i + 1) : path;
        if (p.startsWith("horns/")) return "head/horns";
        if (p.startsWith("tail/")) return "body/tail";
        if (p.startsWith("wings/")) return "body/wings";
        if (p.startsWith("muzzle/")) return "head/face";
        String n = p.substring(p.indexOf('/') + 1);
        return switch (n) {
            case "antlers", "cat_ears", "fox_ears", "panda_ears", "round_ears", "small_cat_ears", "tall_ears" -> "head/top_ears";
            case "axolotl_gills", "elf_ears", "flower_crown", "large_side_frills", "small_side_frills", "strider_whiskers" -> "head/sides";
            default -> "head/top_center";
        };
    }

    /** The race's parts plus the player's own parts on slots the race leaves free. */
    public static PartsData merge(ServerPlayer sp, PartsData own) {
        List<P> race = RACE.get(OriginsCompat.race(sp));
        if (race == null || race.isEmpty()) return own;
        PartsData out = new PartsData();
        java.util.Set<String> taken = new java.util.HashSet<>();
        for (P p : race) {
            String slot = slot(p.id), sub = p.sub, tex = p.tex;
            int[] tints = p.tints.clone();
            // The race decides the shape; the player may recolour it (and pick its variant) in the Tails editor.
            IPartInfo mine = own == null ? null : own.getPartInfos().stream()
                    .filter(pi -> !pi.isEmpty() && slot.equals(slot(pi.getPartId().toString()))).findFirst().orElse(null);
            if (mine != null) {
                int[] t = mine.getTints();
                if (t != null && t.length == tints.length) tints = t.clone();
                if (mine.getPartId().toString().equals("tailslegacy:" + p.id)) {
                    sub = mine.getSubTypeId();
                    tex = mine.getTextureId();
                }
            }
            out.addPartInfo(new ServerPartInfo(TailsPlatform.get().parseResourceLocation("tailslegacy:" + p.id), sub, tex, tints));
            taken.add(slot);
        }
        if (own != null)
            for (IPartInfo pi : own.getPartInfos())
                if (!pi.isEmpty() && !taken.contains(slot(pi.getPartId().toString()))) out.addPartInfo(pi.clone());
        return out;
    }

    /** Stores the merged parts and sends them to everyone (the player too: our client mixin shows them on themself). */
    public static void apply(ServerPlayer sp, PartsData own) {
        if (own != null) OWN.put(sp.getUUID(), own);
        PartsData data = merge(sp, OWN.get(sp.getUUID()));
        ServerPlayerPartManager.get().set(sp.getUUID(), data);
        S2CPlayerDataMessage msg = new S2CPlayerDataMessage(sp.getUUID(), data);
        for (ServerPlayer p : sp.server.getPlayerList().getPlayers())
            if (p.connection.hasChannel(S2CPlayerDataMessage.TYPE)) PacketDistributor.sendToPlayer(p, msg);
    }

    private static final Map<UUID, String> LAST_RACE = new HashMap<>();
    /** What each player chose in the editor (their own upload), kept apart from the merged race result. */
    private static final Map<UUID, PartsData> OWN = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.LOWEST, PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) LAST_RACE.put(sp.getUUID(), "\u0000");   // force a push on the next check
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            LAST_RACE.remove(e.getEntity().getUUID());
            OWN.remove(e.getEntity().getUUID());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            MinecraftServer s = e.getServer();
            if (s.getTickCount() % 20 != 7) return;
            for (ServerPlayer sp : s.getPlayerList().getPlayers()) {
                String race = OriginsCompat.race(sp);
                if (race.equals(LAST_RACE.get(sp.getUUID()))) continue;
                LAST_RACE.put(sp.getUUID(), race);
                apply(sp, null);
            }
        });
    }
}
