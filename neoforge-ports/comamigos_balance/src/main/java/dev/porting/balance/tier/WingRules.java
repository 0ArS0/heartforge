package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Fantastic Wings by race only: winged races grow their wings (via the mod's own /wings command), the wing potions
 * and the bat-blood cure do nothing, and the wings stay dormant (folded, no flight) until the group reaches
 * FLIGHT_TIER (FlightCapabilityMixin).
 */
public final class WingRules {
    private WingRules() {}

    public static final int FLIGHT_TIER = 5;
    static final String N = "neoorigins:", F = "origins_fantasy:";
    static final Map<String, String> WINGS = Map.of(
            N + "draconic", "dragon", N + "avian", "parrot", N + "vampire", "bat", N + "hiveling", "monarch_butterfly",
            F + "fae", "fairy", F + "fae_two", "fairy");

    private static final Map<UUID, String> APPLIED = new HashMap<>();

    /** Client and server: may this player actually fly with their wings now? */
    public static boolean flightAwake(Player p) {
        if (p instanceof net.minecraft.server.level.ServerPlayer sp) return WingLoad.awake(sp);
        if (p.level().isClientSide && p.isLocalPlayer())
            return WingLoad.clientAwake || (!WingLoad.clientGlideOnly && TierSync.known() >= FLIGHT_TIER);
        return p.level().isClientSide ? TierSync.known() >= FLIGHT_TIER : Tiers.current(p.getServer()) >= FLIGHT_TIER;
    }

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> APPLIED.remove(e.getEntity().getUUID()));
        bus.addListener(PlayerEvent.PlayerRespawnEvent.class, e -> APPLIED.remove(e.getEntity().getUUID()));   // death sheds wings
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> APPLIED.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            MinecraftServer s = e.getServer();
            if (s.getTickCount() % 20 != 13) return;
            for (ServerPlayer sp : s.getPlayerList().getPlayers()) {
                String want = WINGS.getOrDefault(OriginsCompat.race(sp), "");
                // the wings of a young Dracônico (client.DragonWings) cannot carry him yet: these are the ones that fly
                if (WingLoad.DRACONIC.equals(OriginsCompat.race(sp)) && WingLoad.raceTier(sp) < WingLoad.RACE_AWAKEN) want = "";
                if (want.equals(APPLIED.get(sp.getUUID()))) continue;
                String name = sp.getGameProfile().getName();
                run(s, want.isEmpty() ? "wings take " + name : "wings give " + name + " fantasticwings:" + want);
                APPLIED.put(sp.getUUID(), want);
            }
        });
        bus.addListener(LivingEntityUseItemEvent.Start.class, e -> {
            if (e.getEntity() instanceof Player p && wingBrew(e.getItem())) {
                e.setCanceled(true);
                refuse(p);
            }
        });
        bus.addListener(PlayerInteractEvent.RightClickItem.class, e -> {
            if (wingBrew(e.getItemStack())) {
                e.setCanceled(true);
                refuse(e.getEntity());
            }
        });
    }

    /** A Fantastic Wings growth potion or the bat-blood cure (any bottle form). */
    static boolean wingBrew(ItemStack st) {
        var pc = st.get(DataComponents.POTION_CONTENTS);
        if (pc != null && pc.potion().isPresent()) {
            var key = pc.potion().get().unwrapKey();
            if (key.isPresent() && key.get().location().getNamespace().equals("fantasticwings")) return true;
        }
        var id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(st.getItem());
        return id.getNamespace().equals("fantasticwings") && id.getPath().contains("bottle");
    }

    private static void refuse(Player p) {
        if (!p.level().isClientSide)
            p.displayClientMessage(Component.literal("O frasco não responde a você: asas nascem do sangue, não de poções.")
                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC), true);
    }

    private static void run(MinecraftServer s, String cmd) {
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput().withPermission(4), cmd);
    }
}
