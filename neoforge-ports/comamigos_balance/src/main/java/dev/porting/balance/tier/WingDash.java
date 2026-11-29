package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * Dracônico, "Impulso Alar" (NeoOrigins active ability -> /heartforge impulso): the wings snap open for a short dash.
 * A leap more than a dash (owner, 2026-11-25): on the ground it throws the player well up and a little forwards. In the
 * air: a short lift and a nudge forwards, the fall is broken and slowed for a moment, never real flight. No damage, pushes nobody. 20 Fogo Interior (the ready mixture), 30 s cooldown. Text in draconic_wing_dash.json.
 */
public final class WingDash {
    private WingDash() {}

    static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "draconic_wing_dash");
    // Fogo Interior burnt: up to 30 (40 when sprinting), at least 15; the dash is as strong as the fire behind it
    static final float MIN_FIRE = 15f, MAX_FIRE = 30f, MAX_FIRE_SPRINT = 40f;
    static final double GROUND_PUSH = 0.6, GROUND_LIFT = 1.0, AIR_PUSH = 0.55, AIR_LIFT = 0.55, SPRINT_REACH = 1.3;
    // by race evolution: Escamado, Despertar, Ascendente, Ancestral
    static final double[] STAGE_POWER = {0.85, 1.0, 1.15, 1.3};
    static final int[] STAGE_COOLDOWN = {700, 600, 500, 400};
    private static final Map<UUID, Long> READY = new HashMap<>();

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> READY.remove(e.getEntity().getUUID()));
    }

    public static void registerCommand(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("heartforge").then(Commands.literal("impulso").executes(c -> {
            if (c.getSource().getEntity() instanceof ServerPlayer sp && OriginsCompat.hasPower(sp, POWER)) dash(sp);
            return 1;
        })));
    }

    private static void say(ServerPlayer sp, String s, ChatFormatting c) {
        sp.displayClientMessage(Component.literal(s).withStyle(c), true);
    }

    private static void dash(ServerPlayer sp) {
        ServerLevel l = sp.serverLevel();
        long t = l.getGameTime();
        long ready = READY.getOrDefault(sp.getUUID(), 0L);
        if (t < ready) {
            say(sp, "Impulso Alar: as asas ainda tremem, prontas em " + ((ready - t) / 20 + 1) + " s.", ChatFormatting.GRAY);
            return;
        }
        if (sp.isInWaterOrBubble() || sp.isPassenger() || sp.isFallFlying()) {
            say(sp, "Impulso Alar: não há espaço para abrir as asas aqui.", ChatFormatting.GRAY);
            return;
        }
        boolean sprint = sp.isSprinting();
        float want = sprint ? MAX_FIRE_SPRINT : MAX_FIRE;
        float burn = Math.min(want, DragonBreath.mix(sp));
        // the wings alone are enough; Fogo Interior, when there is some ready, only adds a little to the beat
        boolean fire = burn >= MIN_FIRE && DragonBreath.spendMix(sp, burn);
        int stage = Math.max(0, Math.min(3, WingLoad.raceTier(sp)));
        READY.put(sp.getUUID(), t + STAGE_COOLDOWN[stage]);
        double power = STAGE_POWER[stage] * (fire ? 0.95 + 0.15 * (burn - MIN_FIRE) / (want - MIN_FIRE) : 0.85);   // 85% alone, 95..110% with fire
        double reach = sprint ? SPRINT_REACH : 1.0;                                                 // running carries further
        Vec3 look = sp.getLookAngle();
        Vec3 flat = new Vec3(look.x, 0, look.z);
        flat = flat.lengthSqr() < 1.0e-4 ? Vec3.directionFromRotation(0, sp.getYRot()) : flat.normalize();
        Vec3 v = sp.getDeltaMovement();
        if (sp.onGround()) {
            v = new Vec3(flat.x * GROUND_PUSH * power * reach, GROUND_LIFT * power, flat.z * GROUND_PUSH * power * reach);
        } else {
            // a beat of the wings in the air: forwards and a short lift, never more than from the ground (cooldown stops chains)
            v = new Vec3(flat.x * AIR_PUSH * power * reach, Math.max(v.y, 0.0) * 0.3 + AIR_LIFT * power, flat.z * AIR_PUSH * power * reach);
        }
        sp.resetFallDistance();
        sp.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 90, 0, false, false, true));   // the wings soften the landing
        sp.setDeltaMovement(v);
        sp.hurtMarked = true;
        sp.connection.send(new ClientboundSetEntityMotionPacket(sp));
        l.sendParticles(ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1.2, sp.getZ(), 14, 0.6, 0.3, 0.6, 0.06);
        if (fire) l.sendParticles(ParticleTypes.FLAME, sp.getX() - flat.x, sp.getY() + 1.2, sp.getZ() - flat.z, 16, 0.5, 0.3, 0.5, 0.03);
        l.playSound(null, sp.blockPosition(), SoundEvents.ENDER_DRAGON_FLAP, SoundSource.PLAYERS, 1.0f, 1.3f);
        say(sp, fire ? "Impulso Alar! (" + Math.round(burn) + " de Fogo Interior)" : "Impulso Alar!", ChatFormatting.GOLD);
    }
}
