package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import io.netty.buffer.ByteBuf;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameRules;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** What the lineage screen and the server tell each other, and the world rule behind the memories. Loads without NeoOrigins. */
public final class LineageNet {
    private LineageNet() {}

    /** On: the four lineages evolve by memories. Off: by the hunt, as NeoOrigins counts it. */
    public static GameRules.Key<GameRules.BooleanValue> rule;

    /** Client: the last word of the server; empty until it speaks (an older server never does). */
    public static volatile CompoundTag client = new CompoundTag();

    /** race, tier, on, m:{id:{n how far, s state}}, have, kinds, hunt, ready, first (next to settle), wait (its dawns), early (Coração Caído: era). */
    public record Sync(CompoundTag tag) implements CustomPacketPayload {
        public static final Type<Sync> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "lineage"));
        public static final StreamCodec<ByteBuf, Sync> CODEC = ByteBufCodecs.COMPOUND_TAG.map(Sync::new, Sync::tag);

        @Override
        public Type<Sync> type() { return TYPE; }
    }

    /** The player takes the next form. */
    public record Accept(boolean yes) implements CustomPacketPayload {
        public static final Type<Accept> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "lineage_accept"));
        public static final StreamCodec<ByteBuf, Accept> CODEC = ByteBufCodecs.BOOL.map(Accept::new, Accept::yes);

        @Override
        public Type<Accept> type() { return TYPE; }
    }

    public static void register(IEventBus modBus) {
        rule = GameRules.register("hfLineageMemories", GameRules.Category.PLAYER, GameRules.BooleanValue.create(true));
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> {
            var r = e.registrar("1").optional();
            r.playToClient(Sync.TYPE, Sync.CODEC, (s, ctx) -> ctx.enqueueWork(() -> client = s.tag()));
            r.playToServer(Accept.TYPE, Accept.CODEC, (a, ctx) -> ctx.enqueueWork(() -> {
                if (a.yes() && ctx.player() instanceof ServerPlayer p && ModList.get().isLoaded("neoorigins")) LineageMemories.evolve(p);
            }));
        });
    }
}
