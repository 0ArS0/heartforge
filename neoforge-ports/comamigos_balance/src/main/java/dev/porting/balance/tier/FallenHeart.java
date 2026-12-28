package dev.porting.balance.tier;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingKnockBackEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * Coração Caído. Its stage (Oco, Fragmentado, Devorador, Nexus) is a personal reconstruction, NOT the NeoOrigins evolution:
 * it is kept in the character and only moves through the three trials (record), none of which counts deaths:
 * control (hold the Vazio to its last beat), defence (be wounded inside it, stand, close it early) and answer (strike back
 * at the great boss that wounded him). The world's era only opens each trial. Everything else follows the common frame:
 * essence is a NeoOrigins resource with its own bar, texts come from gen_fallen.py (same numbers as below).
 */
final class FallenHeart {
    private FallenHeart() {}

    static final String RACE = "comamigos_balance:fallen_heart";
    private static final ResourceLocation ESSENCE = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fallen_essencia");
    private static final ResourceLocation LIFE = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fallen_life");
    private static final String KEY = "hf_fallen_heart";       // stage, marks and cooldowns: outlive death, relog and race change
    static final String[] NAMES = {"Oco", "Fragmentado", "Devorador", "Nexus"}, ERAS = {"segunda", "quinta", "oitava"};
    static final int[] LIFE_DELTA = {-6, -4, -2, 2}, GATE = {2, 5, 8}, REQUIRED = {3, 3, 2};
    static final int[] CAP = {24, 36, 48, 60}, RADIUS = {4, 5, 6, 7}, SECONDS = {4, 6, 8, 10};
    static final float[] HIT = {2f, 2f, 3f, 3f}, HEAL = {0.5f, 0.6f, 0.7f, 0.8f};
    private static final int COOLDOWN = 1800, BEAT_COOLDOWN = 3600, BEAT_COST = 36;

    private static final class Fight {
        long next, healAt, answerUntil;
        int pulses, stage;
        float owed;                                            // of the essence each beat takes
        LivingEntity boss;                                     // last great boss that wounded him in this opening
        final Set<LivingEntity> touched = new HashSet<>(), woundedBy = new HashSet<>();
    }

    private static final Map<UUID, Fight> FIGHTS = new HashMap<>();
    private static boolean pulsing, mending;                   // server thread only: marks our own damage / healing

    static boolean is(ServerPlayer p) {
        return RACE.equals(OriginsCompat.race(p));
    }

    private static Fight fight(ServerPlayer p) {
        return FIGHTS.computeIfAbsent(p.getUUID(), k -> new Fight());
    }

    static CompoundTag data(ServerPlayer p) {
        var root = p.getPersistentData();
        if (!root.contains(KEY)) root.put(KEY, new CompoundTag());
        return root.getCompound(KEY);
    }

    static int stage(ServerPlayer p) {
        return Math.clamp(p.getPersistentData().getCompound(KEY).getInt("stage"), 0, 3);
    }

    /** Kinds of creature the current trial already remembers. */
    static int marks(ServerPlayer p) {
        return p.getPersistentData().getCompound(KEY).getCompound("marks").size();
    }

    /** The hearts of the current stage. */
    private static void body(ServerPlayer p) {
        var life = p.getAttribute(Attributes.MAX_HEALTH);
        int want = LIFE_DELTA[stage(p)];
        if (life == null || life.getModifier(LIFE) != null && life.getModifier(LIFE).amount() == want) return;
        life.removeModifier(LIFE);
        life.addTransientModifier(new AttributeModifier(LIFE, want, AttributeModifier.Operation.ADD_VALUE));
        p.setHealth(Math.min(p.getHealth(), p.getMaxHealth()));
    }

