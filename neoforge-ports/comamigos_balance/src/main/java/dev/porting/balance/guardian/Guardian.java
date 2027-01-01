package dev.porting.balance.guardian;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * A guardian of a dead place. He does not use the game's own goals: he is always inside one of the recorded movements ({@link Motion}), the server
 * decides which, and both sides play it from the same instant. What hurts is the weapon itself, where the movement puts it; what moves him in a blow is
 * the movement; and when he walks, his feet and his speed are the same thing.
 */
public final class Guardian extends Monster {
    public enum Kind {
        KNIGHT("cavaleiro", Blow.KNIGHT, 1.25f, 3.2f, 6.5f, 1.15f, BossEvent.BossBarColor.YELLOW, 3.0f, new float[] {-1.7f, 0, 1.6f}, 0.75f),
        RINGER("sineiro", Blow.RINGER, 1.2f, 2.4f, 4.5f, 1.0f, BossEvent.BossBarColor.BLUE, 3.6f, new float[] {-0.9f, 0.5f}, 1.35f);

        public final String look;
        final List<Blow> blows;
        final float pace, turn, turnBlow, haste;
        final BossEvent.BossBarColor color;
        final float stop;                                                         // blocks from the target at which he no longer comes closer
        public final float[] trunk;                                               // circles of his body, along where he looks: nobody stands inside them
        public final float girth;

        Kind(String look, List<Blow> blows, float pace, float turn, float turnBlow, float haste, BossEvent.BossBarColor color, float stop, float[] trunk, float girth) {
            this.look = look;
            this.blows = blows;
            this.pace = pace;
            this.turn = turn;
            this.turnBlow = turnBlow;
            this.haste = haste;
            this.color = color;
            this.stop = stop;
            this.trunk = trunk;
            this.girth = girth;
        }
    }

    /** By era of the world when he wakes, 1 to 8: his life and the blow that every part multiplies. The company's reinforcement comes on top, from the pack. */
    static final float[] LIFE = {220, 300, 400, 520, 660, 820, 1000, 1200}, HIT = {10, 12, 14, 17, 20, 24, 28, 33};
    static final double SEES = 28, LEASH = 44, KNOWS = 52;
    static final float OPEN = 1.3f, BELL = 0.25f;                                 // harm he takes with the guard broken; harm that the bell on his back lets through
    static final float POSTURE = 0.20f, POSTURE_GROWS = 1.2f;                     // share of his life, in blows without a pause, that breaks his guard
    private static final boolean TELLS = System.getProperty("heartforge.photo") != null;   // the test rig wants to know what each blow did
    static final float WAVE_FROM = 2.02f, WAVE_SPEED = 9f, WAVE_FAR = 18f;        // the toll that runs over the ground

