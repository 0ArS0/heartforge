package dev.porting.balance.tier;

import dev.porting.balance.mixin.MobTargetSelectorAccessor;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.boss.enderdragon.EndCrystal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.entity.projectile.SpectralArrow;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.inventory.MerchantMenu;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForgeMod;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.EntityTeleportEvent;
import net.neoforged.neoforge.event.entity.living.ArmorHurtEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingEquipmentChangeEvent;
import net.neoforged.neoforge.event.entity.living.LivingEvent;
import net.neoforged.neoforge.event.entity.living.LivingExperienceDropEvent;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingShieldBlockEvent;
import net.neoforged.neoforge.event.entity.player.ArrowLooseEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.entity.player.PlayerWakeUpEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * The gift and the curse of each taken heart (texts, with the same numbers, in gen_taken.py). Limits of the whole: what he deals grows
 * at most 20% (25% with three hearts or more), what he takes shrinks at most 20%, curses always count whole, and none of them kills:
 * they stop at a floor of life (wound). Nothing here takes an item away from him.
 */
public final class TakenGifts {
    private TakenGifts() {}

    static final String COUNTS = "taken";                      // counters that outlive a relog, inside FallenHeart.data
    private static final int DAY = 24000;
    private static final ResourceLocation ID = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "taken_heart");
    private static final TagKey<Item> RAW_MEAT = food("raw_meat"), RAW_FISH = food("raw_fish"), COOKED_MEAT = food("cooked_meat"), COOKED_FISH = food("cooked_fish");
    private static final Map<UUID, St> STATES = new HashMap<>();
    private static final Map<UUID, Shade> SHADES = new HashMap<>();
    private static final String SHADE = "hf_shade";
    private static boolean busy;                               // server thread: our own damage, that wakes no other gift

    private static final class St {
        final Map<String, Long> until = new HashMap<>();
        final Set<UUID> struck = new HashSet<>();
        Vec3 last = Vec3.ZERO;
        float strength = 1;
        long struckAt, undeadUntil, fever, steam, tolled, beatAt, cold;
        final Set<UUID> blind = new HashSet<>();
        boolean wet;
        int target = -1, still, run, chased, blows, mirror, boat, sun, beat;
    }

    private record Shade(Mob body, UUID owner, long until, boolean foe) {}

    private static TagKey<Item> food(String path) {
        return TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("c", "foods/" + path));
    }

    private static St st(ServerPlayer p) {
        return STATES.computeIfAbsent(p.getUUID(), k -> new St());
    }

    /** True when it had rested, and then it rests again from now. */
    private static boolean ready(ServerPlayer p, String what, int ticks) {
        long t = p.serverLevel().getGameTime();
        if (t < st(p).until.getOrDefault(what, 0L)) return false;
        st(p).until.put(what, t + ticks);
        return true;
    }

    private static boolean has(Player p, String heart) {
        return TakenHearts.has(p, heart);
    }

    /** The bearer, if this entity is one that carries something; null for everyone else, at the cost of one look. */
    private static ServerPlayer bearer(Entity e) {
        return e instanceof ServerPlayer p && !TakenHearts.held(p).isEmpty() ? p : null;
    }

    /** The price of a curse: never below this much life. */
    private static void wound(ServerPlayer p, float amount, float floor) {
        float can = Math.min(amount, p.getHealth() - floor);
        if (can <= 0 || p.isCreative() || p.isSpectator()) return;
        int shield = p.invulnerableTime;
        boolean was = busy;
        busy = true;
        try {
            p.invulnerableTime = 0;
            p.hurt(p.damageSources().magic(), can);
            if (p.isAlive() && p.getHealth() < floor) p.setHealth(floor);      // a craft or a potion may have made it heavier
        } finally {
            busy = was;
            p.invulnerableTime = shield;                       // it neither hides behind another blow nor hides the next one
        }
    }

    private static void strike(LivingEntity e, DamageSource by, float amount) {
        int shield = e.invulnerableTime;
        boolean was = busy;
        busy = true;
        try {
            e.invulnerableTime = 0;
            e.hurt(by, amount);
        } finally {
            busy = was;
            e.invulnerableTime = shield;
        }
    }

    private static void effect(LivingEntity e, Holder<MobEffect> what, int ticks, int amplifier) {
        e.addEffect(new MobEffectInstance(what, ticks, amplifier, true, false, true));
    }

    private static void sound(ServerPlayer p, SoundEvent s, float volume, float pitch) {
        p.serverLevel().playSound(null, p.blockPosition(), s, SoundSource.PLAYERS, volume, pitch);
    }

    private static boolean enemy(ServerPlayer p, LivingEntity e) {
        return e instanceof Enemy && e.isAlive() && !(e instanceof OwnableEntity) && !p.isAlliedTo(e) && !SHADES.containsKey(e.getUUID());
    }

    /** Who fights by his side: other people alive within 12 blocks. */
    private static List<ServerPlayer> company(ServerPlayer p) {
        return p.serverLevel().getPlayers(q -> q != p && q.isAlive() && !q.isSpectator() && q.distanceToSqr(p) < 144);
    }

    private static List<LivingEntity> enemies(ServerPlayer p, AABB box) {
        return p.serverLevel().getEntitiesOfClass(LivingEntity.class, box, e -> enemy(p, e));
    }

    // ---------------------------------------------------------------- the world around him
    private static boolean sky(ServerPlayer p) {
        return p.level().canSeeSky(BlockPos.containing(p.getX(), p.getEyeY(), p.getZ()));
    }

    private static boolean sun(ServerPlayer p) {
        return p.level().isDay() && p.level().dimensionType().hasSkyLight() && !p.level().isRaining() && sky(p);
    }

    private static boolean night(Level l) {
        return l.dimensionType().hasSkyLight() && !l.dimensionType().hasFixedTime() && l.isNight();
    }

    private static boolean fullMoon(Player p) {
        return night(p.level()) && p.level().getMoonPhase() == 0;
    }

    private static boolean hot(Player p) {
        var b = p.level().getBiome(p.blockPosition());
        return b.is(Tags.Biomes.IS_NETHER) || b.is(Tags.Biomes.IS_DESERT) || b.is(Tags.Biomes.IS_BADLANDS);
    }

    private static boolean cold(Player p) {
        return p.level().getBiome(p.blockPosition()).value().coldEnoughToSnow(p.blockPosition());
    }

    private static boolean under(Player p) {
        return p.getY() < 50 && !p.level().canSeeSky(p.blockPosition());
    }

    private static boolean wet(Player p) {
        return p.isInWaterOrRain();
    }

    /** Walls near on two opposite sides, no sky: a corridor at most three blocks wide. */
    private static boolean corridor(ServerPlayer p) {
        if (sky(p)) return false;
        return gap(p, 1, 0) + gap(p, -1, 0) <= 2 || gap(p, 0, 1) + gap(p, 0, -1) <= 2;
    }

    private static int gap(ServerPlayer p, int x, int z) {
        BlockPos at = BlockPos.containing(p.getEyePosition());
        for (int i = 1; i <= 3; i++) {
            BlockPos q = at.offset(x * i, 0, z * i);
            if (p.level().getBlockState(q).isCollisionShapeFullBlock(p.level(), q)) return i - 1;
        }
        return 3;
    }

    // ---------------------------------------------------------------- body
    private static void attr(LivingEntity p, Holder<Attribute> a, double value, AttributeModifier.Operation op) {
        var inst = p.getAttribute(a);
        if (inst == null) return;
        var cur = inst.getModifier(ID);
        if (cur == null ? value == 0 : cur.amount() == value) return;
        inst.removeModifier(ID);
        if (value != 0) inst.addTransientModifier(new AttributeModifier(ID, value, op));
        if (a == Attributes.MAX_HEALTH && p.getHealth() > p.getMaxHealth()) p.setHealth(p.getMaxHealth());
    }

    /** Every number of the body, worked out again from the hearts he has now. */
    private static void body(ServerPlayer p, St s) {
        boolean still = s.still >= 20;
        double life = 0, speed = 0, armour = 0, hold = 0, jump = 0, sand = 0, swim = 0;
        for (String h : TakenHearts.held(p)) switch (h) {
            case "minotaur" -> speed -= corridor(p) ? 0.15 : 0;
            case "amarok" -> speed += night(p.level()) ? 0.2 : 0.1;
            case "alpha_werewolf" -> speed += !BloodBond.is(p, "werewolf") && night(p.level()) ? 0.05 : 0;
            case "cornelia" -> life -= 2 * Math.min(3, count(p, "dry") / DAY);
            case "sea_serpent" -> swim += 0.3;
            case "monstrosity" -> {
                hold = 1;
                speed -= wet(p) ? 0.2 : 0.1;
            }
            case "dread_queen" -> life -= hot(p) ? 4 : 0;
            case "ancient_remnant" -> {
                armour += 2;
                sand = p.getBlockStateOn().is(BlockTags.SAND) || p.getBlockStateOn().is(BlockTags.SOUL_SPEED_BLOCKS) ? 1 : 0;
            }
            case "cogwork" -> speed -= count(p, "cord") >= DAY ? 0.15 : 0;
            case "orchid_queen" -> jump += 0.08;
            case "ender_dragon" -> life += 4;
            case "atlante" -> jump -= 0.035;
            case "obsidilith" -> {
                if (still) hold = 1;
                if (still) armour += 4;
            }
            default -> { }
        }
        if (still && TakenHearts.chord(p, "anchor")) hold = 1;
        attr(p, Attributes.ATTACK_SPEED, p.level().getGameTime() < s.fever ? 0.08 : 0, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        var add = AttributeModifier.Operation.ADD_VALUE;
        attr(p, Attributes.MAX_HEALTH, Math.max(-6, life), add);
        attr(p, Attributes.MOVEMENT_SPEED, speed, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        attr(p, Attributes.ARMOR, armour, add);
        attr(p, Attributes.KNOCKBACK_RESISTANCE, hold, add);
        attr(p, Attributes.JUMP_STRENGTH, jump, add);
        attr(p, Attributes.MOVEMENT_EFFICIENCY, sand, add);
        attr(p, NeoForgeMod.SWIM_SPEED, swim, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
    }

    static void clear(ServerPlayer p) {
        for (Holder<Attribute> a : List.of(Attributes.MAX_HEALTH, Attributes.MOVEMENT_SPEED, Attributes.ARMOR, Attributes.KNOCKBACK_RESISTANCE,
                Attributes.JUMP_STRENGTH, Attributes.MOVEMENT_EFFICIENCY, Attributes.ATTACK_SPEED, NeoForgeMod.SWIM_SPEED)) attr(p, a, 0, AttributeModifier.Operation.ADD_VALUE);
        STATES.remove(p.getUUID());
    }

    private static CompoundTag counts(ServerPlayer p) {
        var d = FallenHeart.data(p);
        if (!d.contains(COUNTS)) d.put(COUNTS, new CompoundTag());
        return d.getCompound(COUNTS);
    }

    private static int count(ServerPlayer p, String what) {
        return FallenHeart.data(p).getCompound(COUNTS).getInt(what);
    }

    /** From FallenHeart.tick, only for this race, alive. */
    static void tick(ServerPlayer p) {
        if (TakenHearts.held(p).isEmpty()) {
            if (p.tickCount % 20 == 3) body(p, st(p));         // what the last heart left behind
            return;
        }
        St s = st(p);
        // what the game undoes every tick
        if (has(p, "yeti")) {
            if (p.getTicksFrozen() > 0) p.setTicksFrozen(0);
        } else if (has(p, "dread_lich") && !p.isInPowderSnow && cold(p)) p.setTicksFrozen(Math.min(Math.max(p.getTicksFrozen(), 135), p.getTicksFrozen() + 5));
        if (s.run >= 60) trample(p, s);
        if (p.tickCount % 10 != 3) return;
        long t = p.serverLevel().getGameTime();
        s.still = p.position().distanceToSqr(s.last) < 0.0025 ? s.still + 10 : 0;
        s.last = p.position();
        s.run = p.isSprinting() ? s.run + 10 : 0;
        body(p, s);
        for (String h : TakenHearts.held(p)) every(p, s, h, t, p.tickCount % 20 == 3);
        boolean in = p.isInWater();
        if (in && !s.wet && TakenHearts.chord(p, "steam") && ready(p, "steam", 600)) steam(p, s, t);
        s.wet = in;
    }

    /** Twice a second for each heart; second = once a second. */
    private static void every(ServerPlayer p, St s, String heart, long t, boolean second) {
        ServerLevel l = p.serverLevel();
        switch (heart) {
            case "vampire_baron" -> {
                boolean vampire = BloodBond.is(p, "vampire");
                if (sun(p) && ready(p, "sun", vampire ? 60 : 120)) {
                    wound(p, 1, 4);
                    l.sendParticles(ParticleTypes.SMOKE, p.getX(), p.getEyeY(), p.getZ(), 8, 0.25, 0.3, 0.25, 0.01);
                }
                if (second && !vampire && night(l)) effect(p, MobEffects.NIGHT_VISION, 260, 0);
            }
            case "umvuthi" -> {
                if (sun(p) && ready(p, "light", 120)) FallenHeart.mend(p, 1);
                if (second && l.getMaxLocalRawBrightness(p.blockPosition()) <= 1 && ready(p, "seen", 60)) call(p, 24, true);
            }
            case "krampus" -> {
                if (!second || !l.dimensionType().hasSkyLight()) return;
                long day = l.getDayTime() / DAY;
                var c = counts(p);
                if (c.contains("dawn") && c.getLong("dawn") < day) {
                    var food = p.getFoodData();
                    if (food.getFoodLevel() > 6) food.setFoodLevel(Math.max(6, food.getFoodLevel() - 3));
                }
                c.putLong("dawn", day);
            }
            case "cornelia" -> {
                if (p.isEyeInFluidType(NeoForgeMod.WATER_TYPE.value())) effect(p, MobEffects.WATER_BREATHING, 60, 0);
                if (second) counts(p).putInt("dry", wet(p) ? 0 : Math.min(3 * DAY, count(p, "dry") + 20));
            }
            case "maze_mother" -> {
                if (p.isEyeInFluidType(NeoForgeMod.WATER_TYPE.value())) effect(p, MobEffects.NIGHT_VISION, 260, 0);
            }
            case "scylla" -> {
                if (!second || !l.isThundering() || !sky(p) || l.random.nextInt(60) != 0) return;
                LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(l);
                if (bolt == null) return;
                bolt.moveTo(p.position());
                bolt.setVisualOnly(true);                      // only light and thunder: it never burns what is built around
                l.addFreshEntity(bolt);
                wound(p, 5, 4);
            }
            case "kraken" -> {
                s.boat = p.getVehicle() instanceof Boat ? s.boat + 10 : 0;
                if (s.boat < 100) return;
                s.boat = 0;
                p.stopRiding();
                sound(p, SoundEvents.GENERIC_SPLASH, 1, 0.7f);
                TakenHearts.say(p, TakenHearts.text("boat"));
            }
            case "ignis" -> {
                if (second && p.isUnderWater()) {
                    wound(p, 1, 4);
                    sound(p, SoundEvents.FIRE_EXTINGUISH, 0.4f, 1.4f);
                }
            }
            case "scorched_sentinel" -> {
                if (s.still == 0 && p.onGround()) l.sendParticles(ParticleTypes.WHITE_ASH, p.getX(), p.getY() + 0.1, p.getZ(), 6, 0.2, 0.05, 0.2, 0);
            }
            case "bonescaller" -> {
                if (second && ready(p, "scent", 60)) for (Wolf w : l.getEntitiesOfClass(Wolf.class, p.getBoundingBox().inflate(16), w -> !w.isTame() && w.getTarget() == null)) aim(w, p);
            }
            case "black_charro" -> {
                if (second && p.getVehicle() instanceof AbstractHorse horse && night(l)) effect(horse, MobEffects.MOVEMENT_SPEED, 40, 0);
            }
            case "night_lich" -> {
                if (!p.onGround() && p.isCrouching() && p.fallDistance > 1) effect(p, MobEffects.SLOW_FALLING, 12, 0);
                if (second && sun(p) && (s.sun += 20) >= 1200) {
                    s.sun = 0;
                    FallenHeart.addEssence(p, -1);
                }
            }
            case "helvar" -> {
                boolean chased = p.isSprinting() && !l.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(24), m -> m.getTarget() == p).isEmpty();
                s.chased = chased ? s.chased + 10 : 0;
                if (s.chased >= 100) effect(p, MobEffects.WEAKNESS, 60, 0);
            }
            case "wither" -> {
                if (s.still >= 600 && ready(p, "rot", 200)) wound(p, 1, 10);
            }
            case "cogwork" -> {
                if (second) counts(p).putInt("cord", p.getInventory().contains(new ItemStack(Items.REDSTONE)) ? 0 : Math.min(DAY, count(p, "cord") + 20));
            }
            case "lord_pumpkinhead" -> {
                if (night(l)) for (LivingEntity e : enemies(p, p.getBoundingBox().inflate(8)))
                    if (e instanceof PathfinderMob m && m.getMaxHealth() <= 20 && m.getLastHurtByMob() != p) flee(m, p);
            }
            case "gaia" -> {
                if (green(p.getBlockStateOn()) && FallenHeart.calm(p) && ready(p, "grass", 120)) FallenHeart.mend(p, 1);
            }
            case "warden" -> {
                if (!second) return;
                int light = l.getMaxLocalRawBrightness(BlockPos.containing(p.getEyePosition()));
                if (light <= 7) for (LivingEntity e : enemies(p, p.getBoundingBox().inflate(16)))
                    if (e.getX() != e.xo || e.getZ() != e.zo) e.addEffect(new MobEffectInstance(MobEffects.GLOWING, 30, 0, true, false, false));
                if (light >= 12) effect(p, MobEffects.DARKNESS, 60, 0);
            }
            case "doppelganger" -> {
                if (second && night(l)) shadow(p);
            }
            default -> { }
        }
    }

    /** Vapor: whoever is near loses him for a while. */
    private static void steam(ServerPlayer p, St s, long t) {
        p.serverLevel().sendParticles(ParticleTypes.CLOUD, p.getX(), p.getY() + 0.8, p.getZ(), 90, 2, 0.7, 2, 0.03);
        sound(p, SoundEvents.LAVA_EXTINGUISH, 0.8f, 0.8f);
        s.blind.clear();
        s.steam = t + 80;
        for (LivingEntity e : enemies(p, p.getBoundingBox().inflate(5))) if (e instanceof Mob m && !Signatures.isBoss(e)) {
            s.blind.add(e.getUUID());
            if (m.getTarget() == p) m.setTarget(null);
            m.getNavigation().stop();
        }
    }

    /** Adubo: only what was planted grows; the ground around is left as it is. */
    private static void mulch(ServerPlayer p, BlockPos at) {
        ServerLevel l = p.serverLevel();
        int fed = 0;
        for (BlockPos q : BlockPos.betweenClosed(at.offset(-3, -1, -3), at.offset(3, 1, 3))) {
            BlockState b = l.getBlockState(q);
            if (!b.is(BlockTags.CROPS) || !(b.getBlock() instanceof BonemealableBlock plant) || !plant.isValidBonemealTarget(l, q, b)) continue;
            plant.performBonemeal(l, l.random, q, b);
            l.sendParticles(ParticleTypes.HAPPY_VILLAGER, q.getX() + 0.5, q.getY() + 0.4, q.getZ() + 0.5, 6, 0.3, 0.2, 0.3, 0);
            if (++fed == 3) return;
        }
    }

    private static boolean green(BlockState b) {
        return b.is(Blocks.GRASS_BLOCK) || b.is(Blocks.MOSS_BLOCK) || b.is(BlockTags.LEAVES) || b.is(Blocks.PODZOL) || b.is(Blocks.MYCELIUM);
    }

    private static void aim(Mob m, ServerPlayer p) {
        if (m.canAttack(p) && !p.isCreative() && !p.isSpectator()) m.setTarget(p);
    }

    /** The idle enemies around come for him. */
    private static void call(ServerPlayer p, double far, boolean inSight) {
        for (LivingEntity e : enemies(p, p.getBoundingBox().inflate(far)))
            if (e instanceof Mob m && m.getTarget() == null && (!inSight || m.hasLineOfSight(p))) aim(m, p);
    }

    private static void flee(PathfinderMob m, ServerPlayer p) {
        m.setTarget(null);
        Vec3 to = DefaultRandomPos.getPosAway(m, 14, 6, p.position());
        if (to != null) m.getNavigation().moveTo(to.x, to.y, to.z, 1.25);
    }

    /** Minotauro: the run ends in the first enemy he meets. */
    private static void trample(ServerPlayer p, St s) {
        if (!has(p, "minotaur") || !p.isSprinting()) return;
        if (p.tickCount % 4 == 0) p.serverLevel().sendParticles(ParticleTypes.CLOUD, p.getX(), p.getY() + 0.1, p.getZ(), 2, 0.2, 0, 0.2, 0.01);
        List<LivingEntity> met = enemies(p, p.getBoundingBox().inflate(0.5, 0, 0.5));
        if (met.isEmpty()) return;
        s.run = 0;
        LivingEntity e = met.get(0);
        strike(e, p.damageSources().playerAttack(p), 4);
        shove(p, e, 1.6);
        sound(p, SoundEvents.RAVAGER_ATTACK, 1, 0.8f);
    }

    private static void shove(ServerPlayer p, LivingEntity e, double how) {
        e.knockback(how, p.getX() - e.getX(), p.getZ() - e.getZ());
        e.hurtMarked = true;
    }

    // ---------------------------------------------------------------- shapes that rise: loyal bones, his own shadow
    private static Mob rise(ServerPlayer p, EntityType<? extends Mob> type, Vec3 at, String name, boolean foe, int ticks) {
        ServerLevel l = p.serverLevel();
        Mob m = type.create(l);
        if (m == null) return null;
        m.moveTo(at.x, at.y, at.z, p.getYRot(), 0);
        if (!l.noCollision(m)) return null;
        ((MobTargetSelectorAccessor) m).comamigos$targetSelector().removeAllGoals(g -> true);
        m.setCustomName(TakenHearts.text(name));
        m.setItemSlot(EquipmentSlot.HEAD, new ItemStack(foe ? Items.NETHERITE_HELMET : Items.IRON_HELMET));      // the sun doesn't burn it
        m.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(foe ? Items.AIR : Items.IRON_SWORD));
        for (EquipmentSlot q : EquipmentSlot.values()) m.setDropChance(q, 0);
        m.setCanPickUpLoot(false);
        m.addTag(SHADE);
        SHADES.put(m.getUUID(), new Shade(m, p.getUUID(), l.getGameTime() + ticks, foe));
        l.addFreshEntity(m);
        l.sendParticles(foe ? ParticleTypes.LARGE_SMOKE : ParticleTypes.SOUL, at.x, at.y + 1, at.z, 25, 0.3, 0.6, 0.3, 0.02);
        return m;
    }

    /** Doppelganger: once in each night, somewhere behind him. */
    private static void shadow(ServerPlayer p) {
        long day = p.level().getDayTime() / DAY;
        var c = counts(p);
        if (c.contains("shadow") && c.getLong("shadow") == day || p.getRandom().nextInt(120) != 0 || p.isCreative() || p.isSleeping()) return;
        Vec3 back = p.position().subtract(Vec3.directionFromRotation(0, p.getYRot()).scale(4));
        Mob m = rise(p, EntityType.ZOMBIE, back, "shadow_name", true, 1200);
        if (m == null) return;
        c.putLong("shadow", day);
        m.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.NETHERITE_CHESTPLATE));
        m.setItemSlot(EquipmentSlot.LEGS, new ItemStack(Items.NETHERITE_LEGGINGS));
        m.setItemSlot(EquipmentSlot.FEET, new ItemStack(Items.NETHERITE_BOOTS));
        m.setTarget(p);
        sound(p, SoundEvents.WARDEN_NEARBY_CLOSER, 1, 1.3f);
        TakenHearts.say(p, TakenHearts.text("shadow"));
    }

    private static void shades(ServerTickEvent.Post e) {
        if (SHADES.isEmpty() || e.getServer().getTickCount() % 10 != 0) return;
        for (Shade s : new ArrayList<>(SHADES.values())) {
            ServerPlayer p = e.getServer().getPlayerList().getPlayer(s.owner);
            boolean gone = p == null || !p.isAlive() || p.level() != s.body.level() || p.distanceToSqr(s.body) > 48 * 48 || s.body.level().getGameTime() > s.until
                    || s.foe && s.body.level().isDay();
            if (gone || !s.body.isAlive()) {
                SHADES.remove(s.body.getUUID());
                if (s.body.isAlive() && s.body.level() instanceof ServerLevel l) l.sendParticles(ParticleTypes.SMOKE, s.body.getX(), s.body.getY() + 1, s.body.getZ(), 20, 0.3, 0.6, 0.3, 0.01);
                if (s.body.isAlive()) s.body.discard();
                continue;
            }
            if (s.foe) {
                aim(s.body, p);
                continue;
            }
            LivingEntity t = p.getLastHurtMob();
            if (t == null || !enemy(p, t) || t.distanceToSqr(p) > 24 * 24) {
                t = null;
                for (LivingEntity q : enemies(p, p.getBoundingBox().inflate(12))) if (t == null || q.distanceToSqr(s.body) < t.distanceToSqr(s.body)) t = q;
            }
            s.body.setTarget(t);
            if (t == null && s.body.distanceToSqr(p) > 25) s.body.getNavigation().moveTo(p, 1.2);
        }
    }

    // ---------------------------------------------------------------- the crouched key
    /** The heart that answers his call (oldest first). False when none has anything to do now. */
    static boolean power(ServerPlayer p) {
        long t = p.serverLevel().getGameTime(), wait = Long.MAX_VALUE;
        for (String h : TakenHearts.held(p)) {
            int far = switch (h) {
                case "kraken" -> 8;
                case "maledictus" -> 6;
                case "harbinger" -> 20;
                default -> 0;
            };
            LivingEntity e = far == 0 ? null : aimed(p, far);
            if (e == null) continue;
            long left = st(p).until.getOrDefault(h, 0L) - t;
            if (left > 0) {
                wait = Math.min(wait, left);
                continue;
            }
            if (use(p, h, e)) return true;
        }
        if (wait == Long.MAX_VALUE) return false;
        TakenHearts.say(p, TakenHearts.text("rest", (wait + 19) / 20));
        return true;
    }

    private static boolean use(ServerPlayer p, String heart, LivingEntity e) {
        ServerLevel l = p.serverLevel();
        Vec3 from = p.getEyePosition().subtract(0, 0.5, 0), to = e.position().add(0, e.getBbHeight() * 0.5, 0), way = to.subtract(from);
        switch (heart) {
            case "kraken" -> {
                if (Signatures.isBoss(e)) return false;        // a great boss doesn't budge
                ready(p, heart, 600);
                line(l, from, to, ParticleTypes.SQUID_INK, 0.35);
                Vec3 pull = p.position().subtract(e.position());
                e.setDeltaMovement(pull.normalize().scale(Math.max(0.2, (pull.length() - 1.5) / 4.6)).add(0, 0.25, 0));   // it lands in front of him
                e.hurtMarked = true;
                sound(p, SoundEvents.FISHING_BOBBER_RETRIEVE, 1, 0.5f);
            }
            case "maledictus" -> {
                Vec3 flat = new Vec3(way.x, 0, way.z).normalize(), past = e.position().add(flat.scale(e.getBbWidth() / 2 + 1.2));
                if (!l.noCollision(p, p.getDimensions(p.getPose()).makeBoundingBox(past)) || l.getBlockState(BlockPos.containing(past).below()).isAir()) return false;
                ready(p, heart, 400);
                line(l, from, to, ParticleTypes.SOUL_FIRE_FLAME, 0.4);
                p.teleportTo(past.x, past.y, past.z);
                p.resetFallDistance();
                sound(p, SoundEvents.PHANTOM_FLAP, 1, 0.6f);
            }
            case "harbinger" -> {
                ready(p, heart, 900);
                line(l, from, to, ParticleTypes.ELECTRIC_SPARK, 0.25);
                strike(e, p.damageSources().indirectMagic(p, p), 8);
                effect(p, MobEffects.MOVEMENT_SLOWDOWN, 100, 2);
                sound(p, SoundEvents.GUARDIAN_ATTACK, 1, 1.4f);
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    private static void line(ServerLevel l, Vec3 a, Vec3 b, net.minecraft.core.particles.ParticleOptions what, double step) {
        Vec3 d = b.subtract(a);
        int n = (int) Math.ceil(d.length() / step);
        for (int i = 1; i <= n; i++) {
            Vec3 q = a.add(d.scale((double) i / n));
            l.sendParticles(what, q.x, q.y, q.z, 1, 0.03, 0.03, 0.03, 0);
        }
    }

    private static LivingEntity aimed(ServerPlayer p, double far) {
        Vec3 a = p.getEyePosition(), look = p.getLookAngle();
        var wall = p.level().clip(new ClipContext(a, a.add(look.scale(far)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p));
        Vec3 b = wall.getLocation();
        var hit = ProjectileUtil.getEntityHitResult(p.level(), p, a, b, p.getBoundingBox().expandTowards(look.scale(far)).inflate(1), e -> e instanceof LivingEntity q && enemy(p, q), 0.4f);
        return hit != null && hit.getEntity() instanceof LivingEntity e ? e : null;
    }

    /** The time he keeps: every blow within three seconds of the last is heavier, and who loses it finds the iron cold. */
    private static float tempo(ServerPlayer p, St s) {
        long t = p.level().getGameTime();
        if (t != s.beatAt) {                                                     // a sweep that takes three is one blow
            if (t - s.beatAt > 60) {
                if (s.beat >= 3) s.cold = Math.min(t, s.beatAt + 60) + 120;
                s.beat = 0;
            } else if (t >= s.cold) s.beat++;
            s.beatAt = t;
        }
        return t < s.cold ? -0.15f : Math.min(0.18f, 0.03f * s.beat);
    }

    /** From high up, crouching: the star that fell. */
    private static void falls(LivingFallEvent e, ServerPlayer p) {
        if (!p.isShiftKeyDown() || p.isFallFlying()) {
            e.setDamageMultiplier(e.getDamageMultiplier() * 1.3f);
            return;
        }
        if (e.getDistance() < 4 || !ready(p, "star", 600)) return;
        e.setDamageMultiplier(0);
        ServerLevel l = p.serverLevel();
        l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, p.getBlockStateOn().isAir() ? Blocks.STONE.defaultBlockState() : p.getBlockStateOn()), p.getX(), p.getY() + 0.1, p.getZ(), 120, 1.8, 0.1, 1.8, 0.2);
        l.sendParticles(ParticleTypes.END_ROD, p.getX(), p.getY() + 0.3, p.getZ(), 26, 0.4, 0.2, 0.4, 0.22);
        sound(p, SoundEvents.MACE_SMASH_GROUND_HEAVY, 1.2f, 0.7f);
        for (LivingEntity q : enemies(p, p.getBoundingBox().inflate(4, 2, 4))) {
            strike(q, p.damageSources().playerAttack(p), 6);
            if (!Signatures.isBoss(q)) shove(p, q, 1.5);
        }
    }

    // ---------------------------------------------------------------- blows given and taken
    private static void incoming(LivingIncomingDamageEvent e) {
        if (busy || e.getAmount() <= 0) return;
        ServerPlayer by = bearer(e.getSource().getEntity());
        if (by != null && e.getEntity() != by && !FallenHeart.pulsing()) {
            St s = st(by);
            float more = 0;
            for (String h : TakenHearts.held(by)) more += switch (h) {
                case "cyclops" -> s.target == e.getEntity().getId() && by.level().getGameTime() - s.struckAt < 200 ? 0.15f : 0;
                case "tyros" -> by.getHealth() < by.getMaxHealth() / 2 ? 0.15f : 0;
                case "abaddon" -> 0.12f;
                case "sineiro" -> by.level().getGameTime() < s.tolled ? -0.2f : 0;
                case "forja" -> tempo(by, s);
                case "dead_king" -> s.struck.contains(e.getEntity().getUUID()) ? 0 : 0.2f;
                default -> 0;
            };
            more = Math.min(more, TakenHearts.held(by).size() > 2 ? 0.25f : 0.2f);
            if (has(by, "orchid_queen") && cold(by)) more = (1 + more) * 0.85f - 1;
            if (more != 0) e.setAmount(e.getAmount() * (1 + more));
        }
        if (e.getSource().getEntity() instanceof Mob m && SHADES.get(m.getUUID()) instanceof Shade shade) {
            if (!shade.foe && e.getEntity() instanceof Player || shade.foe && !e.getEntity().getUUID().equals(shade.owner)) {
                e.setCanceled(true);
                return;
            }
            if (shade.foe) e.setAmount(Math.min(e.getAmount(), Math.max(0, e.getEntity().getHealth() - 4)));      // it wounds, it never kills
            if (e.getAmount() <= 0) e.setCanceled(true);
        }
        ServerPlayer p = bearer(e.getEntity());
        if (p == null || e.isCanceled()) return;
        DamageSource src = e.getSource();
        Entity from = src.getEntity(), hand = src.getDirectEntity();
        boolean fire = src.is(DamageTypeTags.IS_FIRE), outside = from != null && from != p;
        double side = outside ? side(p, from) : 0;
        float less = 0, worse = 0;
        for (String h : TakenHearts.held(p)) switch (h) {
            case "cyclops" -> worse += outside && side < 0.5 ? 0.15f : 0;
            case "leviathan" -> less += p.isInWater() ? 0.15f : 0;
            case "sea_serpent" -> worse += fire ? 0.25f : 0;
            case "espantalho" -> worse += fire ? 0.3f : 0;
            case "cavaleiro" -> {
                if (company(p).isEmpty()) worse += 0.1f;
                else less += 0.12f;
            }
            case "scorched_sentinel" -> e.setAmount(e.getAmount() * (fire ? 0.5f : 1));
            case "ashlord" -> e.setAmount(e.getAmount() * (!fire ? 1 : src.is(net.minecraft.world.damagesource.DamageTypes.LAVA) ? 0.5f : 0));
            case "wroughtnaut" -> {
                less += outside && side > 0.5 ? 0.1f : 0;
                worse += outside && side < -0.5 ? 0.2f : 0;
            }
            case "lord_pumpkinhead" -> worse += from instanceof LivingEntity a && hand == a && a.getMainHandItem().getItem() instanceof AxeItem ? 0.3f : 0;
            case "ender_dragon" -> worse += hand instanceof EndCrystal || hand instanceof SpectralArrow ? 0.5f : 0;
            case "ender_guardian" -> less += src.is(DamageTypeTags.IS_PROJECTILE) ? 0.2f : 0;
            default -> { }
        }
        e.setAmount(e.getAmount() * (1 - Math.min(less, 0.2f)) * (1 + worse));
        if (e.getAmount() <= 0) {
            e.setCanceled(true);
            return;
        }
        if (outside && has(p, "doppelganger") && !src.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && ready(p, "miss", 1800)) {
            e.setCanceled(true);
            p.serverLevel().sendParticles(ParticleTypes.LARGE_SMOKE, p.getX(), p.getY() + 1, p.getZ(), 16, 0.3, 0.6, 0.3, 0.02);
            sound(p, SoundEvents.ILLUSIONER_MIRROR_MOVE, 1, 0.8f);
            TakenHearts.say(p, TakenHearts.text("miss"));
        }
    }

    /** 1 = right in front of his eyes, 0 = to the side, -1 = behind. */
    private static double side(ServerPlayer p, Entity from) {
        Vec3 d = new Vec3(from.getX() - p.getX(), 0, from.getZ() - p.getZ());
        return d.lengthSqr() < 0.01 ? 1 : d.normalize().dot(Vec3.directionFromRotation(0, p.getYRot()));
    }

    private static void after(LivingDamageEvent.Post e) {
        if (busy || e.getNewDamage() <= 0) return;
        DamageSource src = e.getSource();
        ServerPlayer by = bearer(src.getEntity());
        if (by != null && e.getEntity() != by && !FallenHeart.pulsing()) {
            St s = st(by);
            if (s.struck.size() > 256) s.struck.clear();
            s.struck.add(e.getEntity().getUUID());
            s.target = e.getEntity().getId();
            s.struckAt = by.level().getGameTime();
            if (e.getEntity().getType().is(EntityTypeTags.UNDEAD)) s.undeadUntil = s.struckAt + 600;
            if (TakenHearts.chord(by, "funeral") && by.getHealth() < by.getMaxHealth()
                    && (e.getEntity().getType().is(EntityTypeTags.UNDEAD) || e.getEntity().hasEffect(MobEffects.WITHER)) && ready(by, "funeral", 60)) by.heal(Math.min(1, e.getNewDamage() * 0.05f));
            if (src.getDirectEntity() == by) for (String h : TakenHearts.held(by)) blow(by, s, h, e.getEntity(), e.getNewDamage());
        }
        ServerPlayer p = bearer(e.getEntity());
        if (p == null || !p.isAlive()) return;
        LivingEntity a = src.getEntity() instanceof LivingEntity q && q != p ? q : null;
        boolean near = a != null && src.getDirectEntity() == a;
        if (a != null && TakenHearts.chord(p, "fever")) {
            st(p).fever = p.level().getGameTime() + 80;
            body(p, st(p));
        }
        for (String h : TakenHearts.held(p)) switch (h) {
            case "amarok" -> {
                if (a == null || !ready(p, "howl", 200)) break;
                sound(p, SoundEvents.WOLF_HOWL, 1.5f, 0.7f);
                call(p, 24, false);
            }
            case "maze_mother" -> {
                if (a != null && !wet(p)) effect(p, MobEffects.CONFUSION, 100, 0);
            }
            case "coroado" -> {
                if (p.getHealth() >= p.getMaxHealth() * 0.4f || a == null || !ready(p, "winter", 1800)) break;
                ServerLevel l = p.serverLevel();
                l.sendParticles(ParticleTypes.SNOWFLAKE, p.getX(), p.getY() + 1, p.getZ(), 160, 2.4, 0.8, 2.4, 0.12);
                sound(p, SoundEvents.PLAYER_HURT_FREEZE, 1.4f, 0.6f);
                for (LivingEntity q : enemies(p, p.getBoundingBox().inflate(5))) {
                    q.setTicksFrozen(Math.max(q.getTicksFrozen(), q.getTicksRequiredToFreeze() + 40));
                    effect(q, MobEffects.MOVEMENT_SLOWDOWN, 40, Signatures.isBoss(q) ? 1 : 6);       // a great boss is only slowed
                }
            }
            case "rei" -> {
                if (!near || p.getHealth() >= p.getMaxHealth() * 0.3f || !ready(p, "sand", 300)) break;
                p.serverLevel().sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, Blocks.SAND.defaultBlockState()), a.getX(), a.getY() + 0.2, a.getZ(), 60, a.getBbWidth() / 2, 0.2, a.getBbWidth() / 2, 0.1);
                sound(p, SoundEvents.SAND_BREAK, 1.4f, 0.5f);
                effect(a, MobEffects.MOVEMENT_SLOWDOWN, 40, Signatures.isBoss(a) ? 1 : 6);
            }
            case "dread_queen" -> {
                if (near) effect(a, MobEffects.MOVEMENT_SLOWDOWN, 40, 1);
            }
            case "void_blossom" -> {
                if (near) strike(a, p.damageSources().thorns(p), e.getNewDamage() * 0.15f);
                if (p.getHealth() < p.getMaxHealth() / 2 && p.getHealth() + e.getNewDamage() >= p.getMaxHealth() / 2 && ready(p, "bloom", 600))
                    p.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0));
            }
            case "orchid_queen" -> {
                if (a != null && !(a instanceof Player)) for (Bee b : p.serverLevel().getEntitiesOfClass(Bee.class, p.getBoundingBox().inflate(16))) {
                    b.setRemainingPersistentAngerTime(400);
                    b.setPersistentAngerTarget(a.getUUID());
                    b.setTarget(a);
                }
            }
            default -> { }
        }
    }

    /** A blow of his own hand has landed. */
    private static void blow(ServerPlayer p, St s, String heart, LivingEntity e, float dealt) {
        ServerLevel l = p.serverLevel();
        switch (heart) {
            case "wither" -> e.addEffect(new MobEffectInstance(MobEffects.WITHER, 60, 0), p);
            case "ignis" -> e.igniteForSeconds(3);
            case "frostmaw" -> {
                if (s.strength < 0.9f || !ready(p, "frost", 80)) return;
                l.sendParticles(ParticleTypes.SNOWFLAKE, e.getX(), e.getY() + 0.8, e.getZ(), 40, 0.8, 0.4, 0.8, 0.08);
                sound(p, SoundEvents.PLAYER_HURT_FREEZE, 1, 0.8f);
                for (LivingEntity q : enemies(p, e.getBoundingBox().inflate(2.5))) {
                    if (q != e) strike(q, p.damageSources().indirectMagic(p, p), 2);
                    effect(q, MobEffects.MOVEMENT_SLOWDOWN, 40, 1);
                }
            }
            case "scylla" -> {
                if (!wet(p)) return;
                LivingEntity next = null;
                for (LivingEntity q : enemies(p, e.getBoundingBox().inflate(4))) if (q != e && (next == null || q.distanceToSqr(e) < next.distanceToSqr(e))) next = q;
                if (next == null || !ready(p, "arc", 60)) return;
                line(l, e.position().add(0, 1, 0), next.position().add(0, 1, 0), ParticleTypes.ELECTRIC_SPARK, 0.2);
                strike(next, p.damageSources().indirectMagic(p, p), 3);
                sound(p, SoundEvents.TRIDENT_THUNDER.value(), 0.3f, 1.8f);
            }
            case "gauntlet" -> {
                if (++s.blows % 4 != 0) return;
                shove(p, e, 1.4);
                sound(p, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1, 0.6f);
            }
            case "tyros" -> {
                if (p.getHealth() < p.getMaxHealth() / 2) p.causeFoodExhaustion(1);
            }
            case "maledictus" -> {
                if (++s.mirror % 10 == 0) wound(p, dealt * 0.25f, 4);
            }
            default -> { }
        }
    }

    // ---------------------------------------------------------------- what mixins ask (both sides)
    /** How fast hunger is spent. */
    public static float hunger(Player p) {
        if (TakenHearts.held(p).isEmpty()) return 1;
        return (has(p, "yeti") && hot(p) ? 2 : 1) * (TakenHearts.chord(p, "tide") && fullMoon(p) ? 0.5f : 1);
    }

    /** His body doesn't close by itself now (only what food does: potions and magic still work). */
    public static boolean openWounds(Player p) {
        if (p.level().isClientSide || TakenHearts.held(p).isEmpty()) return false;
        if (has(p, "gaia") && (!p.level().dimensionType().natural() || p.level().dimension() == Level.END || under(p))) return true;
        return has(p, "ancient_remnant") && p instanceof ServerPlayer sp && st(sp).still < 20;
    }

    public static boolean firmShield(Player p) {
        return has(p, "warborn_aegis");
    }

    public static boolean lightOnSnow(Entity e) {
        return e instanceof Player p && has(p, "yeti");
    }

    /** Thirst comes twice as fast. */
    public static boolean parched(Player p) {
        return has(p, "leviathan") && !p.isInWaterOrRain();
    }

    /** The beast of the full moon has no use for hands. */
    private static boolean beast(Player p) {
        return has(p, "alpha_werewolf") && fullMoon(p);
    }

    static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> STATES.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, TakenGifts::shades);
        bus.addListener(EntityJoinLevelEvent.class, e -> {
            if (e.loadedFromDisk() && e.getEntity().getTags().contains(SHADE)) e.setCanceled(true);       // no shape outlives the one who raised it
        });
        bus.addListener(LivingIncomingDamageEvent.class, TakenGifts::incoming);
        bus.addListener(LivingDamageEvent.Post.class, TakenGifts::after);
        bus.addListener(LivingHealEvent.class, e -> {
            if (bearer(e.getEntity()) instanceof ServerPlayer p && has(p, "abaddon")) e.setAmount(e.getAmount() * 0.8f);
        });
        bus.addListener(EventPriority.LOWEST, LivingDeathEvent.class, e -> {
            ServerPlayer p = bearer(e.getSource().getEntity());
            if (p == null || !enemy0(e.getEntity())) return;
            ItemStack tool = p.getMainHandItem();
            if (has(p, "cogwork") && tool.isDamageableItem() && tool.isDamaged()) tool.setDamageValue(Math.max(0, tool.getDamageValue() - 4));
            if (has(p, "sineiro") && ready(p, "toll", 400)) {
                st(p).tolled = p.level().getGameTime() + 80;
                sound(p, SoundEvents.BELL_BLOCK, 1.6f, 0.5f);
                p.heal(2);
                for (ServerPlayer q : company(p)) q.heal(2);
            }
            if (TakenHearts.chord(p, "mulch") && ready(p, "mulch", 100)) mulch(p, e.getEntity().blockPosition());
            if (has(p, "bonescaller") && !Signatures.isBoss(e.getEntity()) && ready(p, "bones", 1200))
                rise(p, EntityType.SKELETON, e.getEntity().position(), "bones_name", false, 600);
        });
        bus.addListener(LivingDropsEvent.class, e -> {
            if (e.getEntity().getTags().contains(SHADE)) {
                e.setCanceled(true);
                return;
            }
            ServerPlayer p = bearer(e.getSource().getEntity());
            if (p == null || !has(p, "krampus") || Signatures.isBoss(e.getEntity()) || !enemy0(e.getEntity()) || p.getRandom().nextInt(5) != 0) return;
            for (var drop : e.getDrops()) if (drop.getItem().getMaxStackSize() > 1 && !(drop.getItem().getItem() instanceof BossHeartItem) && drop.getItem().getCount() < drop.getItem().getMaxStackSize()) {
                drop.getItem().grow(1);
                return;
            }
        });
        bus.addListener(LivingExperienceDropEvent.class, e -> {
            if (e.getEntity().getTags().contains(SHADE)) e.setCanceled(true);
        });
        bus.addListener(LivingChangeTargetEvent.class, e -> {
            if (!(bearer(e.getNewAboutToBeSetTarget()) instanceof ServerPlayer p)) return;
            if (p.level().getGameTime() < st(p).steam && st(p).blind.contains(e.getEntity().getUUID())) {
                e.setCanceled(true);
                return;
            }
            if (!has(p, "dread_lich")) return;
            if (e.getEntity().getType().is(EntityTypeTags.UNDEAD) && !Signatures.isBoss(e.getEntity()) && !SHADES.containsKey(e.getEntity().getUUID())
                    && p.level().getGameTime() > st(p).undeadUntil && e.getEntity().getLastHurtByMob() != p) e.setCanceled(true);
        });
        bus.addListener(LivingShieldBlockEvent.class, e -> {
            if (!e.getBlocked() || !(bearer(e.getEntity()) instanceof ServerPlayer p)) return;
            if (has(p, "warborn_aegis")) effect(p, MobEffects.MOVEMENT_SLOWDOWN, 40, 0);
            if (has(p, "helvar") && p.getTicksUsingItem() <= 12 && e.getDamageSource().getEntity() instanceof LivingEntity a && a != p) {
                strike(a, p.damageSources().thorns(p), e.getBlockedDamage() * 0.4f);
                sound(p, SoundEvents.ANVIL_LAND, 0.5f, 1.7f);
            }
        });
        bus.addListener(ArmorHurtEvent.class, e -> {
            if (!(bearer(e.getEntity()) instanceof ServerPlayer p) || !TakenHearts.chord(p, "forge")) return;
            for (EquipmentSlot q : List.copyOf(e.getArmorMap().keySet())) {
                float worn = e.getNewDamage(q) * 0.75f;           // whole numbers only: what is left over is drawn by lot
                int whole = (int) worn;
                e.setNewDamage(q, whole + (p.getRandom().nextFloat() < worn - whole ? 1 : 0));
            }
        });
        bus.addListener(LivingFallEvent.class, e -> {
            if (bearer(e.getEntity()) instanceof ServerPlayer p && has(p, "sculptor")) e.setDamageMultiplier(e.getDamageMultiplier() * 1.5f);
            if (bearer(e.getEntity()) instanceof ServerPlayer p && has(p, "atlante")) falls(e, p);
        });
        bus.addListener(net.neoforged.neoforge.event.entity.ProjectileImpactEvent.class, e -> {
            if (!(e.getRayTraceResult() instanceof net.minecraft.world.phys.EntityHitResult hit) || !(bearer(hit.getEntity()) instanceof ServerPlayer p) || !has(p, "pedra")) return;
            var shot = e.getProjectile();
            if (!(shot.getOwner() instanceof LivingEntity who) || who == p || shot.getDeltaMovement().normalize().dot(p.getLookAngle()) > -0.3 || !ready(p, "lid", 160)) return;
            e.setCanceled(true);
            Vec3 back = who.getEyePosition().subtract(shot.position()).normalize().scale(Math.max(1.2, shot.getDeltaMovement().length()));
            shot.setOwner(p);
            shot.setPos(p.getEyePosition().add(back.normalize().scale(1.1)));
            shot.setDeltaMovement(back);
            shot.hurtMarked = true;
            p.serverLevel().sendParticles(ParticleTypes.REVERSE_PORTAL, shot.getX(), shot.getY(), shot.getZ(), 24, 0.2, 0.2, 0.2, 0.1);
            sound(p, SoundEvents.AMETHYST_BLOCK_RESONATE, 1.4f, 0.6f);
            effect(p, MobEffects.BLINDNESS, 80, 0);
            effect(p, MobEffects.MOVEMENT_SLOWDOWN, 80, 0);
        });
        bus.addListener(ArrowLooseEvent.class, e -> {
            if (has(e.getEntity(), "gauntlet")) e.setCharge(Math.round(e.getCharge() / 1.25f));
        });
        bus.addListener(PlayerEvent.BreakSpeed.class, e -> {
            Player p = e.getEntity();
            if (TakenHearts.held(p).isEmpty()) return;
            BlockState b = e.getState();
            float k = 1;
            if (has(p, "sandworm") && b.is(BlockTags.MINEABLE_WITH_SHOVEL)) k *= 2.5f;
            if (has(p, "dwarf_king") && under(p)) k *= 1.15f;
            if (has(p, "sculptor") && p.getMainHandItem().isEmpty() && b.is(BlockTags.BASE_STONE_OVERWORLD)) k *= 4;
            if (k != 1) e.setNewSpeed(e.getNewSpeed() * k);
        });
        bus.addListener(PlayerEvent.HarvestCheck.class, e -> {
            if (has(e.getEntity(), "sculptor") && e.getEntity().getMainHandItem().isEmpty() && e.getTargetBlock().is(BlockTags.BASE_STONE_OVERWORLD)) e.setCanHarvest(true);
        });
        bus.addListener(LivingEvent.LivingVisibilityEvent.class, e -> {
            ServerPlayer p = bearer(e.getEntity());
            if (p == null) return;
            if (has(p, "sandworm") && p.isDiscrete()) e.modifyVisibility(1.25);
            if (has(p, "scorched_sentinel")) e.modifyVisibility(1.3);
            if (has(p, "espantalho") && st(p).still >= 60) e.modifyVisibility(0.34);
            if (p.isDiscrete() && TakenHearts.chord(p, "hush")) e.modifyVisibility(0.75);
        });
        bus.addListener(LivingEquipmentChangeEvent.class, e -> {
            if (e.getSlot() != EquipmentSlot.MAINHAND || e.getFrom().isEmpty() || e.getFrom().is(e.getTo().getItem())
                    || !(bearer(e.getEntity()) instanceof ServerPlayer p) || !has(p, "dwarf_king")) return;
            effect(p, MobEffects.WEAKNESS, 20, 0);
            effect(p, MobEffects.DIG_SLOWDOWN, 20, 0);
        });
        bus.addListener(EntityTeleportEvent.EnderPearl.class, e -> {
            if (has(e.getPlayer(), "ender_guardian")) wound(e.getPlayer(), 4, 4);
        });
        bus.addListener(PlayerWakeUpEvent.class, e -> {
            if (!e.wakeImmediately() && !e.updateLevel() && bearer(e.getEntity()) instanceof ServerPlayer p && has(p, "frostmaw") && p.level().getDayTime() % DAY < 12000) {
                effect(p, MobEffects.WEAKNESS, 2400, 0);
                TakenHearts.say(p, TakenHearts.text("dream"));
            }
        });
        bus.addListener(LivingEntityUseItemEvent.Start.class, e -> {
            if (!(e.getEntity() instanceof Player p) || !has(p, "ashlord") || !e.getItem().is(RAW_MEAT) && !e.getItem().is(RAW_FISH)) return;
            e.setCanceled(true);
            if (p instanceof ServerPlayer sp) TakenHearts.say(sp, TakenHearts.text("raw"));
        });
        bus.addListener(LivingEntityUseItemEvent.Start.class, e -> {         // both sides: his own game counts the gulps too
            if (e.getEntity() instanceof Player p && has(p, "rei") && e.getItem().getUseAnimation() == net.minecraft.world.item.UseAnim.DRINK) e.setDuration(e.getDuration() * 2);
        });
        bus.addListener(LivingEntityUseItemEvent.Finish.class, e -> {
            if (!(bearer(e.getEntity()) instanceof ServerPlayer p)) return;
            if (has(p, "coroado") && (e.getItem().is(COOKED_MEAT) || e.getItem().is(COOKED_FISH)) && e.getItem().getFoodProperties(p) instanceof net.minecraft.world.food.FoodProperties f)
                p.getFoodData().setFoodLevel(Math.max(0, p.getFoodData().getFoodLevel() - Math.round(f.nutrition() * 0.3f)));
            if ((e.getItem().is(Tags.Items.FOODS_FRUIT) || e.getItem().is(Tags.Items.FOODS_VEGETABLE) || e.getItem().is(Tags.Items.FOODS_BERRY))
                    && TakenHearts.chord(p, "graft") && p.getHealth() < p.getMaxHealth() && ready(p, "graft", 200)) p.heal(1);
            if (!has(p, "dead_king")) return;
            var potion = e.getItem().get(DataComponents.POTION_CONTENTS);
            if (potion == null) return;
            for (MobEffectInstance f : potion.getAllEffects()) if (f.is(MobEffects.HEAL) || f.is(MobEffects.REGENERATION)) {
                wound(p, 4, 4);
                return;
            }
        });
        bus.addListener(PlayerContainerEvent.Open.class, e -> {
            if (!(e.getContainer() instanceof MerchantMenu) || !(bearer(e.getEntity()) instanceof ServerPlayer p) || !has(p, "black_charro")) return;
            for (AbstractVillager v : p.serverLevel().getEntitiesOfClass(AbstractVillager.class, p.getBoundingBox().inflate(12), v -> v instanceof Villager && v.getTradingPlayer() == p))
                for (var o : v.getOffers()) o.addToSpecialPriceDiff((int) Math.ceil(o.getBaseCostA().getCount() * 0.25));    // the villager forgets it when the trade ends
        });
        bus.addListener(PlayerInteractEvent.RightClickBlock.class, e -> {
            if (!beast(e.getEntity()) || !(e.getLevel().getBlockEntity(e.getPos()) instanceof Container)) return;
            e.setCanceled(true);
            if (e.getEntity() instanceof ServerPlayer p && e.getHand() == InteractionHand.MAIN_HAND) TakenHearts.say(p, TakenHearts.text("beast"));
        });
        bus.addListener(AttackEntityEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p && bearer(p) != null) st(p).strength = p.getAttackStrengthScale(0.5f);
            if (!beast(e.getEntity()) || !weapon(e.getEntity().getMainHandItem())) return;
            e.setCanceled(true);
            if (e.getEntity() instanceof ServerPlayer p) TakenHearts.say(p, TakenHearts.text("beast"));
        });
    }

    private static boolean weapon(ItemStack s) {
        boolean[] any = {false};
        s.forEachModifier(EquipmentSlot.MAINHAND, (a, m) -> any[0] |= a.is(Attributes.ATTACK_DAMAGE) && m.amount() > 0);
        return any[0];
    }

    private static boolean enemy0(LivingEntity e) {
        return e instanceof Enemy && !(e instanceof OwnableEntity) && !e.getTags().contains(SHADE);
    }
}
