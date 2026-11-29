package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Talent points of the "Talentos" tree (Pufferfish's Skills, category comamigos_balance:talentos) that come from the
 * server tier: 2 at Tier I and +3 for every tier after it (23 at Tier VIII). Every player gets them, including those
 * who were offline when the heart was eaten or who join later: what each player already received is stored with the
 * world. The other points come from quests (key bosses and boss hunts, +1 each, see gen_quests.py).
 */
public final class SkillPoints {
    private SkillPoints() {}

    public static final String CATEGORY = "comamigos_balance:talentos";
    private static int ticks;

    /** Humano: +1 point at tiers I, IV and VII. */
    static int humanBonus(int tier) {
        return (tier >= 1 ? 1 : 0) + (tier >= 4 ? 1 : 0) + (tier >= 7 ? 1 : 0);
    }

    public static int pointsForTier(int tier) {
        return tier <= 0 ? 0 : 2 + 3 * (Math.min(tier, TierData.MAX) - 1);
    }

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("puffish_skills")) return;
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) sync(sp);
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (++ticks % 100 != 0) return;
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) sync(sp);
        });
    }

    private static void sync(ServerPlayer sp) {
        MinecraftServer server = sp.server;
        int tier = TierData.get(server).tier();
        Grants g = Grants.get(server);
        int had = g.granted.getOrDefault(sp.getUUID(), 0);
        if (had >= tier) return;
        int add = pointsForTier(tier) - pointsForTier(had);
        if (Signatures.isHuman(sp)) add += humanBonus(tier) - humanBonus(had);   // Versatilidade Humana
        g.granted.put(sp.getUUID(), tier);
        g.setDirty();
        if (add > 0) run(server, "puffish_skills points add " + sp.getGameProfile().getName() + " " + CATEGORY + " " + add);
    }

    /** Progression reset (admin item): talents are wiped and the tier points start over. */
    public static void reset(MinecraftServer server) {
        if (!ModList.get().isLoaded("puffish_skills")) return;
        Grants g = Grants.get(server);
        g.granted.clear();
        g.setDirty();
        for (ServerPlayer sp : server.getPlayerList().getPlayers()) {
            run(server, "puffish_skills category erase " + sp.getGameProfile().getName() + " " + CATEGORY);
        }
    }

    /** Respec: every talent locked again, all spent points refunded. */
    public static void respec(ServerPlayer sp) {
        run(sp.server, "puffish_skills skills reset " + sp.getGameProfile().getName() + " " + CATEGORY);
    }

    static void run(MinecraftServer server, String cmd) {
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput().withPermission(4), cmd);
    }

    /** Highest tier whose points each player already received. */
    static final class Grants extends SavedData {
        final Map<UUID, Integer> granted = new HashMap<>();

        static Grants get(MinecraftServer server) {
            return server.overworld().getDataStorage().computeIfAbsent(
                    new SavedData.Factory<>(Grants::new, Grants::load, null), "comamigos_talent_points");
        }

        private static Grants load(CompoundTag tag, HolderLookup.Provider registries) {
            Grants g = new Grants();
            CompoundTag m = tag.getCompound("granted");
            for (String k : m.getAllKeys()) {
                try {
                    g.granted.put(UUID.fromString(k), m.getInt(k));
                } catch (IllegalArgumentException ignored) {
                }
            }
            return g;
        }

        @Override
        public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
            CompoundTag m = new CompoundTag();
            granted.forEach((u, t) -> m.putInt(u.toString(), t));
            tag.put("granted", m);
            return tag;
        }
    }
}