    private static final EntityDataAccessor<Integer> CLIP = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);   // movement + 64 * turn of the wheel
    private static final EntityDataAccessor<Integer> SINCE = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);  // game time of its start
    private static final EntityDataAccessor<Integer> GAZE = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);   // whom he looks at

    /** What each instant of the movement does on the side of who sees: sound, dust, the ground that shakes. Set by the client. */
    public static Consumer<Guardian> feel = g -> {};
    public Object shown;                                                          // the client's own notes about him

    public final Kind kind;
    public final Motion motion;
    private Motion.Clip clip;
    private int since;                                                            // tickCount at the start of the movement
    private final float[] pose, before;
    private final ServerBossEvent bar;
    private final Map<String, Integer> rested = new HashMap<>();
    private final Set<UUID> struck = new HashSet<>();
    private final Map<UUID, Float> grudge = new HashMap<>();
    private Blow blow;
    private boolean burst;
    private Player target;
    private BlockPos home;
    private float homeYaw;
    private Seat seat;
    private boolean awake;
    private int pause, alone, blocked, unseen;
    private float posture, breaks = 1;
    private int lastHurt;
    private Vec3 wish = Vec3.ZERO;
    private Path path;
    private int pathAt;
    private String held;                                                          // a movement he is told to repeat (to be looked at)
    private DamageSource killer;
    private Player killedBy;

    public Guardian(EntityType<? extends Guardian> type, Level level, Kind kind) {
        super(type, level);
        this.kind = kind;
        motion = Motion.of(kind.look);
        pose = new float[motion.width];
        before = new float[motion.width];
        clip = motion.clip("vigilia");
        bar = new ServerBossEvent(getDisplayName(), kind.color, BossEvent.BossBarOverlay.PROGRESS);
        bar.setVisible(false);
        setPersistenceRequired();
        xpReward = 0;
    }

    static AttributeSupplier.Builder attributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 220).add(Attributes.ATTACK_DAMAGE, 10).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.STEP_HEIGHT, 1.6).add(Attributes.FOLLOW_RANGE, 48).add(Attributes.MOVEMENT_SPEED, 0.2).add(Attributes.ARMOR, 4).add(Attributes.EXPLOSION_KNOCKBACK_RESISTANCE, 1);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder b) {
        super.defineSynchedData(b);
        b.define(CLIP, 0);
        b.define(SINCE, Integer.MIN_VALUE);
        b.define(GAZE, 0);
    }

    // ---- the movement he is in --------------------------------------------------------------------------------------------------------------------

    public Motion.Clip clip() { return clip; }

    /** Seconds since the movement began, by this side's own clock. */
    public float time(float partial) { return (tickCount - since + partial) / 20f; }

    /** The tick of this side in which it began: tells two blows alike apart. */
    public int startedAt() { return since; }

    public int gaze() { return entityData.get(GAZE); }

    private void play(String name) {
        clip = motion.clip(name);
        since = tickCount;
        if (TELLS) tell("plays " + name + (target == null ? "" : String.format(java.util.Locale.ROOT, " at %.1f blocks", target.distanceTo(this))));
        int turn = (entityData.get(CLIP) >> 6) + 1 & 1023;
        entityData.set(CLIP, clip.index | turn << 6);
        entityData.set(SINCE, (int) level().getGameTime());
        blow = null;
        burst = false;
        struck.clear();
        motion.sample(clip, 0, pose);
    }

    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!level().isClientSide || !CLIP.equals(key) && !SINCE.equals(key) || motion == null) return;
        clip = motion.clips[Math.min(entityData.get(CLIP) & 63, motion.clips.length - 1)];
        int late = entityData.get(SINCE) == Integer.MIN_VALUE ? 0 : (int) level().getGameTime() - entityData.get(SINCE);
        since = tickCount - (late > 12 ? late : 0);                               // the clocks differ by a few ticks; only who arrives midway has to catch up
    }

    // ---- each tick ----------------------------------------------------------------------------------------------------------------------------------

    @Override public void tick() {
        super.tick();
        yBodyRot = yHeadRot = getYRot();
        if (level().isClientSide) feel.accept(this);
    }

    @Override protected void registerGoals() {}

    @Override protected void customServerAiStep() {
        ServerLevel level = (ServerLevel) level();
        wish = Vec3.ZERO;
        if (home == null) settle(blockPosition(), getYRot(), null);
        bar.setProgress(getHealth() / getMaxHealth());
        float t = time(0);
        if (held != null) {
            if (!clip.name.equals(held) || !clip.loop && t > clip.length + 0.4f) play(held);
            advance(level, t);
            if (clip.loop && clip.floor > 0) wish = turned(0, 0, clip.floor / 20 * (clip.name.equals("passo") ? kind.pace : 0.85f));
            return;
        }
        if (tickCount - lastHurt > 60) posture = Math.max(0, posture - getMaxHealth() * 0.002f);
        look(level);
        if (clip.loop) {
            if (target == null) goHome(level);
            else if (!awake) wake(level);
            else hunt(level);
        } else {
            if (clip.name.equals("desafio") && target != null) face(target.position(), 0, kind.turn * 0.6f);
            if (blow != null && target != null && t < blow.aims()) face(target.position(), blow.face(), kind.turnBlow);
            advance(level, t);
            if (t >= clip.length - 0.25f) {
                boolean struckNow = blow != null;
                play("vigilia");
                boolean half = getHealth() < getMaxHealth() / 2;
                pause = struckNow ? (half ? 6 + random.nextInt(10) : 14 + random.nextInt(18)) : 8;
            }
        }
    }

    /** The blow itself: what moves him, whom it finds. */
    private void advance(ServerLevel level, float t) {
        float a = clip.stopped(t, false), from = clip.stopped(Math.max(0, t - 0.05f), false);
        motion.sample(clip, from, before);
        motion.sample(clip, a, pose);
        if (!clip.loop) wish = turned(pose[0] - before[0], 0, pose[1] - before[1]);
        if (blow == null) return;
        for (Blow.Part p : blow.parts()) {
            if (a < p.from() || from > p.to()) continue;
            cut(level, p, from, a);
        }
        Blow.Burst b = blow.burst();
        if (b != null && !burst && a >= b.at()) {
            burst = true;
            motion.sample(clip, b.at(), pose);
            Vec3 at = place(pose, b.bone(), b.p());
            for (Player p : near(8)) {
                double dx = p.getX() - at.x, dz = p.getZ() - at.z, d = Math.sqrt(dx * dx + dz * dz);
                if (d > b.round() + p.getBbWidth() / 2 || p.getY() - getY() > 1.2 || getY() - p.getY() > 2.5 || !struck.add(p.getUUID())) continue;
                strike(p, b.harm(), new Vec3(dx, 0, dz), b.push(), 0.35f, false);
            }
        }
        if (blow.clip().equals("dobre") && t > WAVE_FROM) {
            float r = (t - WAVE_FROM) * WAVE_SPEED;
            if (r < WAVE_FAR) for (Player p : near(WAVE_FAR + 2)) {
                double dx = p.getX() - getX(), dz = p.getZ() - getZ(), d = Math.sqrt(dx * dx + dz * dz);
                if (d > r + 0.5 || d < r - 0.7 || Math.abs(p.getY() - getY()) > 3.5) continue;
                if (!p.onGround() && !p.isInWater() || !struck.add(p.getUUID())) continue;   // whoever is in the air when it passes feels nothing
                strike(p, 0.9f, new Vec3(dx, 0, dz), 0.25f, 0.3f, false);
                p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), this);
            }
        }
    }

    private void cut(ServerLevel level, Blow.Part part, float from, float to) {
        List<Player> who = near(10);
        if (who.isEmpty()) return;
        float[] s = new float[motion.width];
        int steps = 6;
        Vec3 last = null;
        for (int i = 0; i <= steps; i++) {
            float t = from + (to - from) * i / steps;
            if (t < part.from() || t > part.to()) continue;
            motion.sample(clip, t, s);
            Vec3 a = place(s, part.bone(), part.a()), b = place(s, part.other(), part.b()), mid = a.add(b).scale(0.5);
            for (Player p : who) {
                if (struck.contains(p.getUUID())) continue;
                AABB box = p.getBoundingBox().inflate(part.thick());
                if (!box.contains(a) && !box.contains(b) && box.clip(a, b).isEmpty()) continue;
                struck.add(p.getUUID());
                Vec3 out = p.position().subtract(position());
                Vec3 along = last == null ? out : mid.subtract(last);
                strike(p, part.harm(), out.normalize().scale(0.6).add(along.lengthSqr() > 1e-5 ? along.normalize().scale(0.4) : Vec3.ZERO), part.push(), part.lift(), part.breaks());
            }
            last = mid;
        }
    }

    private void strike(Player p, float harm, Vec3 way, float push, float lift, boolean breaks) {
        boolean guard = p.isBlocking();
        float had = p.getHealth();
        boolean hurt = p.hurt(damageSources().mobAttack(this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * harm);
        if (TELLS) tell("hits " + clip.name + " share " + harm + " life " + had + " -> " + p.getHealth() + (guard ? " guarded" : ""));
        if (guard && !hurt) {
            if (breaks) p.disableShield();
            push *= 0.5f;
            lift = 0;
        } else if (!hurt) return;
        Vec3 flat = new Vec3(way.x, 0, way.z);
        if (flat.lengthSqr() > 1e-6) flat = flat.normalize().scale(push * (1 - p.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE)));
        p.setDeltaMovement(p.getDeltaMovement().scale(0.3).add(flat.x, p.onGround() ? lift : lift * 0.4, flat.z));
        p.hurtMarked = true;
    }

    private void tell(String what) { com.mojang.logging.LogUtils.getLogger().info("GUARDIAN {} {} {}", kind.look, String.format(java.util.Locale.ROOT, "%.2f", tickCount / 20f), what); }

    private List<Player> near(double far) {
        return level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(far, 6, far), this::foe);
    }

    private boolean foe(Player p) { return p.isAlive() && !p.isCreative() && !p.isSpectator() && level() == p.level(); }

    /** A point of his body, in the world. What the movement already walked is in his position. */
    private Vec3 place(float[] s, String bone, float[] at) {
        float[] p = motion.point(s, motion.bone(bone), at[0], at[1], at[2]);
        return position().add(turned(p[0], p[1], p[2]));
    }

    /** From his own px (left, up, forward) to blocks of the world. */
    public Vec3 turned(float x, float y, float z) {
        float r = getYRot() * Mth.DEG_TO_RAD, s = Mth.sin(r), c = Mth.cos(r);
        return new Vec3((x * c - z * s) / 16, y / 16, (x * s + z * c) / 16);
    }

    // ---- whom, where, when ------------------------------------------------------------------------------------------------------------------------

    private void look(ServerLevel level) {
        if (target != null && (!foe(target) || target.distanceToSqr(Vec3.atCenterOf(home)) > LEASH * LEASH && target.distanceToSqr(this) > 12 * 12)) target = null;
        if (tickCount % 10 == 0 || target == null && tickCount % 4 == 0) {
            Player best = null;
            double least = Double.MAX_VALUE;
            for (Player p : level.players()) {
                if (!foe(p) || p.distanceToSqr(Vec3.atCenterOf(home)) > LEASH * LEASH) continue;
                double d = p.distanceTo(this);
                if (!awake && (d > SEES || Math.abs(p.getY() - getY()) > 12 || d > 8 && !hasLineOfSight(p))) continue;
                if (awake && d > KNOWS) continue;
                d -= Math.min(8, grudge.getOrDefault(p.getUUID(), 0f) / getMaxHealth() * 40) + (p == target ? 3 : 0);
                if (d < least) { least = d; best = p; }
            }
            target = best;
            grudge.replaceAll((k, v) -> v * 0.97f);
        }
        alone = target == null ? alone + 1 : 0;
        int id = target == null ? 0 : target.getId();
        if (entityData.get(GAZE) != id) entityData.set(GAZE, id);
        if (awake && tickCount % 20 == 0) {
            for (ServerPlayer p : level.players()) {
                if (p.distanceToSqr(this) < KNOWS * KNOWS) bar.addPlayer(p);
                else bar.removePlayer(p);
            }
        }
    }

    private void wake(ServerLevel level) {
        awake = true;
        if (getHealth() >= getMaxHealth()) {                                       // he rises as strong as the world that wakes him
            int era = Mth.clamp(dev.porting.balance.tier.Tiers.current(level.getServer()), 1, 8) - 1;
            getAttribute(Attributes.MAX_HEALTH).setBaseValue(LIFE[era]);
            getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(HIT[era]);
            setHealth(getMaxHealth());
        }
        posture = 0;
        breaks = 1;
        rested.clear();
        bar.setVisible(true);
        for (ServerPlayer p : level.players()) if (p.distanceToSqr(this) < KNOWS * KNOWS) bar.addPlayer(p);
        play("desafio");
    }

    private void sleep() {
        awake = false;
        bar.setVisible(false);
        bar.removeAllPlayers();
        grudge.clear();
    }

    private void goHome(ServerLevel level) {
        Vec3 to = Vec3.atBottomCenterOf(home);
        double d = Math.hypot(to.x - getX(), to.z - getZ());
        if (alone > 200 && awake) sleep();
        if (alone > 100) heal(getMaxHealth() * 0.002f);
        if (alone < 40) { loop("vigilia"); return; }
        if (d < 1.2) {
            if (Math.abs(Mth.wrapDegrees(homeYaw - getYRot())) > 4) {
                setYRot(Mth.approachDegrees(getYRot(), homeYaw, kind.turn));
                loop("passo");
            } else loop("vigilia");
            return;
        }
        if (d > 200 || alone > 1200 && level.getNearestPlayer(this, 40) == null) {
            moveTo(to.x, to.y, to.z, homeYaw, 0);
            return;
        }
        walk(to, false);
    }

    private void hunt(ServerLevel level) {
        double d = Math.hypot(target.getX() - getX(), target.getZ() - getZ());
        if (pause > 0) pause--;
        if (pause == 0 && choose()) return;
        float side = side(target.position());
        unseen = d > kind.stop + 1 && blocked > 30 ? unseen + 1 : Math.max(0, unseen - 2);
        if (unseen > 160) {                                                       // nobody he can reach: he does not stay there to be shot at
            unseen = 0;
            target = null;
            alone = 100;
            return;
        }
        if (d > kind.stop) {
            boolean ride = kind == Kind.KNIGHT && Math.abs(side) < 50 && blocked < 10 && (clip.name.equals("galope") ? d > 7 : d > 12);
            walk(target.position(), ride);
        } else if (Math.abs(side) > 16) {
            face(target.position(), 0, kind.turn);
            loop("passo");
        } else {
            face(target.position(), 0, kind.turn * 0.5f);
            loop("vigilia");
        }
    }

    private void loop(String name) { if (!clip.name.equals(name)) play(name); }

    /** Any of them may be the reason: whoever goes behind his back finds the blow that is for there. */
    private boolean choose() {
        List<Blow> can = new ArrayList<>();
        List<Player> whom = new ArrayList<>();
        int sum = 0;
        for (Player p : near(21)) {
            if (Math.abs(p.getY() - getY()) > 4.5) continue;
            double d = Math.hypot(p.getX() - getX(), p.getZ() - getZ());
            float side = side(p.position());
            for (Blow b : kind.blows) {
                if (!b.fits(d, side) || rested.getOrDefault(b.clip(), 0) > tickCount) continue;
                if (b.near() > 4 && !hasLineOfSight(p)) continue;
                if (b.clip().equals("investida") && !clear(p)) continue;
                can.add(b);
                whom.add(p);
                sum += weight(b);
            }
        }
        if (sum == 0) return false;
        int at = random.nextInt(sum);
        for (int i = 0; i < can.size(); i++) {
            Blow b = can.get(i);
            if ((at -= weight(b)) >= 0) continue;
            target = whom.get(i);
            play(b.clip());
            blow = b;
            rested.put(b.clip(), tickCount + (int) (clip.length * 20) + b.rest());
            return true;
        }
        return false;
    }

    private int weight(Blow b) { return b.clip().equals("giro") && near(7).size() > 1 ? b.weight() * 2 : b.weight(); }

    /** A charge needs ground ahead: no wall and no pit between him and them. */
    private boolean clear(Player p) {
        Vec3 to = p.position().subtract(position());
        int n = Mth.ceil(to.horizontalDistance());
        double y = getY();
        for (int i = 1; i <= n; i++) {
            double x = getX() + to.x * i / n, z = getZ() + to.z * i / n;
            double top = Double.NaN;
            for (int k = 1; k >= -2; k--) {
                BlockPos b = BlockPos.containing(x, y + k - 0.01, z);
                var shape = level().getBlockState(b).getCollisionShape(level(), b);
                if (shape.isEmpty()) continue;
                top = b.getY() + shape.max(net.minecraft.core.Direction.Axis.Y);
                break;
            }
            if (Double.isNaN(top) || top - y > 1.1) return false;
            BlockPos head = BlockPos.containing(x, top + 2, z);
            if (!level().getBlockState(head).getCollisionShape(level(), head).isEmpty()) return false;
            y = top;
        }
        return true;
    }

    /** Degrees from where he looks to that place, positive to his right. */
    private float side(Vec3 to) {
        return Mth.wrapDegrees((float) (Mth.atan2(to.z - getZ(), to.x - getX()) * Mth.RAD_TO_DEG) - 90 - getYRot());
    }

    private void face(Vec3 to, float side, float most) {
        setYRot(getYRot() + Mth.clamp(Mth.wrapDegrees(side(to) - side), -most, most));
    }

    private void walk(Vec3 to, boolean ride) {
        Vec3 next = to;
        if (blocked > 10 || path != null) {                                       // something in the way: he goes around as the animals of this world do
            if (path == null || tickCount - pathAt > 30) {
                path = getNavigation().createPath(BlockPos.containing(to), 1);
                pathAt = tickCount;
                if (blocked == 0 && clearStraight(to)) path = null;
            }
            while (path != null && !path.isDone() && path.getNextEntityPos(this).subtract(position()).horizontalDistance() < 1.6) path.advance();
            if (path != null && path.isDone()) path = null;
            if (path != null) next = path.getNextEntityPos(this);
        }
        face(next, 0, ride ? kind.turn * 1.5f : kind.turn);
        float off = Math.abs(side(next));
        loop(ride ? "galope" : "passo");
        float speed = clip.floor / 16 / 20 * (ride ? 0.85f : kind.pace) * Mth.clamp(1.3f - off / 70, 0.1f, 1);
        float ease = Math.min(1, time(0) / (ride ? 0.8f : 0.4f));
        wish = turned(0, 0, 16 * speed * ease);
    }

    private boolean clearStraight(Vec3 to) {
        return level().clip(new net.minecraft.world.level.ClipContext(position().add(0, 1.2, 0), to.add(0, 1.2, 0), net.minecraft.world.level.ClipContext.Block.COLLIDER,
                net.minecraft.world.level.ClipContext.Fluid.NONE, this)).getType() == net.minecraft.world.phys.HitResult.Type.MISS;
    }

    @Override public void travel(Vec3 ignored) {
        if (level().isClientSide) return;
        double fall = onGround() ? -0.08 : Math.max(-2, getDeltaMovement().y - 0.08);
        Vec3 from = position();
        setDeltaMovement(wish.x, fall, wish.z);
        move(MoverType.SELF, getDeltaMovement());
        double went = position().subtract(from).horizontalDistance(), meant = wish.horizontalDistance();
        blocked = meant > 0.02 && went < meant * 0.35 ? Math.min(blocked + 1, 60) : Math.max(0, blocked - 1);
        setDeltaMovement(0, onGround() ? 0 : fall, 0);
    }

    // ---- what reaches him --------------------------------------------------------------------------------------------------------------------------

    /** The guard is down: kneeling, open to every blow. */
    private boolean open() { return clip.name.equals("quebra") && time(0) >= clip.openFrom && time(0) <= clip.openTo; }

    @Override public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide || isDeadOrDying()) return false;
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return super.hurt(source, amount);
        if (source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_DROWNING) || source.is(net.minecraft.world.damagesource.DamageTypes.IN_WALL)
                || source.is(net.minecraft.world.damagesource.DamageTypes.CACTUS) || source.is(net.minecraft.world.damagesource.DamageTypes.SWEET_BERRY_BUSH)) return false;
        boolean rings = false;
        if (open()) amount *= OPEN;
        else if (kind == Kind.RINGER && source.getSourcePosition() != null && Math.abs(side(source.getSourcePosition())) > 118 && !source.is(DamageTypeTags.BYPASSES_ARMOR)) {
            amount *= BELL;
            rings = true;
        }
        float had = getHealth();
        if (!super.hurt(source, amount)) return false;
        float took = had - getHealth();
        if (TELLS) tell("takes " + took + (rings ? " on the bell" : "") + (open() ? " open" : "") + " left " + getHealth());
        lastHurt = tickCount;
        if (rings) playSound(Guardians.BELL_DULL.get(), 1.4f, 0.95f + random.nextFloat() * 0.1f);
        if (source.getEntity() instanceof Player p && foe(p)) {
            grudge.merge(p.getUUID(), took, Float::sum);
            alone = 0;
            if (target == null && p.distanceToSqr(Vec3.atCenterOf(home)) < LEASH * LEASH) target = p;
        }
        if (isDeadOrDying() || held != null) return true;
        if (!clip.name.equals("quebra") && !clip.name.equals("desafio")) {
            posture += took;
            if (posture >= getMaxHealth() * POSTURE * breaks) {
                posture = 0;
                breaks *= POSTURE_GROWS;
                play("quebra");
            }
        }
        return true;
    }

    @Override public void die(DamageSource source) {
        if (held != null && !level().isClientSide) { discard(); return; }
        killer = source;
        killedBy = lastHurtByPlayer;
        super.die(source);
        if (!level().isClientSide && dead) {
            sleep();
            play("queda");
            if (seat != null) seat.fallen(this);
        }
    }

    /** What he leaves is only there when he is gone. */
    @Override protected void dropAllDeathLoot(ServerLevel level, DamageSource source) {}

    @Override protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel level) || isRemoved()) return;
        if (time(0) < clip.length) return;
        if (killer != null) {
            if (killedBy != null) { lastHurtByPlayer = killedBy; lastHurtByPlayerTime = 100; }
            int era = Mth.clamp(dev.porting.balance.tier.Tiers.current(level.getServer()), 1, 8);
            xpReward = 120 + 60 * era;
            super.dropAllDeathLoot(level, killer);
        }
        remove(RemovalReason.KILLED);
    }

    // ---- his place -----------------------------------------------------------------------------------------------------------------------------------

    void settle(BlockPos at, float yaw, Seat seat) {
        home = at.immutable();
        homeYaw = yaw;
        this.seat = seat;
    }

    /** Who belongs to a place is called back by the place: he is never written down, so there is never a second one. */
    @Override public boolean shouldBeSaved() { return seat == null && super.shouldBeSaved(); }

    boolean idle() { return !awake && isAlive(); }

    @Override public void remove(RemovalReason reason) {
        bar.removeAllPlayers();
        super.remove(reason);
    }

    @Override public void stopSeenByPlayer(ServerPlayer p) {
        super.stopSeenByPlayer(p);
        bar.removePlayer(p);
    }

    @Override public void setCustomName(Component name) {
        super.setCustomName(name);
        if (bar != null) bar.setName(getDisplayName());
    }

    @Override public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (home != null) {
            tag.putLong("Home", home.asLong());
            tag.putFloat("HomeYaw", homeYaw);
        }
        if (held != null) tag.putString("Repeat", held);
    }

    @Override public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("Home")) settle(BlockPos.of(tag.getLong("Home")), tag.getFloat("HomeYaw"), null);
        String want = tag.getString("Repeat");
        held = null;
        for (Motion.Clip c : motion.clips) if (c.name.equals(want)) held = want;
    }

    // ---- what the game would do with a creature like the others ----------------------------------------------------------------------------------------

    @Override public boolean isPushable() { return false; }
    @Override public void push(Entity other) {}
    @Override protected void doPush(Entity other) {}
    @Override public void knockback(double strength, double x, double z) {}
    @Override public boolean isPushedByFluid() { return false; }
    @Override public boolean removeWhenFarAway(double d) { return false; }
    @Override protected boolean shouldDespawnInPeaceful() { return false; }
    @Override public boolean canBeLeashed() { return false; }
    @Override public boolean canChangeDimensions(Level a, Level b) { return false; }
    @Override protected boolean canRide(Entity e) { return false; }
    @Override public boolean fireImmune() { return kind == Kind.KNIGHT; }
    @Override protected void playStepSound(BlockPos pos, BlockState state) {}
    @Override protected SoundEvent getAmbientSound() { return null; }
    @Override protected SoundEvent getHurtSound(DamageSource s) { return kind == Kind.KNIGHT ? SoundEvents.IRON_GOLEM_HURT : Guardians.FLESH.get(); }
    @Override protected SoundEvent getDeathSound() { return null; }
    @Override public float getVoicePitch() { return 0.6f + random.nextFloat() * 0.1f; }
    @Override public boolean addEffect(MobEffectInstance e, Entity by) { return e.getEffect().value().isBeneficial() && super.addEffect(e, by); }
    @Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(5, 3, 5); }
}
