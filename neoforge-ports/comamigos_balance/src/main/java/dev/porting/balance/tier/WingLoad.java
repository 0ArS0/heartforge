package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * Armour weight against wings. Load = armour + toughness of the worn pieces (leather 7, chain 12, iron 15,
 * diamond 28, netherite 32). Wing strength s (0..6) = the player's own race evolution (0..3) + the group's tiers
 * beyond the awakening (V..VIII -> 0..3). Up to FREE the wings don't notice; between FREE and LIMIT flight sinks,
 * slows and tires (scaled); above LIMIT the wings cannot lift at all.
 * FREE = 8 + 4s, LIMIT = 18 + 4s: a fresh winged at Tier V flies in leather, struggles in chain/iron, is grounded in
 * diamond; a fully evolved one at Tier VIII flies freely even in netherite.
 * A Dracônico at Ápice (Ancestral) has dragon wings that really beat (#dragonFlight) and +2 strength (cap 6): at
 * Tier V that is s = 5, FREE 28 / LIMIT 38, so diamond (28) flies freely and netherite (32) flies heavy (40%).
 */
public final class WingLoad {
    private WingLoad() {}

    static int clientStrength;
    /** Client: the server says this player's wings are awake (group Tier V, or their own race at Ascendido). */
    static volatile boolean clientAwake;
    /** Client: this player's wings only glide, like an elytra (Dracônico). */
    static volatile boolean clientGlideOnly;
    /** Client: this player's dragon wings beat for real (Dracônico at Ápice). */
    static volatile boolean clientDragonFlight;
    static final int DRAGON_FLIGHT_STAGE = 3;   // Ápice / Ancestral
    static final int DRAGON_STRENGTH_BONUS = 2;
    static final String DRACONIC = "neoorigins:draconic";
    static final int RACE_AWAKEN = 2;   // Ascendido
    private static final Map<UUID, Integer> SENT = new HashMap<>();
    private static final Map<UUID, Integer> STATE = new HashMap<>();   // 0 light, 1 heavy, 2 grounded

    public record Sync(int strength) implements CustomPacketPayload {
        public static final Type<Sync> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "wing_load"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Sync> CODEC = ByteBufCodecs.VAR_INT.map(Sync::new, Sync::strength);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").optional().playToClient(Sync.TYPE, Sync.CODEC,
                (p, ctx) -> ctx.enqueueWork(() -> {
                    // payload = strength + 100 if awake + 1000 if glide-only + 10000 if dragon flight
                    clientStrength = p.strength() % 100;
                    clientAwake = p.strength() % 1000 >= 100;
                    clientGlideOnly = p.strength() % 10000 >= 1000;
                    clientDragonFlight = p.strength() >= 10000;
                })));
    }

    static int load(Player p) {
        int l = 0;
        for (EquipmentSlot s : new EquipmentSlot[]{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
            ItemStack st = p.getItemBySlot(s);
            if (st.getItem() instanceof ArmorItem a) l += a.getDefense() + Math.round(a.getToughness());
        }
        return l;
    }

    static int strength(Player p) {
        if (!(p instanceof ServerPlayer sp)) return clientStrength;
        int group = Math.max(0, Math.min(3, Tiers.current(sp.server) - WingRules.FLIGHT_TIER));
        int s = group + raceTier(sp);
        return dragonFlight(sp) ? Math.min(6, s + DRAGON_STRENGTH_BONUS) : s;
    }

    /** The player's own race evolution (0 base, 1 Evolved, 2 Ascended, 3 Apex). */
    static int raceTier(ServerPlayer sp) {
        try {
            var data = sp.getData(com.cyberday1.neoorigins.attachment.OriginAttachments.originData());
            return Math.max(0, Math.min(3, data.getEvolutionTier()));
        } catch (Throwable ignored) {
            return 0;
        }
    }

    /** Server: wings awake for the group (Tier V+) or for this player's own evolution (Ascendido+). */
    static boolean awake(ServerPlayer sp) {
        if (DRACONIC.equals(OriginsCompat.race(sp))) return raceTier(sp) >= RACE_AWAKEN;   // dragon wings: they carry him from Ascendente on (owner, 2026-12-26; before: Despertar)
        return Tiers.current(sp.server) >= WingRules.FLIGHT_TIER || raceTier(sp) >= RACE_AWAKEN;
    }

    /**
     * Young dragon wings carry like an elytra: they glide and dive, they never flap upwards, and they open only in the
     * air. At Ápice they beat for real instead (#dragonFlight).
     */
    public static boolean glideOnly(Player p) {
        if (p instanceof ServerPlayer sp) return DRACONIC.equals(OriginsCompat.race(sp)) && raceTier(sp) < DRAGON_FLIGHT_STAGE;
        return p.level().isClientSide && p.isLocalPlayer() && clientGlideOnly;
    }

    /**
     * Dracônico at Ápice: real flapping flight, with the elytra glide whenever he stops beating. The wings still never
     * open on the ground: he takes off with the Impulso Alar (WingDash), a downward beat that opens them.
     */
    public static boolean dragonFlight(Player p) {
        if (p instanceof ServerPlayer sp) return DRACONIC.equals(OriginsCompat.race(sp)) && raceTier(sp) >= DRAGON_FLIGHT_STAGE;
        return p.level().isClientSide && p.isLocalPlayer() && clientDragonFlight;
    }

    /** 0 = no burden, 1 = wings can't lift; in between, how badly the armour drags. */
    public static float burden(Player p) {
        int s = strength(p), free = 8 + 4 * s, limit = 18 + 4 * s, l = load(p);
        if (l <= free) return 0f;
        return Math.min(1f, (l - free) / (float) (limit - free));
    }

    public static boolean grounded(Player p) {
        return burden(p) >= 1f;
    }

    /** Called every tick while flying (FlightCapabilityMixin), both sides. */
    public static void flying(Player p) {
        float b = burden(p);
        if (b <= 0f) return;
        if (p.level().isClientSide) {
            Vec3 v = p.getDeltaMovement();
            p.setDeltaMovement(v.x * (1 - 0.05 * b), v.y - 0.035 * b, v.z * (1 - 0.05 * b));
        } else {
            p.causeFoodExhaustion(0.02f * b);
        }
    }

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            SENT.remove(e.getEntity().getUUID());
            STATE.remove(e.getEntity().getUUID());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (e.getServer().getTickCount() % 20 != 11) return;
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                int s = strength(sp) + (awake(sp) ? 100 : 0) + (glideOnly(sp) ? 1000 : 0) + (dragonFlight(sp) ? 10000 : 0);
                Integer old = SENT.put(sp.getUUID(), s);
                if ((old == null || old != s) && sp.connection.hasChannel(Sync.TYPE)) PacketDistributor.sendToPlayer(sp, new Sync(s));
                if (!WingRules.WINGS.containsKey(OriginsCompat.race(sp)) || !WingRules.flightAwake(sp)) continue;
                float b = burden(sp);
                int st = b >= 1f ? 2 : b > 0f ? 1 : 0;
                Integer prev = STATE.put(sp.getUUID(), st);
                if (prev == null || prev == st) continue;
                String msg = st == 2 ? "O peso do metal prende suas asas ao chão: elas ainda não têm força para tanto."
                        : st == 1 ? "Suas asas sentem o peso da armadura: o voo será lento, baixo e cansativo."
                        : "Suas asas se soltam, leves de novo.";
                sp.displayClientMessage(Component.literal(msg).withStyle(st == 0 ? ChatFormatting.AQUA : ChatFormatting.GOLD, ChatFormatting.ITALIC), true);
            }
        });
    }
}
