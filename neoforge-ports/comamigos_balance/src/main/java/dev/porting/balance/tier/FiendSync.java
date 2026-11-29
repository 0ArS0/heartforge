package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * Tells each client which Demônio powers its own player has (NeoOrigins does not expose powers on the client side), the
 * same way FireBody syncs "Corpo de Chama": Toque Infernal (the client must cancel its own empty-hand click) and Óleos de
 * Magma (client-side lava fog). Sent on login and re-checked every second.
 */
public final class FiendSync {
    private FiendSync() {}

    public static final int TOUCH = 1, MAGMA = 2, DEVOURER = 4;
    /** Client side: the local player's bits (sent by the server). */
    public static volatile int clientBits;
    private static final Map<UUID, Integer> SENT = new HashMap<>();
    private static int ticks;

    public record Flags(int bits) implements CustomPacketPayload {
        public static final Type<Flags> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "fiend_flags"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Flags> CODEC = ByteBufCodecs.VAR_INT.map(Flags::new, Flags::bits);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").playToClient(Flags.TYPE, Flags.CODEC,
                (p, ctx) -> ctx.enqueueWork(() -> clientBits = p.bits())));
    }

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) {
                SENT.remove(sp.getUUID());
                sync(sp);
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> SENT.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (++ticks % 20 != 0) return;
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) sync(sp);
        });
    }

    private static void sync(ServerPlayer sp) {
        int bits = (OriginsCompat.hasPower(sp, InfernalTouch.POWER) ? TOUCH : 0) | (OriginsCompat.hasPower(sp, MAGMA_OILS) ? MAGMA : 0)
                | (OriginsCompat.hasPower(sp, FiendFlesh.POWER) ? DEVOURER : 0);
        Integer old = SENT.put(sp.getUUID(), bits);
        if (old == null || old != bits) PacketDistributor.sendToPlayer(sp, new Flags(bits));
    }

    public static final ResourceLocation MAGMA_OILS = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_magma_oils");

    /** Server side: what was last told to this player (at most a second old). */
    public static boolean serverHas(ServerPlayer sp, int bit) {
        Integer b = SENT.get(sp.getUUID());
        return b != null && (b & bit) != 0;
    }

    public static boolean clientHas(int bit) {
        return (clientBits & bit) != 0;
    }
}
