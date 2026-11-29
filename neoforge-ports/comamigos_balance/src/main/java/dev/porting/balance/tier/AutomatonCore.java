package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import dev.porting.balance.ComamigosBalance;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Automaton "Núcleo Interno". The chassis walks at -30%. The core's energy is a NeoOrigins resource
 * (comamigos_balance:automaton_energy, 0..300, +1 per second = 5 min from empty to full), drawn by NeoOrigins' own
 * resource bar (same widget as the Draconic stamina). The ability key ("/heartforge nucleo") opens the internal walls:
 * the energy flows to the legs (+40% speed, i.e. +10% over a human) and drains in about 20 s from full. Close it to
 * keep the rest. Running dry overloads the core: -45% total (like Slowness III) until it rebuilds 20%.
 * Two indicator effects show the state with a timer: "Paredes Abertas" and "Núcleo Sobrecarregado".
 */
public final class AutomatonCore {
    private AutomatonCore() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "automaton_core");
    public static final ResourceLocation ENERGY = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "automaton_energy");
    private static final ResourceLocation MOD_ID = ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "automaton_core_speed");
    private static final String KEY = "heartforge_core";

    static final int MAX = 300;            // resource max (regen +1/s in the power JSON -> 5 min to fill)
    static final int DRAIN_PER_5T = 4;     // -16/s while open (net -15/s with the regen) -> ~20 s from full
    static final int MIN_OPEN = 30;        // 10%
    static final int RECOVER = 60;         // overload ends at 20% (~1 min)

    static final double BOOST = 0.40;              // cancels the -30% and adds +10%
    static final double OVERLOAD = -0.15;          // -45% total
    static final double OVERLOAD_SPRINT = -0.28;   // sprinting does not help while overloaded

    private static final boolean ORIGINS = ModList.get().isLoaded("neoorigins");

    // ---------------- ability (run by the NeoOrigins active ability) ----------------
    public static void registerCommand(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("heartforge").then(Commands.literal("nucleo").executes(c -> {
            if (c.getSource().getEntity() instanceof ServerPlayer sp && ORIGINS && OriginsCompat.hasPower(sp, POWER)) toggle(sp);
            return 1;
        })));
    }

    private static void toggle(ServerPlayer sp) {
        CompoundTag tag = sp.getPersistentData().getCompound(KEY);
        int energy = OriginsCompat.resource(sp, ENERGY, MAX);
        ServerLevel level = sp.serverLevel();
        if (tag.getBoolean("o")) {
            say(sp, "comamigos_balance.automaton.recovering", "O núcleo ainda está se recuperando da sobrecarga.", ChatFormatting.RED);
        } else if (tag.getBoolean("a")) {
            tag.putBoolean("a", false);
            level.playSound(null, sp.blockPosition(), SoundEvents.PISTON_CONTRACT, SoundSource.PLAYERS, 0.6f, 0.8f);
            say(sp, "comamigos_balance.automaton.close", "Paredes internas fechadas. O núcleo volta a acumular energia.", ChatFormatting.GRAY);
        } else if (energy < MIN_OPEN) {
            level.playSound(null, sp.blockPosition(), SoundEvents.DISPENSER_FAIL, SoundSource.PLAYERS, 0.6f, 0.8f);
            say(sp, "comamigos_balance.automaton.low", "Energia insuficiente no núcleo.", ChatFormatting.GOLD);
        } else {
            tag.putBoolean("a", true);
            level.playSound(null, sp.blockPosition(), SoundEvents.PISTON_EXTEND, SoundSource.PLAYERS, 0.6f, 0.7f);
            level.playSound(null, sp.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.3f, 1.6f);
            level.sendParticles(ParticleTypes.CLOUD, sp.getX(), sp.getY() + 0.9, sp.getZ(), 6, 0.25, 0.3, 0.25, 0.01);
            say(sp, "comamigos_balance.automaton.open", "Paredes internas abertas: a energia do núcleo flui para as pernas.", ChatFormatting.AQUA);
        }
        sp.getPersistentData().put(KEY, tag);
    }

    private static void say(ServerPlayer sp, String key, String fallback, ChatFormatting color) {
        sp.displayClientMessage(Component.translatableWithFallback(key, fallback).withStyle(color), true);
    }

    // ---------------- logic ----------------
    public static void register(IEventBus bus) {
        if (!ORIGINS) return;
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && sp.tickCount % 5 == 0) tick(sp);
        });
        bus.addListener(PlayerEvent.Clone.class, e -> {   // walls close on death; the overload state is kept
            CompoundTag old = e.getOriginal().getPersistentData().getCompound(KEY);
            if (!old.isEmpty()) {
                CompoundTag copy = old.copy();
                copy.putBoolean("a", false);
                e.getEntity().getPersistentData().put(KEY, copy);
            }
        });
    }

    /** Core capacity: 150 at Tier I, growing with each tier heart to the full 300 at Tier VIII. */
    static int capacity(ServerPlayer sp) {
        int tier = TierData.get(sp.server).tier();
        return 150 + Math.round((tier - 1) * 150f / (TierData.MAX - 1));
    }

    private static void tick(ServerPlayer sp) {
        AttributeInstance speed = sp.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) return;
        if (!OriginsCompat.hasPower(sp, POWER)) {
            if (speed.getModifier(MOD_ID) != null) speed.removeModifier(MOD_ID);
            sp.removeEffect(ModItems.CORE_OPEN);
            sp.removeEffect(ModItems.CORE_OVERLOAD);
            return;
        }
        CompoundTag tag = sp.getPersistentData().getCompound(KEY);
        boolean active = tag.getBoolean("a");
        boolean overloaded = tag.getBoolean("o");
        int energy = OriginsCompat.resource(sp, ENERGY, MAX);
        int cap = capacity(sp);
        if (energy > cap) {                       // the core grows with the group: 150 at Tier I up to 300 at Tier VIII
            OriginsCompat.changeResource(sp, ENERGY, cap - energy);
            energy = cap;
        }
        ServerLevel level = sp.serverLevel();

        // Biofuel: the core only recharges while the fuel tank (hunger bar) is full, and recharging burns some of it
        // (0.11 exhaustion per point: a full 300 core costs ~8 food points = 4 drumsticks, taken from saturation first).
        if (!active && energy < cap && sp.tickCount % 20 == 0 && sp.getFoodData().getFoodLevel() >= 20) {
            OriginsCompat.changeResource(sp, ENERGY, 1);
            sp.causeFoodExhaustion(0.11f);
            energy++;
        }

        if (active) {
            OriginsCompat.changeResource(sp, ENERGY, -DRAIN_PER_5T);
            energy = Math.max(0, energy - DRAIN_PER_5T);
            if (sp.getDeltaMovement().horizontalDistanceSqr() > 1.0E-4) {
                level.sendParticles(ParticleTypes.ELECTRIC_SPARK, sp.getX(), sp.getY() + 0.35, sp.getZ(), 2, 0.2, 0.15, 0.2, 0.02);
            }
            if (energy <= 0) {
                active = false;
                overloaded = true;
                level.playSound(null, sp.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.9f, 0.5f);
                level.sendParticles(ParticleTypes.LARGE_SMOKE, sp.getX(), sp.getY() + 1.2, sp.getZ(), 14, 0.3, 0.3, 0.3, 0.02);
                Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.automaton.overload",
                        "Núcleo sobrecarregado! A energia acabou e os sistemas desaceleram até o núcleo se recuperar.")
                        .withStyle(ChatFormatting.RED));
            }
        } else if (overloaded) {
            if (sp.tickCount % 15 == 0) {
                level.sendParticles(ParticleTypes.SMOKE, sp.getX(), sp.getY() + 1.3, sp.getZ(), 3, 0.2, 0.2, 0.2, 0.01);
            }
            if (energy >= RECOVER) {
                overloaded = false;
                level.playSound(null, sp.blockPosition(), SoundEvents.IRON_GOLEM_REPAIR, SoundSource.PLAYERS, 0.6f, 1.3f);
                say(sp, "comamigos_balance.automaton.restored", "Sistemas restabelecidos.", ChatFormatting.GREEN);
            }
        }
        tag.putBoolean("a", active);
        tag.putBoolean("o", overloaded);
        sp.getPersistentData().put(KEY, tag);

        // indicator effects with the time left (open: until empty; overload: until recovered)
        if (active) {
            int secs = Math.max(1, energy / 15);
            sp.addEffect(new MobEffectInstance(ModItems.CORE_OPEN, secs * 20 + 10, 0, true, false, true));
        } else {
            sp.removeEffect(ModItems.CORE_OPEN);
        }
        if (overloaded) {
            int secs = Math.max(1, RECOVER - energy);
            sp.addEffect(new MobEffectInstance(ModItems.CORE_OVERLOAD, secs * 20 + 10, 0, true, false, true));
        } else {
            sp.removeEffect(ModItems.CORE_OVERLOAD);
        }

        double want = active ? BOOST : overloaded ? (sp.isSprinting() ? OVERLOAD_SPRINT : OVERLOAD) : 0;
        AttributeModifier cur = speed.getModifier(MOD_ID);
        if (want == 0) {
            if (cur != null) speed.removeModifier(MOD_ID);
        } else if (cur == null || cur.amount() != want) {
            if (cur != null) speed.removeModifier(MOD_ID);
            speed.addTransientModifier(new AttributeModifier(MOD_ID, want, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }
}
