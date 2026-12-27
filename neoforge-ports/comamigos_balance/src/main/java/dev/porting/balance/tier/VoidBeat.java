package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.List;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** One beat of an open Vazio, for everyone who sees him: who, how far it reaches (0 = it closed) and what it holds. Looks only. */
public record VoidBeat(int who, int radius, List<Integer> held) implements CustomPacketPayload {
    static final int MOST = 24;                                    // threads drawn at once
    public static final Type<VoidBeat> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "void_beat"));
    public static final StreamCodec<io.netty.buffer.ByteBuf, VoidBeat> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, VoidBeat::who,
            ByteBufCodecs.VAR_INT, VoidBeat::radius, ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list(MOST)), VoidBeat::held, VoidBeat::new);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").playToClient(TYPE, CODEC,
                (b, ctx) -> ctx.enqueueWork(() -> dev.porting.balance.client.VoidClient.beat(b))));
    }

    static void send(ServerPlayer p, int radius, List<Integer> held) {
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new VoidBeat(p.getId(), radius, held));
    }
}
