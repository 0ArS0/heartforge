package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.CandleBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.items.ItemHandlerHelper;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * Dracônico: "Sopro do Dragão", modelled on how a fire-breathing animal would work:
 *  1. Produção   - glands slowly synthesise fuel ("Glândulas" bar), paid in hunger; nothing is made while starving.
 *  2. Preparação - holding the key opens the muscular valves and the dragon breathes in (needs air: not underwater).
 *  3. Mistura    - fuel flows from the glands into the combustion chamber in the throat ("Fogo Interior" bar).
 *                  The mixture cools down when unused (faster while sprinting) and water kills it.
 *  4. Ignição    - tapping the key fires a spark in the chamber.
 *  5. Expulsão   - the muscles squeeze the system and a cone of flame leaves the mouth: burns creatures, sets the
 *                  ground on fire, lights campfires/candles, melts snow and ice.
 *                  The dragon is nearly rooted (Slowness IV) while expelling.
 *  5b. Fogo em si  - Alt with the key held turns the same fire on the dragon himself for as long as there is mixture: what he holds is
 *                  cooked or tempered (LairPiece), and everything around him catches fire, wherever he looks.
 * The client only reports key down/up (Hold and Warmth payloads).
 */
public final class DragonBreath {
    private DragonBreath() {}

    static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "draconic_fire_breath");
    static final ResourceLocation MIX_BAR = ResourceLocation.fromNamespaceAndPath("neoorigins", "draconic_stamina");
    static final ResourceLocation FUEL_BAR = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "draconic_glands");
    static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE,
            ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "dragon_breath"));

    // 1. production
    static final int FUEL_EVERY = 10;                  // +2 fuel per second (empty -> full in 50 s; saturation drains as fast)
    static final float GLAND_MAX = 50f;                // glands hold 50 fuel (halved)
    static final float SAT_PER_FUEL = 0.6f;           // each fuel costs saturation (a full tank = 25 saturation)...
    static final float HUNGER_PER_FUEL = 0.5f;         // ...or hunger once saturation is gone (a full tank = 20 hunger: a whole bar;
                                                       //    one full breath ~ 8 saturation or ~3 drumsticks)
    static final int COOK_PER_BREATH = 3;              // raw food items cooked per cooking pulse (every 0.5 s of breath: ~21 per full breath)
    static final int STARVING_FOOD = 6;                // no production at 3 drumsticks or less
    // 2. + 3. preparation and mixing
    static final int TAP_TICKS = 6;                    // a press shorter than this is a tap (= ignite)
    static final int PREP_TICKS = 14;                  // valves open + inhale before any fuel moves
    static final float MIX_PER_TICK = 0.8f;            // full chamber in 125 ticks (~6 s)
    static final float MIX_PER_FUEL = 3f;              // 1 fuel makes 3 mixture: a full chamber costs ~33 fuel (3 per full glands)
    static final float MIN_TO_BREATHE = 15f;
    static final int IDLE_BEFORE_DECAY = 100;
    static final float DECAY = 0.05f, DECAY_SPRINT = 0.05f;   // 1 per second after 5 s idle (100 -> 0 in ~100 s)
    // rain: the chamber fills at half speed (prepareAndMix), cools 2.5x faster with no grace time, and the jet is weaker
    static final float RAIN_DECAY = 2.5f, RAIN_DAMAGE = 0.6f;
    // 4. + 5. ignition and expulsion
    static final int IGNITION_TICKS = 6;
    static final int BREATH_TICKS_AT_FULL = 70;       // 5.5 s of fire with a full chamber
    static final int BREATH_TICKS_MIN = 20;            // even a small mixture burns for ~1.2 s
    static final int HIT_EVERY = 6;                    // creatures are hit every 0.3 s
    static final int COOLDOWN = 40;
    static final double ENGULF = 3.0;                  // how far the fire he turns on himself reaches
    static final double RANGE = 13.0, HALF_ANGLE_COS = Math.cos(Math.toRadians(25));

    public record Hold(boolean down) implements CustomPacketPayload {
        public static final Type<Hold> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "breath_hold"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Hold> CODEC = ByteBufCodecs.BOOL.map(Hold::new, Hold::down);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** The key that turns the fire on himself (Alt with the breath key) went down or up. */
    public record Warmth(boolean down) implements CustomPacketPayload {
        public static final Type<Warmth> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "exhale_hold"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Warmth> CODEC = ByteBufCodecs.BOOL.map(Warmth::new, Warmth::down);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    private static final class State {
        boolean holding, loaded, announcedFull, mixingAnnounced, emptyAnnounced, inhaling, engulfed;
        int heated, holdTicks, idle, ignition, breath, breathTotal, cooldown, lastMix = -1, lastFuel = -1;
        float mix, fuel = GLAND_MAX, hungerDebt, fuelClock;
    }

    private static final Map<UUID, State> STATES = new HashMap<>();

    /** Adds fuel to the glands (race+class affinity "Cavaleiro Dracônico"). No-op before the state is loaded. */
    public static void addFuel(ServerPlayer sp, float amount) {
        State s = STATES.get(sp.getUUID());
        if (s != null && s.loaded) s.fuel = Math.min(GLAND_MAX, s.fuel + amount);
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").playToServer(Hold.TYPE, Hold.CODEC,
                (p, ctx) -> ctx.enqueueWork(() -> {
                    if (ctx.player() instanceof ServerPlayer sp) {
                        if (has(sp)) onKey(sp, p.down());
                        else if (!InfernalIgnition.onKey(sp, p.down())) Signatures.onKey(sp, p.down());   // every other race's ability on the same key (Demônio agachado: Ignição Infernal)
                    }
                })).playToServer(Warmth.TYPE, Warmth.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                    if (ctx.player() instanceof ServerPlayer sp && has(sp)) engulf(sp, p.down());
                })));
    }

    public static void register(IEventBus bus) {
        bus.addListener(ServerTickEvent.Post.class, e -> {
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                tick(sp);
                if (sp.tickCount % 5 == 0 || sp.isEyeInFluid(net.minecraft.tags.FluidTags.WATER)) waterlogged(sp);
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> STATES.remove(e.getEntity().getUUID()));
        // while drawing the breath the dragon cannot strike nor draw a bow
        bus.addListener(net.neoforged.neoforge.event.entity.player.AttackEntityEvent.class, e -> {
            if (inhaling(e.getEntity())) e.setCanceled(true);
        });
        bus.addListener(net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent.Start.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && inhaling(sp)
                    && (e.getItem().getItem() instanceof net.minecraft.world.item.ProjectileWeaponItem || e.getItem().getItem() instanceof net.minecraft.world.item.TridentItem)) {
                e.setCanceled(true);
            }
        });
    }

    static final ResourceLocation WATERLOGGED = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "draconic_waterlogged");
    private static final java.util.Set<UUID> SUBMERGED = new java.util.HashSet<>();

    /** Water does not hurt a dragon: it soaks the scales (Slowness III), and with no air to dive a dragon drowns at once. */
    private static void waterlogged(ServerPlayer sp) {
        if (!sp.isAlive() || sp.isSpectator() || !ModList.get().isLoaded("neoorigins") || !OriginsCompat.hasPower(sp, WATERLOGGED)) {
            SUBMERGED.remove(sp.getUUID());
            return;
        }
        if (sp.isInWater()) {
            var cur = sp.getEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN);
            if (cur == null || cur.getAmplifier() < 2 || cur.getDuration() < 20) {
                sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 40, 2, true, false, true));
            }
        }
        boolean under = sp.isEyeInFluid(net.minecraft.tags.FluidTags.WATER) && !sp.getAbilities().invulnerable
                && !sp.hasEffect(net.minecraft.world.effect.MobEffects.WATER_BREATHING) && !sp.hasEffect(net.minecraft.world.effect.MobEffects.CONDUIT_POWER);
        if (under) {
            if (sp.getAirSupply() > 0) sp.setAirSupply(0);   // no breath held: drowning starts right away
            if (SUBMERGED.add(sp.getUUID())) {
                say(sp, "comamigos_balance.dragon.drowning", ChatFormatting.AQUA);
                play(sp, SoundEvents.PLAYER_HURT_DROWN, 0.8f, 0.6f);
            }
        } else {
            SUBMERGED.remove(sp.getUUID());
        }
    }

    private static final ResourceLocation INHALE_SLOW = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "dragon_inhale");

    /** Drawing the deep breath: the dragon cannot run (the sprint bonus is cancelled) nor attack (see register). */
    private static void inhaleLock(ServerPlayer sp, boolean on, boolean was) {
        var speed = sp.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);
        if (speed == null) return;
        // movement is decided by the client, so the sprint is cancelled through speed: sprinting (+30%) gains nothing
        boolean cancel = on && sp.isSprinting();
        if (cancel) sp.setSprinting(false);
        if (cancel && !speed.hasModifier(INHALE_SLOW)) {
            speed.addTransientModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(INHALE_SLOW,
                    1.0 / 1.3 - 1.0, net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        } else if (!on && speed.hasModifier(INHALE_SLOW)) {
            speed.removeModifier(INHALE_SLOW);
        }
    }

    static boolean inhaling(net.minecraft.world.entity.player.Player p) {
        State s = STATES.get(p.getUUID());
        return s != null && s.inhaling;
    }

    /** Gland fuel ("Brasa") as the breath itself counts it: the bar is only a mirror of this value. */
    static float fuel(ServerPlayer sp) {
        return state(sp).fuel;
    }

    /** Spends gland fuel for another power (Impulso Alar, Erupção Instintiva); false if there isn't enough. */
    static boolean spendFuel(ServerPlayer sp, float amount) {
        State s = state(sp);
        if (s.fuel < amount) return false;
        s.fuel -= amount;
        s.lastFuel = -1;               // push the new value to the bar on the next tick
        return true;
    }

    /** The ready mixture in the throat ("Fogo Interior", 0..100). */
    static float mix(ServerPlayer sp) {
        return state(sp).mix;
    }

    /** Spends the ready mixture in the throat ("Fogo Interior", 0..100); false if there isn't enough. */
    static boolean spendMix(ServerPlayer sp, float amount) {
        State s = state(sp);
        if (s.mix < amount) return false;
        s.mix -= amount;
        s.lastMix = -1;                // push the new value to the bar on the next tick
        return true;
    }

    /** Brasa level for the looks (client.DraconicClient): 0 Cinzas, 1 Brasa Fraca (1-29%), 2 Calor Estável (30-69%), 3 Fornalha Viva (70%+). */
    static int brasa(ServerPlayer sp) {
        float f = state(sp).fuel;
        float pct = f / GLAND_MAX;
        return f < 0.5f ? 0 : pct < 0.30f ? 1 : pct < 0.70f ? 2 : 3;
    }

    static void flush(ServerPlayer sp) {
        syncBars(sp,state(sp));
    }

    static boolean canExhale(ServerPlayer sp) {
        State s = state(sp);
        return !sp.isInWaterOrBubble() && !sp.isSleeping() && !s.holding && s.breath == 0
            && s.ignition == 0 && sp.getAirSupply() >= sp.getMaxAirSupply()/3;
    }

    /** Turns the ready mixture on himself, or lets it go: what is left of it stays in the throat. */
    static void engulf(ServerPlayer sp, boolean on) {
        State s = state(sp);
        if (!on || !sp.isAlive() || sp.isSpectator()) { s.engulfed = false; return; }
        if (s.engulfed || s.cooldown > 0) return;
        if (!canExhale(sp)) { sp.displayClientMessage(Component.translatable("comamigos_balance.dragon.air"), true); return; }
        if (s.mix < MIN_TO_BREATHE) { say(sp, "comamigos_balance.breath.weak", ChatFormatting.GOLD); return; }
        s.engulfed = true;
        s.announcedFull = false;
        FireBody.thaw(sp);
        play(sp, SoundEvents.FLINTANDSTEEL_USE, 1.0f, 0.6f);
        play(sp, SoundEvents.FIRECHARGE_USE, 0.9f, 0.6f);
        play(sp, SoundEvents.ENDER_DRAGON_GROWL, 0.3f, 1.4f);
    }

    /** One tick inside his own fire. It burns the mixture as fast as the breath does, and there is no aiming it away from the house. */
    private static void engulfed(ServerPlayer sp, State s, ServerLevel l) {
        s.idle = 0;
        s.mix = Math.max(0, s.mix - 100f / BREATH_TICKS_AT_FULL);
        var rnd = sp.getRandom();
        double h = sp.getBbHeight(), w = sp.getBbWidth();
        for (int i = 0; i < 6; i++) {                                             // tongues that climb around the body
            double a = sp.tickCount * 0.45 + i * Math.PI / 3, r = w * 0.7 + 0.35 + rnd.nextDouble() * 0.5;
            l.sendParticles(ParticleTypes.FLAME, sp.getX() + Math.cos(a) * r, sp.getY() + rnd.nextDouble() * h * 0.8, sp.getZ() + Math.sin(a) * r, 0, -Math.sin(a) * 0.5, 0.9, Math.cos(a) * 0.5, 0.09);
        }
        if (sp.tickCount % 3 == 0) l.sendParticles(ParticleTypes.LARGE_SMOKE, sp.getX(), sp.getY() + h, sp.getZ(), 1, w * 0.5, 0.1, w * 0.5, 0.02);
        if (sp.tickCount % 5 == 0) {
            l.sendParticles(ParticleTypes.LAVA, sp.getX(), sp.getY() + 0.3, sp.getZ(), 1, w, 0.1, w, 0);
            play(sp, SoundEvents.BLAZE_BURN, 0.8f, 0.6f + rnd.nextFloat() * 0.2f);
        }
        if (sp.tickCount % 10 == 0) play(sp, SoundEvents.FIRE_AMBIENT, 1.0f, 0.8f);
        if (sp.getTicksFrozen() > 0) sp.setTicksFrozen(0);
        sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 6, 3, false, false, false));
        if (++s.heated % 10 == 0 && !LairPiece.heat(sp)) cookHeldMeat(sp, l);         // counted across presses: letting go and pressing again gains nothing
        if (s.heated % 4 == 0) {
            Vec3 from = sp.position().add(0, h * 0.5, 0);
            for (int i = 0; i < 6; i++) {
                double a = rnd.nextDouble() * Math.PI * 2;
                lick(sp, l, from, from.add(new Vec3(Math.cos(a), -0.9 + rnd.nextDouble() * 1.5, Math.sin(a)).normalize().scale(ENGULF * (0.5 + rnd.nextDouble() * 0.5) + 1)));
            }
        }
        if (s.heated % HIT_EVERY == 0) {
            Vec3 c = sp.getBoundingBox().getCenter();
            for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(ENGULF), e -> burns(sp, e)))
                if (e.getBoundingBox().getCenter().distanceTo(c) <= ENGULF + 0.5
                        && l.clip(new ClipContext(c, e.getBoundingBox().getCenter(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, sp)).getType() == HitResult.Type.MISS) burn(sp, e);
        }
        if (s.mix > 0) return;
        s.engulfed = false;
        s.cooldown = COOLDOWN;
        play(sp, SoundEvents.FIRE_EXTINGUISH, 0.3f, 1.4f);
    }

    static boolean has(ServerPlayer sp) {
        return ModList.get().isLoaded("neoorigins") && OriginsCompat.hasPower(sp, POWER);
    }

    private static State state(ServerPlayer sp) {
        State s = STATES.computeIfAbsent(sp.getUUID(), u -> new State());
        if (!s.loaded) {               // the glands' fuel is kept by NeoOrigins (resource); the chamber starts empty
            s.loaded = true;
            s.fuel = Math.min(GLAND_MAX, OriginsCompat.resource(sp, FUEL_BAR, (int) GLAND_MAX));
            s.mix = 0;
            s.lastFuel = -1;
        }
        return s;
    }

    private static void say(ServerPlayer sp, String key, ChatFormatting color) {
        sp.displayClientMessage(Component.translatable(key).withStyle(color), true);
    }

    private static void onKey(ServerPlayer sp, boolean down) {
        if (!has(sp)) return;
        State s = state(sp);
        if (down) {
            s.holding = true;
            s.holdTicks = 0;
            s.mixingAnnounced = false;
            s.emptyAnnounced = false;
            return;
        }
        boolean tap = s.holding && s.holdTicks < TAP_TICKS;
        s.holding = false;
        if (!tap || s.breath > 0 || s.ignition > 0 || s.cooldown > 0) return;
        if (s.mix < MIN_TO_BREATHE) {
            say(sp, "comamigos_balance.breath.weak", ChatFormatting.GOLD);
            return;
        }
        // 4. ignition: a spark in the combustion chamber
        s.ignition = IGNITION_TICKS;
        say(sp, "comamigos_balance.breath.ignite", ChatFormatting.RED);
        play(sp, SoundEvents.FLINTANDSTEEL_USE, 1.0f, 0.6f);
        play(sp, SoundEvents.LIGHTNING_BOLT_IMPACT, 0.15f, 2.0f);
    }

    private static void tick(ServerPlayer sp) {
        if (!has(sp) || !sp.isAlive()) {
            State s = STATES.get(sp.getUUID());
            if (s != null && s.inhaling) {
                s.inhaling = false;
                inhaleLock(sp, false, true);
            }
            if (s != null) s.engulfed = false;
            if (s != null && (s.mix > 0 || s.breath > 0 || s.ignition > 0)) {
                s.mix = 0;
                s.breath = 0;
                s.ignition = 0;
                if (has(sp)) syncBars(sp, s);
            }
            return;
        }
        State s = state(sp);
        ServerLevel l = sp.serverLevel();
        if (s.cooldown > 0) s.cooldown--;
        produce(sp, s);
        boolean wasInhaling = s.inhaling;
        s.inhaling = s.holding && s.cooldown == 0 && s.breath == 0 && s.ignition == 0 && s.holdTicks + 1 >= TAP_TICKS;
        inhaleLock(sp, s.inhaling, wasInhaling);

        if (sp.isInWaterOrBubble() && (s.mix > 0 || s.breath > 0 || s.ignition > 0)) {   // water kills the mixture
            s.mix = 0;
            s.breath = 0;
            s.ignition = 0;
            s.engulfed = false;
            play(sp, SoundEvents.FIRE_EXTINGUISH, 0.8f, 0.9f);
            Vec3 m = mouth(sp);
            l.sendParticles(ParticleTypes.CLOUD, m.x, m.y, m.z, 12, 0.2, 0.2, 0.2, 0.02);
            say(sp, "comamigos_balance.breath.doused", ChatFormatting.AQUA);
        }

        if (s.ignition > 0) {
            Vec3 m = mouth(sp);
            l.sendParticles(ParticleTypes.ELECTRIC_SPARK, m.x, m.y, m.z, 4, 0.08, 0.06, 0.08, 0.05);
            l.sendParticles(ParticleTypes.SMALL_FLAME, m.x, m.y, m.z, 2, 0.05, 0.04, 0.05, 0.01);
            sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 4, 3, false, false, false));
            if (--s.ignition == 0) {                     // 5. expulsion starts
                s.breathTotal = Math.max(BREATH_TICKS_MIN, Math.round(BREATH_TICKS_AT_FULL * s.mix / 100f));
                s.breath = s.breathTotal;
                s.announcedFull = false;
                DragonTrials.exhaled(sp, s.breathTotal >= BREATH_TICKS_AT_FULL * 0.95f);
                FireBody.thaw(sp);
                play(sp, SoundEvents.ENDER_DRAGON_SHOOT, 1.0f, 1.1f);
                play(sp, SoundEvents.FIRECHARGE_USE, 0.9f, 0.7f);
                play(sp, SoundEvents.ENDER_DRAGON_GROWL, 0.35f, 1.6f);
            }
            s.idle = 0;
        } else if (s.breath > 0) {
            breathe(sp, s, l);
            s.mix = Math.max(0, s.mix - 100f / s.breathTotal);
            if (--s.breath == 0) {
                s.cooldown = COOLDOWN;
                s.mix = 0;
                Vec3 m = mouth(sp);
                l.sendParticles(ParticleTypes.LARGE_SMOKE, m.x, m.y, m.z, 6, 0.15, 0.1, 0.15, 0.02);
                play(sp, SoundEvents.FIRE_EXTINGUISH, 0.3f, 1.4f);
            }
            s.idle = 0;
        } else if (s.engulfed) {
            engulfed(sp, s, l);
        } else if (s.holding && s.cooldown == 0) {
            s.holdTicks++;
            if (s.holdTicks >= TAP_TICKS) prepareAndMix(sp, s, l);
        } else {
            s.idle++;
            boolean sprint = sp.isSprinting();
            boolean rain = rained(sp);
            if (s.mix > 0 && (rain || sp.getTicksFrozen() > 0 || s.idle > IDLE_BEFORE_DECAY)) {      // the mixture cools (running doesn't matter)
                float cool = DECAY * (sp.getTicksFrozen() > 0 ? 3f : 1f)   // the cold kills the fire
                        * (rain ? RAIN_DECAY : 1f);                                                   // and so does the rain
                s.mix = Math.max(0, s.mix - cool);
                if (s.idle % (sprint ? 8 : 20) == 0) {
                    Vec3 m = mouth(sp);
                    l.sendParticles(ParticleTypes.SMOKE, m.x, m.y, m.z, sprint ? 4 : 3, 0.08, 0.05, 0.08, 0.01);
                    if (s.idle % 60 == 0) play(sp, SoundEvents.FIRE_EXTINGUISH, 0.15f, 1.8f);
                }
                if (s.mix < 100) s.announcedFull = false;
            } else if (s.mix > 0 && s.idle % 30 == 0) {
                Vec3 m = mouth(sp);
                l.sendParticles(ParticleTypes.SMALL_FLAME, m.x, m.y, m.z, 2, 0.05, 0.03, 0.05, 0.005);
            }
        }
        syncBars(sp, s);
    }

    /** Rain weakens the fire, except in a lair of level IV or more. */
    private static boolean rained(ServerPlayer sp) { return sp.serverLevel().isRainingAt(sp.blockPosition().above()) && !Lair.sheltered(sp); }

    /** 1. The glands make fuel over time, paid with hunger. */
    private static void produce(ServerPlayer sp, State s) {
        if (s.fuel >= GLAND_MAX || (s.fuelClock += Lair.pace(sp)) < FUEL_EVERY) return;
        s.fuelClock -= FUEL_EVERY;
        if (sp.getTicksFrozen() > 0) return;                       // freezing: the glands stop
        var food = sp.getFoodData();
        if (food.getSaturationLevel() >= SAT_PER_FUEL) {
            food.setSaturation(food.getSaturationLevel() - SAT_PER_FUEL);   // paid with saturation first
        } else {
            if (food.getFoodLevel() <= STARVING_FOOD) return;          // never starve the dragon
            food.setSaturation(0f);
            s.hungerDebt += HUNGER_PER_FUEL;                           // then with hunger itself
            if (s.hungerDebt >= 1f) {
                s.hungerDebt -= 1f;
                food.setFoodLevel(food.getFoodLevel() - 1);
            }
        }
        s.fuel = Math.min(GLAND_MAX, s.fuel + 1f);
    }

    /** 2. valves open and the dragon breathes in; 3. fuel flows into the combustion chamber. */
    private static void prepareAndMix(ServerPlayer sp, State s, ServerLevel l) {
        s.idle = 0;
        Vec3 m = mouth(sp);
        int t = s.holdTicks - TAP_TICKS;
        if (sp.isUnderWater() || sp.getAirSupply() < sp.getMaxAirSupply() / 3) {
            if (t == 0) say(sp, "comamigos_balance.breath.noair", ChatFormatting.AQUA);
            return;
        }
        if (t == 0) {                                     // preparation: the valves open, a deep breath
            say(sp, "comamigos_balance.breath.prepare", ChatFormatting.GOLD);
            play(sp, SoundEvents.BREEZE_INHALE, 0.9f, 0.5f);      // a long, deep intake of air
            play(sp, SoundEvents.HORSE_BREATHE, 0.5f, 0.4f);
        }
        if (t == 7) play(sp, SoundEvents.SNIFFER_SNIFFING, 0.5f, 0.55f);   // the chest keeps filling
        if (t < PREP_TICKS) {
            if (t % 4 == 0) l.sendParticles(ParticleTypes.POOF, m.x, m.y, m.z, 1, 0.05, 0.03, 0.05, 0.005);
            return;
        }
        if (s.mix >= 100f) {
            if (sp.tickCount % 10 == 0) l.sendParticles(ParticleTypes.LAVA, m.x, m.y, m.z, 1, 0.05, 0.02, 0.05, 0);
            return;
        }
        if (s.fuel <= 0f) {
            if (!s.emptyAnnounced) {
                s.emptyAnnounced = true;
                say(sp, "comamigos_balance.breath.empty", ChatFormatting.RED);
                play(sp, SoundEvents.FIRE_EXTINGUISH, 0.3f, 0.6f);
            }
            return;
        }
        if (!s.mixingAnnounced) {
            s.mixingAnnounced = true;
            say(sp, "comamigos_balance.breath.mixing", ChatFormatting.GOLD);
        }
        float rate = MIX_PER_TICK * (rained(sp) ? 0.5f : 1f);
        float moved = Math.min(rate, Math.min(s.fuel * MIX_PER_FUEL, 100f - s.mix));
        s.fuel = Math.max(0f, s.fuel - Lair.cost(sp, moved / MIX_PER_FUEL));
        s.mix += moved;
        l.sendParticles(ParticleTypes.SMOKE, m.x, m.y, m.z, 1, 0.05, 0.03, 0.05, 0.01);
        if (sp.tickCount % 4 == 0) l.sendParticles(ParticleTypes.SMALL_FLAME, m.x, m.y, m.z, 1, 0.06, 0.03, 0.06, 0.004);
        if (sp.tickCount % 10 == 0) play(sp, SoundEvents.BLAZE_BURN, 0.45f, 0.5f + s.mix / 100f * 0.7f);
        if (sp.tickCount % 16 == 0) play(sp, SoundEvents.LAVA_POP, 0.35f, 0.6f + s.mix / 100f * 0.5f);
        if (s.mix >= 100f && !s.announcedFull) {
            s.announcedFull = true;
            play(sp, SoundEvents.ENDER_DRAGON_GROWL, 0.45f, 1.45f);
            play(sp, SoundEvents.BLAZE_SHOOT, 0.4f, 0.6f);
            say(sp, "comamigos_balance.breath.ready", ChatFormatting.GOLD);
        }
    }

    /** 5. Expulsion. */
    private static void breathe(ServerPlayer sp, State s, ServerLevel l) {
        Vec3 look = sp.getLookAngle();
        Vec3 m = mouth(sp);
        var rnd = sp.getRandom();
        for (int i = 0; i < 9; i++) {
            Vec3 dir = look.add((rnd.nextDouble() - 0.5) * 0.35, (rnd.nextDouble() - 0.5) * 0.3, (rnd.nextDouble() - 0.5) * 0.35).normalize();
            l.sendParticles(ParticleTypes.FLAME, m.x, m.y, m.z, 0, dir.x, dir.y, dir.z, 0.96 + rnd.nextDouble() * 0.75);   // reaches ~RANGE
        }
        if (sp.tickCount % 2 == 0) {
            Vec3 dir = look.add((rnd.nextDouble() - 0.5) * 0.2, 0.05, (rnd.nextDouble() - 0.5) * 0.2).normalize();
            l.sendParticles(ParticleTypes.LARGE_SMOKE, m.x, m.y, m.z, 0, dir.x, dir.y, dir.z, 0.35);
        }
        if (sp.tickCount % 4 == 0) {
            Vec3 tip = m.add(look.scale(4 + rnd.nextDouble() * 4));
            l.sendParticles(ParticleTypes.LAVA, tip.x, tip.y, tip.z, 1, 0.3, 0.2, 0.3, 0);
        }
        if (sp.tickCount % 5 == 0) play(sp, SoundEvents.BLAZE_SHOOT, 0.55f, 0.6f + rnd.nextFloat() * 0.2f);
        if (sp.tickCount % 10 == 0) play(sp, SoundEvents.FIRE_AMBIENT, 1.0f, 0.8f);
        // focused on expelling the fire: nearly rooted; the heat keeps the cold away
        if (sp.getTicksFrozen() > 0) sp.setTicksFrozen(0);
        sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 6, 3, false, false, false));

        int step = s.breathTotal - s.breath;
        if (step % 4 == 0) igniteBlocks(sp, l, m, look);
        if (step % HIT_EVERY != 0) return;
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(RANGE), e -> burns(sp, e))) {
            Vec3 c = e.getBoundingBox().getCenter();
            Vec3 to = c.subtract(m);
            double d = to.length();
            if (d > RANGE || d < 0.01) continue;
            if (to.normalize().dot(look) < HALF_ANGLE_COS && d > 1.5) continue;
            if (l.clip(new ClipContext(m, c, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, sp)).getType() != HitResult.Type.MISS) continue;
            burn(sp, e);
        }
    }

    /** Can his fire hurt this one? Not allies, nor his own creatures, nor people where they don't fight each other. */
    private static boolean burns(ServerPlayer sp, LivingEntity e) {
        return e != sp && e.isAlive() && !sp.isAlliedTo(e) && !(e instanceof Player && !sp.server.isPvpAllowed())
                && !(e instanceof OwnableEntity own && sp.getUUID().equals(own.getOwnerUUID()));
    }

    /** One touch of dragon fire. */
    private static void burn(ServerPlayer sp, LivingEntity e) {
        boolean rain = rained(sp);
        float dmg = (0.8f + 0.35f * (TierData.get(sp.server).tier() - 1)) * (rain ? RAIN_DAMAGE : 1f);   // the burning and the scorching air add the rest
        boolean hit = e.hurt(new DamageSource(sp.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DAMAGE), sp), dmg);
        if (hit) LineageTrials.breathed(sp, e);
        if (!e.fireImmune()) {
            e.igniteForSeconds(rain ? 3 : 6);                               // keeps burning afterwards, like Fire Aspect
            // inside the jet the air itself scorches: Ar Escaldante III (II in the rain), lingering 2 s after leaving the flames
            e.addEffect(new MobEffectInstance(ModItems.NETHER_HEAT, 40, rain ? 1 : 2, false, true, true), sp);
        } else if (hit) {
            e.igniteForSeconds(6);
        }
    }

    /** The flames reach the ground: fire on what they hit, campfires and candles lit, snow and ice melted. */
    private static void igniteBlocks(ServerPlayer sp, ServerLevel l, Vec3 m, Vec3 look) {
        var rnd = sp.getRandom();
        for (int i = 0; i < 4; i++) {
            Vec3 dir = look.add((rnd.nextDouble() - 0.5) * 0.7, (rnd.nextDouble() - 0.5) * 0.6, (rnd.nextDouble() - 0.5) * 0.7).normalize();
            lick(sp, l, m, m.add(dir.scale(RANGE * (0.6 + rnd.nextDouble() * 0.4))));
        }
    }

    /** One tongue of flame from here to there, and what it does to the first block it touches. */
    private static void lick(ServerPlayer sp, ServerLevel l, Vec3 m, Vec3 end) {
        var rnd = sp.getRandom();
        BlockHitResult hit = l.clip(new ClipContext(m, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, sp));
        if (hit.getType() != HitResult.Type.BLOCK) return;
        BlockPos pos = hit.getBlockPos();
        if (!l.mayInteract(sp, pos) || !sp.mayUseItemAt(pos, hit.getDirection(), ItemStack.EMPTY)) return;
        BlockState st = l.getBlockState(pos);
        if (st.is(Blocks.SNOW) || st.is(Blocks.POWDER_SNOW)) {
            l.removeBlock(pos, false);
            l.sendParticles(ParticleTypes.CLOUD, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 3, 0.3, 0.2, 0.3, 0.01);
            return;
        }
        if (st.is(Blocks.ICE) || st.is(Blocks.FROSTED_ICE)) {
            l.setBlockAndUpdate(pos, l.dimensionType().ultraWarm() ? Blocks.AIR.defaultBlockState() : Blocks.WATER.defaultBlockState());
            return;
        }
        if ((CampfireBlock.canLight(st) || CandleBlock.canLight(st)) && st.hasProperty(BlockStateProperties.LIT)) {
            l.setBlockAndUpdate(pos, st.setValue(BlockStateProperties.LIT, true));
            return;
        }
        if (rnd.nextFloat() > 0.45f) return;          // not every lick of flame catches
        Direction face = hit.getDirection();
        BlockPos firePos = pos.relative(face);
        if (BaseFireBlock.canBePlacedAt(l, firePos, face)) l.setBlockAndUpdate(firePos, BaseFireBlock.getState(l, firePos));
    }

    /** Raw meat (anything a smoker cooks) held in the main hand gets cooked, up to COOK_PER_BREATH pieces at a time. */
    private static void cookHeldMeat(ServerPlayer sp, ServerLevel l) {
        ItemStack held = sp.getItemInHand(InteractionHand.MAIN_HAND);
        if (held.isEmpty()) return;
        var recipe = l.getRecipeManager().getRecipeFor(RecipeType.SMOKING, new SingleRecipeInput(held), l);
        if (recipe.isEmpty()) return;
        ItemStack cooked = recipe.get().value().getResultItem(l.registryAccess()).copy();
        if (cooked.isEmpty()) return;
        int n = Math.min(COOK_PER_BREATH, held.getCount());
        cooked.setCount(cooked.getCount() * n);
        held.shrink(n);
        if (held.isEmpty()) sp.setItemInHand(InteractionHand.MAIN_HAND, cooked);
        else ItemHandlerHelper.giveItemToPlayer(sp, cooked);
        Vec3 hand = sp.getEyePosition().add(sp.getLookAngle().scale(0.5)).add(0, -0.45, 0);
        l.sendParticles(ParticleTypes.SMOKE, hand.x, hand.y, hand.z, 5, 0.1, 0.05, 0.1, 0.02);
        play(sp, SoundEvents.CAMPFIRE_CRACKLE, 0.8f, 1.2f);
        play(sp, SoundEvents.GENERIC_EXTINGUISH_FIRE, 0.25f, 1.6f);
        say(sp, "comamigos_balance.breath.cooked", ChatFormatting.GOLD);
        LineageTrials.cooked(sp, n);
    }

    private static Vec3 mouth(ServerPlayer sp) {
        return sp.getEyePosition().add(sp.getLookAngle().scale(0.6)).add(0, -0.15, 0);
    }

    private static void play(ServerPlayer sp, SoundEvent ev, float vol, float pitch) {
        sp.level().playSound(null, sp.getX(), sp.getEyeY(), sp.getZ(), ev, SoundSource.PLAYERS, vol, pitch);
    }

    /** Mirror chamber and glands on the NeoOrigins resource bars ("Fogo Interior", "Glândulas"). */
    private static void syncBars(ServerPlayer sp, State s) {
        int mix = Mth.clamp(Math.round(s.mix), 0, 100);
        if (mix != s.lastMix) {
            int cur = OriginsCompat.resource(sp, MIX_BAR, mix);
            if (cur != mix) OriginsCompat.changeResource(sp, MIX_BAR, mix - cur);
            s.lastMix = mix;
        }
        int fuel = Mth.clamp(Math.round(s.fuel), 0, (int) GLAND_MAX);
        if (fuel != s.lastFuel) {
            int cur = OriginsCompat.resource(sp, FUEL_BAR, fuel);
            if (cur != fuel) OriginsCompat.changeResource(sp, FUEL_BAR, fuel - cur);
            s.lastFuel = fuel;
        }
    }
}