    /** One more kind of creature remembered in the current trial; the same kind never counts twice. */
    private static void record(ServerPlayer p, int trial, LivingEntity e) {
        if (stage(p) != trial || trial >= 3 || Tiers.current(p.server) < GATE[trial]) return;
        var d = data(p);
        var marks = d.getCompound("marks");
        String id = BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString();
        if (marks.contains(id)) return;
        marks.putBoolean(id, true);
        if (marks.size() < REQUIRED[trial]) {
            d.put("marks", marks);
            say(p, "O peito guarda outra lembrança: " + marks.size() + " de " + REQUIRED[trial] + ".", ChatFormatting.LIGHT_PURPLE);
            return;
        }
        d.remove("marks");
        d.putInt("stage", trial + 1);
        body(p);
        sound(p, 1.5f, 0.8f);
        say(p, "Um novo ritmo desperta no peito. Agora você é " + NAMES[trial + 1] + ".", ChatFormatting.LIGHT_PURPLE);
    }

    static int essence(ServerPlayer p) {
        return OriginsCompat.resource(p, ESSENCE, 0);
    }

    static void addEssence(ServerPlayer p, int delta) {
        int now = essence(p), want = Math.max(0, Math.min(CAP[stage(p)], now + delta));
        if (want != now) OriginsCompat.changeResource(p, ESSENCE, want - now);
    }

    /** Life that comes back whole, without the loss of the Falsa Cura. */
    static void mend(ServerPlayer p, float life) {
        mending = true;
        try {
            p.heal(life);
        } finally {
            mending = false;
        }
    }

    /** Some seconds without a wound, and the Vazio closed. */
    static boolean calm(ServerPlayer p) {
        Fight f = fight(p);
        return f.next == 0 && p.serverLevel().getGameTime() >= f.healAt;
    }

    /** The damage of this moment is a beat of the Vazio, not a blow of his hand. */
    static boolean pulsing() {
        return pulsing;
    }

    private static boolean enemy(ServerPlayer p, LivingEntity e) {
        return e instanceof Enemy && !(e instanceof OwnableEntity) && !p.isAlliedTo(e) && !e.isAlliedTo(p);
    }

    /** What the aura may touch: enemies, except the ones that only fight back (endermen...) and aren't after him. */
    private static boolean threat(ServerPlayer p, LivingEntity e) {
        return enemy(p, e) && !(e instanceof NeutralMob && e instanceof Mob m && m.getTarget() != p);
    }

    static void reset(ServerPlayer p) {
        Fight f = FIGHTS.remove(p.getUUID());
        if (f != null && f.next != 0) VoidBeat.send(p, 0, List.of());
        var life = p.getAttribute(Attributes.MAX_HEALTH);
        if (life != null) life.removeModifier(LIFE);
        if (p.isAlive()) p.setHealth(Math.min(p.getHealth(), p.getMaxHealth()));
    }

