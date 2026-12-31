package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BeehiveBlock;
import net.minecraft.world.level.block.entity.BeehiveBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * What only the server knows of a hive or a bee somebody is looking at: how many are inside, where home is. The eye
 * (client/BeesOnSight) asks, this answers. Our own messages, because Jade on a dedicated server brings it down as soon
 * as somebody looks at a block that holds liquid (its clash with Thirst, docs/PROBLEMAS-CONHECIDOS.md).
 */
public final class BeeSight {
    private BeeSight() {}

    private static final int HOME_RANGE = 32, SIGHT = 32, WAIT_TICKS = 4;

    /** A hive at pos (bee < 0) or the bee with that entity id. */
    public record Look(BlockPos pos, int bee) implements CustomPacketPayload {
        public static final Type<Look> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "bee_look"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Look> CODEC = StreamCodec.composite(
                BlockPos.STREAM_CODEC, Look::pos, ByteBufCodecs.INT, Look::bee, Look::new);

        @Override
        public Type<Look> type() { return TYPE; }
    }

    public record Seen(Look what, CompoundTag tag) implements CustomPacketPayload {
        public static final Type<Seen> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "bee_seen"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Seen> CODEC = StreamCodec.composite(
                Look.CODEC, Seen::what, ByteBufCodecs.COMPOUND_TAG, Seen::tag, Seen::new);

        @Override
        public Type<Seen> type() { return TYPE; }
    }

    /** Client side: the last answer and when it came. */
    public static volatile Seen last;
    public static volatile long lastAt;

    private static final Map<ServerPlayer, Integer> asked = new WeakHashMap<>();

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> {
            var r = e.registrar("1").optional();
            r.playToServer(Look.TYPE, Look.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                if (ctx.player() instanceof ServerPlayer sp) answer(sp, p);
            }));
            r.playToClient(Seen.TYPE, Seen.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                last = p;
                lastAt = System.currentTimeMillis();
            }));
        });
    }

    private static void answer(ServerPlayer sp, Look what) {
        int now = sp.server.getTickCount();
        Integer before = asked.put(sp, now);
        if (before != null && now - before < WAIT_TICKS) return;
        Level level = sp.level();
        CompoundTag d = null;
        if (what.bee() >= 0) {
            if (level.getEntity(what.bee()) instanceof Bee bee && bee.distanceToSqr(sp) <= SIGHT * SIGHT) d = bee(level, bee);
        } else if (what.pos().distToCenterSqr(sp.position()) <= SIGHT * SIGHT && level.isLoaded(what.pos())
                && level.getBlockEntity(what.pos()) instanceof BeehiveBlockEntity hive) {
            d = hive(level, what.pos(), hive);
        }
        if (d != null) PacketDistributor.sendToPlayer(sp, new Seen(what, d));
    }

    private static CompoundTag hive(Level level, BlockPos pos, BeehiveBlockEntity hive) {
        CompoundTag d = new CompoundTag();
        int pollen = 0, young = 0;
        List<BeehiveBlockEntity.Occupant> in = hive.collectComponents().getOrDefault(DataComponents.BEES, List.of());
        for (BeehiveBlockEntity.Occupant o : in) {
            CompoundTag bee = o.entityData().copyTag();
            if (bee.getBoolean("HasNectar")) pollen++;
            if (bee.getInt("Age") < 0) young++;
        }
        d.putInt("in", in.size());
        d.putInt("room", room());
        d.putInt("pollen", pollen);
        d.putInt("young", young);
        d.putInt("out", level.getEntitiesOfClass(Bee.class, new AABB(pos).inflate(HOME_RANGE), b -> pos.equals(b.getHivePos())).size());
        d.putBoolean("smoke", hive.isSedated());
        BlockState s = level.getBlockState(pos);
        if (s.hasProperty(BeehiveBlock.FACING)) {
            Direction front = s.getValue(BeehiveBlock.FACING);
            BlockPos door = pos.relative(front);
            d.putBoolean("shut", level.isLoaded(door) && !level.getBlockState(door).getCollisionShape(level, door).isEmpty());
        }
        d.putBoolean("rest", level.isNight() || level.isRaining());
        return d;
    }

    private static CompoundTag bee(Level level, Bee bee) {
        CompoundTag d = new CompoundTag();
        BlockPos home = bee.getHivePos();
        if (home != null) {
            d.putInt("home", away(bee, home));
            if (level.isLoaded(home)) {
                BlockState s = level.getBlockState(home);
                if (s.hasProperty(BeehiveBlock.HONEY_LEVEL)) d.putInt("honey", s.getValue(BeehiveBlock.HONEY_LEVEL));
            }
        }
        BlockPos flower = bee.getSavedFlowerPos();
        if (flower != null && level.isLoaded(flower)) {
            BlockState s = level.getBlockState(flower);
            if (!s.isAir()) {
                d.putInt("flower", away(bee, flower));
                d.putString("flower_name", s.getBlock().getDescriptionId());
            }
        }
        return d;
    }

    private static int away(Bee bee, BlockPos to) {
        return (int) Math.round(Math.sqrt(to.distToCenterSqr(bee.position())));
    }

    private static boolean roomLooked;
    private static java.lang.reflect.Field roomField;

    /** How many bees fit in a hive: 3 by the game's own rule, more when the pack's bees are small. */
    private static int room() {
        try {
            if (!roomLooked) {
                roomLooked = true;
                roomField = Class.forName("com.serilum.realisticbees_common_neoforge.config.ConfigHandler").getField("beeHiveBeeSpace");
            }
            if (roomField != null) return roomField.getInt(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // not in this pack
        }
        return BeehiveBlockEntity.MAX_OCCUPANTS;
    }
}
