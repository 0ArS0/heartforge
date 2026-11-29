package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** Server -> client: "you opened these bags and got these items" (the client plays the opening animation). */
public final class BagNet {
    private BagNet() {}

    public record Open(int rank, int bags, List<ItemStack> items, List<Integer> quality) implements CustomPacketPayload {
        public static final Type<Open> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "bag_open"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Open> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Open::rank,
                ByteBufCodecs.VAR_INT, Open::bags,
                ItemStack.OPTIONAL_STREAM_CODEC.apply(ByteBufCodecs.list()), Open::items,
                ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), Open::quality,
                Open::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void register(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1")
                .playToClient(Open.TYPE, Open.CODEC, (p, ctx) -> ctx.enqueueWork(() -> dev.porting.balance.client.GachaScreen.open(p))));
    }

    static void sendOpen(ServerPlayer sp, int rank, int bags, List<ItemStack> items, List<Integer> quality) {
        PacketDistributor.sendToPlayer(sp, new Open(rank, bags, items, quality));
    }
}
