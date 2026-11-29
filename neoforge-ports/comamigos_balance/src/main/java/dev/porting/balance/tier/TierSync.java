package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

/**
 * The server tier is needed on the client too (item attributes and tooltips depend on it).
 * Server side the value comes from TierData; remote clients get it through this packet.
 */
public final class TierSync {
    private TierSync() {}

    /** Last tier known on the logical server (updated whenever TierData loads or changes). */
    static volatile int serverTier = TierData.MIN;
    /** Last tier received from the server (remote clients). */
    static volatile int clientTier = TierData.MIN;

    public record Payload(int tier) implements CustomPacketPayload {
        public static final Type<Payload> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "tier"));
        public static final StreamCodec<ByteBuf, Payload> CODEC = ByteBufCodecs.VAR_INT.map(Payload::new, Payload::tier);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void register(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1")
                .playToClient(Payload.TYPE, Payload.CODEC, (p, ctx) -> ctx.enqueueWork(() -> clientTier = p.tier())));
    }

    /** Tier as known in this JVM: the integrated/dedicated server's value if one runs here, otherwise the synced one. */
    public static int known() {
        MinecraftServer s = ServerLifecycleHooks.getCurrentServer();
        return s != null ? serverTier : clientTier;
    }

    public static void send(ServerPlayer p, int tier) {
        PacketDistributor.sendToPlayer(p, new Payload(tier));
    }

    public static void sendAll(int tier) {
        PacketDistributor.sendToAllPlayers(new Payload(tier));
    }
}
