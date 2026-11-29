package dev.porting.balance.tier;

import com.cyberday1.neoorigins.api.event.OriginChangedEvent;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * One player per race: a race chosen by someone (online or not) is refused to everybody else, and the race picker
 * reopens for them. Leaving a race frees it. Claims live in world SavedData; races held before this rule are claimed
 * by whoever logs in with them first.
 */
public final class RaceClaims extends SavedData {
    private static final String NAME = "comamigos_race_claims";
    private static final ResourceLocation RACE_LAYER = ResourceLocation.parse("neoorigins:origin");
    /** race id -> owner */
    private final Map<String, UUID> owners = new HashMap<>();
    private final Map<UUID, String> names = new HashMap<>();
    private static final Map<UUID, Integer> REOPEN = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.LOWEST, false, OriginChangedEvent.class, e -> {
            if (!RACE_LAYER.equals(e.getLayer()) || !(e.getEntity() instanceof ServerPlayer sp)) return;
            RaceClaims c = get(sp.server);
            ResourceLocation nw = e.getNewOrigin(), old = e.getOldOrigin();
            // a world played alone (a copy of the shared one included) has nobody to share the lineages with
            if (nw != null && !sp.server.isSingleplayer()) {
                UUID owner = c.owners.get(nw.toString());
                if (owner != null && !owner.equals(sp.getUUID()) && stillHolds(sp.server, owner, nw.toString())) {
                    e.setCanceled(true);
                    String who = c.names.getOrDefault(owner, "outra alma");
                    sp.sendSystemMessage(Component.literal("Esta linhagem já tem herdeiro neste mundo: " + who
                            + ". O sangue não se repete; escolha outro caminho.").withStyle(ChatFormatting.GOLD));
                    REOPEN.put(sp.getUUID(), 10);
                    return;
                }
            }
            if (old != null && sp.getUUID().equals(c.owners.get(old.toString()))) c.owners.remove(old.toString());
            if (nw != null) {
                c.owners.put(nw.toString(), sp.getUUID());
                c.names.put(sp.getUUID(), sp.getGameProfile().getName());
            }
            c.setDirty();
        });
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            String race = OriginsCompat.race(sp);
            if (race.isEmpty()) return;
            RaceClaims c = get(sp.server);
            c.names.put(sp.getUUID(), sp.getGameProfile().getName());
            c.owners.putIfAbsent(race, sp.getUUID());
            c.setDirty();
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (REOPEN.isEmpty()) return;
            REOPEN.replaceAll((k, v) -> v - 1);
            REOPEN.entrySet().removeIf(en -> {
                if (en.getValue() > 0) return false;
                ServerPlayer sp = e.getServer().getPlayerList().getPlayer(en.getKey());
                if (sp != null && OriginsCompat.race(sp).isEmpty())
                    PacketDistributor.sendToPlayer(sp, new com.cyberday1.neoorigins.network.payload.OpenOriginScreenPayload(false, false, List.of(RACE_LAYER)));
                return true;
            });
        });
    }

    /** An online owner is checked live (they may have changed race through another path); an offline one keeps it. */
    private static boolean stillHolds(MinecraftServer server, UUID owner, String race) {
        ServerPlayer p = server.getPlayerList().getPlayer(owner);
        return p == null || race.equals(OriginsCompat.race(p));
    }

    static RaceClaims get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(RaceClaims::new, RaceClaims::load, null), NAME);
    }

    private static RaceClaims load(CompoundTag tag, HolderLookup.Provider r) {
        RaceClaims c = new RaceClaims();
        CompoundTag o = tag.getCompound("owners"), n = tag.getCompound("names");
        for (String k : o.getAllKeys()) c.owners.put(k, o.getUUID(k));
        for (String k : n.getAllKeys()) {
            try {
                c.names.put(UUID.fromString(k), n.getString(k));
            } catch (IllegalArgumentException ignored) {
            }
        }
        return c;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider r) {
        CompoundTag o = new CompoundTag(), n = new CompoundTag();
        owners.forEach(o::putUUID);
        names.forEach((k, v) -> n.putString(k.toString(), v));
        tag.put("owners", o);
        tag.put("names", n);
        return tag;
    }
}