    static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> FIGHTS.remove(e.getEntity().getUUID()));
        bus.addListener(PlayerEvent.Clone.class, e -> {
            FIGHTS.remove(e.getEntity().getUUID());
            var d = e.getOriginal().getPersistentData().getCompound(KEY);
            if (d.isEmpty()) return;
            var kept = d.copy();
            if (e.isWasDeath()) TakenHearts.forget(kept);
            e.getEntity().getPersistentData().put(KEY, kept);
        });
        bus.addListener(PlayerEvent.PlayerRespawnEvent.class, e -> {
            if (!e.isEndConquered() && e.getEntity() instanceof ServerPlayer p && is(p)) addEssence(p, -CAP[3]);
        });
        bus.addListener(LivingKnockBackEvent.class, e -> {
            if (pulsing) e.setCanceled(true);                  // the void pulls life, it doesn't shove
        });
        bus.addListener(LivingHealEvent.class, e -> {
            if (!mending && e.getEntity() instanceof ServerPlayer p && is(p)) e.setAmount(e.getAmount() * (Lair.sheltered(p) ? 1f : HEAL[stage(p)]));
        });
        bus.addListener(LivingDamageEvent.Post.class, FallenHeart::damage);
        bus.addListener(EventPriority.LOWEST, LivingDeathEvent.class, FallenHeart::kill);
    }

    private static void damage(LivingDamageEvent.Post e) {
        if (e.getNewDamage() <= 0) return;
        if (e.getSource().getEntity() instanceof ServerPlayer p && e.getEntity() != p && is(p)) {
            Fight f = FIGHTS.get(p.getUUID());
            if (f != null && f.next == 0 && f.boss == e.getEntity() && p.serverLevel().getGameTime() < f.answerUntil) {
                f.boss = null;
                record(p, 2, e.getEntity());
            }
        }
        if (!(e.getEntity() instanceof ServerPlayer p) || !is(p)) return;
        long t = p.serverLevel().getGameTime();
        Fight f = fight(p);
        f.healAt = t + 160;
        if (f.next != 0 && p.isAlive() && e.getSource().getEntity() instanceof LivingEntity a && enemy(p, a)) {
            if (f.touched.contains(a)) f.woundedBy.add(a);
            if (a.getType().is(Tags.EntityTypes.BOSSES)) f.boss = a;
        }
        if (stage(p) < 3 || !p.isAlive() || p.getHealth() > 4 || essence(p) < BEAT_COST
                || p.hasEffect(MobEffects.ABSORPTION)) return;
        var d = data(p);
        if (t < d.getLong("guard")) return;
        addEssence(p, -BEAT_COST);
        d.putLong("guard", t + BEAT_COOLDOWN);
        p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 160, 0));
        sound(p, 1f, 1.2f);
        say(p, "O último batimento te segura de pé.", ChatFormatting.LIGHT_PURPLE);
    }

    private static void kill(LivingDeathEvent e) {
        if (!(e.getSource().getEntity() instanceof ServerPlayer p) || !is(p) || !enemy(p, e.getEntity())
                || p.distanceToSqr(e.getEntity()) > 32 * 32) return;
        addEssence(p, Signatures.isBoss(e.getEntity()) ? 12 : 3);   // every death counts: what he can hold and the Vazio's rest are the limits
    }

    static void key(ServerPlayer p) {
        if (!p.isAlive() || p.isSpectator() || !is(p)) return;
        Fight f = fight(p);
        var d = data(p);
        long t = p.serverLevel().getGameTime(), wait = d.getLong("ready") - t;
        if (f.next != 0) {
            boolean early = f.pulses >= 2 && f.pulses < SECONDS[f.stage] && essence(p) >= 3;
            Set<LivingEntity> stood = new HashSet<>(f.woundedBy);
            close(p, f, t);
            if (!early) return;
            f.answerUntil = t + 100;
            for (LivingEntity a : stood) record(p, 1, a);
        } else if (p.isShiftKeyDown()) {
            if (!TakenGifts.power(p)) status(p);
        }
        else if (wait > 0) say(p, "O vazio repousa por mais " + (wait + 19) / 20 + " s.", ChatFormatting.GRAY);
        else if (essence(p) < 3) say(p, "O peito está vazio. Falta essência.", ChatFormatting.RED);
        else if (p.getFoodData().getFoodLevel() <= 6) say(p, "Faminto demais para abrir o vazio.", ChatFormatting.RED);
        else {
            f.stage = stage(p);
            f.pulses = 0;
            f.owed = 0;
            f.boss = null;
            f.touched.clear();
            f.woundedBy.clear();
            f.next = t + 1;
            d.putLong("ready", t + COOLDOWN + 20L * SECONDS[f.stage]);   // leaving or changing race never skips the rest
            sound(p, 1f, 0.6f);
        }
    }

    /** Crouch + G with the Vazio closed: what he is and what the current trial still asks. */
    private static void status(ServerPlayer p) {
        int s = stage(p);
        String text = NAMES[s];
        if (s < 3) text += Tiers.current(p.server) < GATE[s] ? " · o próximo ritmo só desperta na " + ERAS[s] + " era"
                : " · lembranças " + data(p).getCompound("marks").size() + " de " + REQUIRED[s];
        var hearts = TakenHearts.held(p);
        if (hearts.isEmpty()) {
            say(p, text, ChatFormatting.LIGHT_PURPLE);
            return;
        }
        var line = Component.literal(text + " · ");
        var names = Component.empty();
        for (String h : hearts) names.append(names.getSiblings().isEmpty() ? "" : ", ").append(TakenHearts.name(h));
        line.append(TakenHearts.text("held", names));
        for (String c : TakenHearts.chords(hearts)) line.append(" · ").append(TakenHearts.text("chord." + c));
        TakenHearts.say(p, line);
    }

    private static void close(ServerPlayer p, Fight f, long t) {
        f.next = 0;
        VoidBeat.send(p, 0, List.of());
        data(p).putLong("ready", t + COOLDOWN);
        sound(p, 0.6f, 0.9f);
        say(p, "O vazio se fecha.", ChatFormatting.DARK_PURPLE);
    }

    /** At his reliquary the Vazio's rest runs faster. */
    static void rest(ServerPlayer p, int ticks) {
        long ready = data(p).getLong("ready");
        if (fight(p).next == 0 && ready > p.serverLevel().getGameTime()) data(p).putLong("ready", ready - ticks);
    }

    static void tick(ServerPlayer p) {
        if (!p.isAlive() || p.isSpectator()) {
            reset(p);
            return;
        }
        body(p);
        TakenGifts.tick(p);
        Fight f = fight(p);
        long t = p.serverLevel().getGameTime();
        if (f.next == 0) {
            if (t % 60 == 0 && stage(p) >= 1 && t >= f.healAt && p.isShiftKeyDown()
                    && p.getHealth() < p.getMaxHealth() && essence(p) >= 9) {
                float before = p.getHealth();
                mend(p, 1);
                if (p.getHealth() > before) addEssence(p, -6);
            }
            return;
        }
        if (t < f.next) return;
        if (f.pulses >= SECONDS[f.stage] || essence(p) < 3 || p.getFoodData().getFoodLevel() <= 6) {
            close(p, f, t);
            return;
        }
        f.next = t + 20;
        f.pulses++;
        f.owed += Lair.cost(p, 3f);
        addEssence(p, -(int) f.owed);
        f.owed -= (int) f.owed;
        LairPiece.heat(p, Kin.FALLEN);
        p.causeFoodExhaustion(2f);
        boolean last = f.pulses == SECONDS[f.stage];
        int r = RADIUS[f.stage];
        List<Integer> held = new ArrayList<>();
        for (LivingEntity a : p.serverLevel().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(r),
                a -> a.isAlive() && threat(p, a) && p.distanceToSqr(a) <= r * r && p.hasLineOfSight(a))) {
            f.touched.add(a);
            if (held.size() < VoidBeat.MOST) held.add(a.getId());
            if (last) record(p, 0, a);
            if (!Signatures.isBoss(a)) a.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, TakenHearts.chord(p, "gravity") ? 50 : 30, 0), p);
            if (f.pulses % 2 != 0) continue;
            int shield = a.invulnerableTime;
            pulsing = true;
            try {
                a.hurt(p.damageSources().indirectMagic(p, p), HIT[f.stage]);
            } finally {
                pulsing = false;
            }
            if (shield <= 10) a.invulnerableTime = shield;     // the pulse doesn't eat the next sword blow
        }
        VoidBeat.send(p, r, held);
    }

    private static void sound(ServerPlayer p, float volume, float pitch) {
        p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, volume, pitch);
    }

    private static void say(ServerPlayer p, String text, ChatFormatting c) {
        p.displayClientMessage(Component.literal(text).withStyle(s -> c == ChatFormatting.LIGHT_PURPLE ? s.withColor(0xA98BFF) : s.withColor(c)), true);
    }
}
