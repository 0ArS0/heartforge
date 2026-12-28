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
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * "Corpo de Chama" (comamigos_balance:fire_body), given to the races made of fire (Dracônico, Blazeling, Nascido das
 * Cinzas, Demônio, Dragão das Cavernas): they don't get thirsty. The Thirst Was Taken tick is skipped for them
 * (PlayerThirstMixin) and the client is told to hide the thirst bar (ThirstBarRendererMixin).
 */
public final class FireBody {
    private FireBody() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fire_body");
    /** Client side: the local player has the power (sent by the server). */
    public static volatile boolean clientFlag;
    private static final Map<UUID, Boolean> SENT = new HashMap<>();
    /** Only the real fire bodies (not the automaton or vampires, who merely don't thirst): cold rules. */
    private static final Map<UUID, Boolean> FIRE = new HashMap<>();
    private static int ticks;

    public record Sync(boolean on) implements CustomPacketPayload {
        public static final Type<Sync> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "fire_body"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Sync> CODEC = ByteBufCodecs.BOOL.map(Sync::new, Sync::on);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").playToClient(Sync.TYPE, Sync.CODEC,
                (p, ctx) -> ctx.enqueueWork(() -> clientFlag = p.on())));
    }

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) {
                SENT.remove(sp.getUUID());
                sync(sp);
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            SENT.remove(e.getEntity().getUUID());
            FIRE.remove(e.getEntity().getUUID());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            boolean resync = ++ticks % 20 == 0;
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                if (resync) sync(sp);
                if (Boolean.TRUE.equals(FIRE.get(sp.getUUID()))) cold(sp);
            }
        });
        // the cold is the bane of a body made of fire: freezing damage is doubled
        bus.addListener(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && Boolean.TRUE.equals(FIRE.get(sp.getUUID()))
                    && e.getSource().is(net.minecraft.world.damagesource.DamageTypes.FREEZE)) {
                e.setAmount(e.getAmount() * 2f);
            }
        });
    }

    private static final Map<UUID, Boolean> WARNED = new HashMap<>();

    /**
     * Inner heat against the cold: in powder snow the body freezes at half speed (and steams); out of it, it thaws
     * much faster. Called after vanilla's own freeze update every tick.
     */
    private static void cold(ServerPlayer sp) {
        int f = sp.getTicksFrozen();
        if (f <= 0) {
            WARNED.remove(sp.getUUID());
            return;
        }
        var l = sp.serverLevel();
        if (sp.isInPowderSnow) {
            if (sp.tickCount % 2 == 0) sp.setTicksFrozen(f - 1);              // vanilla adds 1 per tick: net half speed
            if (sp.tickCount % 5 == 0) {
                l.sendParticles(net.minecraft.core.particles.ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1.0, sp.getZ(),
                        3, 0.3, 0.4, 0.3, 0.02);
            }
            if (sp.tickCount % 20 == 0) {
                l.playSound(null, sp.blockPosition(), net.minecraft.sounds.SoundEvents.FIRE_EXTINGUISH,
                        net.minecraft.sounds.SoundSource.PLAYERS, 0.35f, 1.3f + sp.getRandom().nextFloat() * 0.3f);
            }
            if (WARNED.put(sp.getUUID(), true) == null) {
                sp.displayClientMessage(net.minecraft.network.chat.Component.translatable("comamigos_balance.fire_body.cold")
                        .withStyle(net.minecraft.ChatFormatting.AQUA), true);
            }
        } else {
            sp.setTicksFrozen(Math.max(0, f - 3));                             // thaws much faster than anyone else
            if (sp.tickCount % 6 == 0) {
                l.sendParticles(net.minecraft.core.particles.ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1.2, sp.getZ(),
                        1, 0.25, 0.3, 0.25, 0.01);
            }
        }
    }

    /** Burst of steam and an instant thaw (used by the dragon breath). */
    public static void thaw(ServerPlayer sp) {
        if (sp.getTicksFrozen() <= 0 && !sp.isInPowderSnow) return;
        sp.setTicksFrozen(0);
        var l = sp.serverLevel();
        l.sendParticles(net.minecraft.core.particles.ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1.0, sp.getZ(), 25, 0.6, 0.6, 0.6, 0.05);
        l.playSound(null, sp.blockPosition(), net.minecraft.sounds.SoundEvents.FIRE_EXTINGUISH, net.minecraft.sounds.SoundSource.PLAYERS, 0.9f, 0.8f);
        var base = sp.blockPosition();
        for (var pos : net.minecraft.core.BlockPos.betweenClosed(base.offset(-1, -1, -1), base.offset(1, 2, 1))) {
            var st = l.getBlockState(pos);
            if ((st.is(net.minecraft.world.level.block.Blocks.POWDER_SNOW) || st.is(net.minecraft.world.level.block.Blocks.SNOW))
                    && l.mayInteract(sp, pos)) {
                l.removeBlock(pos, false);
            }
        }
    }

    private static void sync(ServerPlayer sp) {
        FIRE.put(sp.getUUID(), ModList.get().isLoaded("neoorigins") && OriginsCompat.hasPower(sp, POWER));
        boolean on = has(sp);
        Boolean old = SENT.put(sp.getUUID(), on);
        if (old == null || old != on) PacketDistributor.sendToPlayer(sp, new Sync(on));
    }

    public static boolean has(ServerPlayer sp) {
        if (!ModList.get().isLoaded("neoorigins")) return false;
        // fire bodies and the automaton never thirst; neither does the undead blood of a vampire (race or Vampirism)
        return OriginsCompat.hasPower(sp, POWER) || OriginsCompat.hasPower(sp, AutomatonCore.ENERGY)
                || "neoorigins:vampire".equals(OriginsCompat.race(sp)) || RaceRules.isVampirismVampire(sp)
                || FallenHeart.is(sp) && !TakenHearts.thirsts(sp)   // no heart, no thirst: some of the hearts he takes bring it back
                || EntRace.is(sp);   // the Ent's own Hidratação replaces thirst
    }

    /** Called from the Thirst mixin, on both sides. */
    public static boolean exempt(Player p) {
        if (p instanceof ServerPlayer sp) return Boolean.TRUE.equals(SENT.get(sp.getUUID()));   // refreshed every second
        return p != null && p.level().isClientSide && clientFlag;
    }
}
