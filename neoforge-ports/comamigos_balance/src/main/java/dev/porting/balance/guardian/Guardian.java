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
import net.minecraft.core.particles.ParticleTypes;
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
        KNIGHT("cavaleiro", "juramento", Blow.KNIGHT, Blow.KNIGHT_LATER, 1.25f, 3.2f, 6.5f, BossEvent.BossBarColor.YELLOW, 3.0f, new float[] {-1.7f, 0, 1.6f}, 0.75f,
                Map.of("ceifada", new float[] {0.80f, 0.15f}, "esmagar", new float[] {1.10f, 0.20f}, "escudada", new float[] {0.38f, 0.14f}, "luas", new float[] {0.80f, 0.15f}, "rastro", new float[] {0.92f, 0.18f}, "salto", new float[] {1.00f, 0.16f})),
        RINGER("sineiro", "cheia", Blow.RINGER, Blow.RINGER_LATER, 1.35f, 3.2f, 5.6f, BossEvent.BossBarColor.BLUE, 3.4f, new float[] {-0.9f, 0.5f}, 1.35f,
                Map.of("martelo", new float[] {0.96f, 0.18f}, "arrasto", new float[] {0.96f, 0.18f}, "giro", new float[] {1.08f, 0.26f}, "punho", new float[] {0.77f, 0.08f}, "sentada", new float[] {0.70f, 0.09f})),
        CROWNED("coroado", "eterno", Blow.CROWNED, Blow.CROWNED_LATER, 1.6f, 3.2f, 5.5f, BossEvent.BossBarColor.WHITE, 4.3f, new float[] {-2.3f, -1.0f, 0.4f, 1.6f}, 0.95f,
                Map.of("bocada", new float[] {0.84f, 0.14f}, "arado", new float[] {1.06f, 0.10f}, "cauda", new float[] {0.66f, 0.10f}, "investida", new float[] {1.20f, 0.14f}, "inverno", new float[] {1.44f, 0.14f},
                        "bote", new float[] {1.10f, 0.14f}, "furia", new float[] {0.84f, 0.14f})),
        STRAW("espantalho", "arde", Blow.STRAW, Blow.STRAW_LATER, 1.25f, 3.6f, 7.5f, BossEvent.BossBarColor.YELLOW, 4.2f, new float[] {0}, 0.75f,
                Map.of("ceifa", new float[] {0.64f, 0.12f}, "reves", new float[] {0.50f, 0.10f}, "debulha", new float[] {0.98f, 0.12f}, "roda", new float[] {0.90f, 0.14f}, "lanca", new float[] {0.86f, 0.07f}, "redemoinho", new float[] {0.80f, 0.14f}, "salto", new float[] {0.60f, 0.12f})),
        KING("rei", "desce", Blow.KING, List.of(), 1.6f, 2.6f, 5.0f, BossEvent.BossBarColor.BLUE, 5.4f, new float[] {-2.6f, -0.9f, 0.9f, 2.6f}, 1.75f,
                Map.of("ceifa", new float[] {0.58f, 0.14f}, "machado", new float[] {1.00f, 0.12f}, "pisao", new float[] {0.95f, 0.16f}, "giro", new float[] {0.90f, 0.16f}, "investida", new float[] {0.72f, 0.16f}, "jarros", new float[] {0.55f, 0.12f})),
        /** The same king, once nobody carries him. */
        CRAWL("rei", "desce", Blow.CRAWL, List.of(), 1.25f, 4.4f, 8.0f, BossEvent.BossBarColor.YELLOW, 3.5f, new float[] {-0.7f, 0.5f}, 1.05f,
                Map.of("corte", new float[] {0.30f, 0.08f}, "martelo", new float[] {0.50f, 0.14f}, "bote", new float[] {0.60f, 0.14f}, "sorve", new float[] {1.3f, 0.2f})),
        /** What the knight becomes when his horse falls; nobody is born like this. */
        FOOT("andante", "juramento", Blow.FOOT, Blow.FOOT_LATER, 1.15f, 5.0f, 9.0f, BossEvent.BossBarColor.YELLOW, 2.4f, new float[] {0}, 0.45f,
                Map.of("talho", new float[] {0.48f, 0.12f}, "reves", new float[] {0.46f, 0.12f}, "machado", new float[] {0.80f, 0.14f}, "varrida", new float[] {0.68f, 0.14f}, "rastro", new float[] {0.92f, 0.18f})),
        /** The three last ones ({@link Last}). He who holds up a star, and he once he has let go of it. */
        SKY("atlante", "larga", Blow.SKY, List.of(), 1.9f, 2.4f, 5.0f, BossEvent.BossBarColor.BLUE, 3.6f, new float[] {0}, 1.55f,
                Map.of("pisao", new float[] {0.92f, 0.14f}, "estrela", new float[] {1.02f, 0.14f}, "empurra", new float[] {1.16f, 0.16f})),
        FREE("atlante", "larga", Blow.FREE, List.of(), 1.25f, 4.4f, 8.0f, BossEvent.BossBarColor.WHITE, 4.4f, new float[] {0}, 1.55f,
                Map.of("soco", new float[] {0.24f, 0.08f}, "martelo", new float[] {0.68f, 0.14f}, "orbita", new float[] {0.72f, 0.16f}, "cometa", new float[] {1.02f, 0.14f})),
        STONE("pedra", "deita", Blow.STONE, List.of(), 1.35f, 3.4f, 6.0f, BossEvent.BossBarColor.PURPLE, 6.0f, new float[] {0}, 1.0f,
                Map.of("basta", new float[] {0.62f, 0.12f}, "palmas", new float[] {0.78f, 0.14f}, "parede", new float[] {1.0f, 0.16f}, "lanca", new float[] {1.18f, 0.16f})),
        MAW("pedra", "deita", Blow.MAW, List.of(), 0.52f, 4.8f, 9.0f, BossEvent.BossBarColor.RED, 5.0f, new float[] {0}, 1.2f,
                Map.of("morde", new float[] {0.38f, 0.10f}, "garras", new float[] {0.32f, 0.10f})),
        FORGE("forja", "forja", Blow.FORGE, List.of(), 1.15f, 2.6f, 5.4f, BossEvent.BossBarColor.RED, 6.0f, new float[] {-0.7f, 0.9f}, 1.9f,
                Map.of("martelo", new float[] {0.84f, 0.14f}, "varre", new float[] {0.56f, 0.12f}, "soco", new float[] {0.42f, 0.10f})),
        EMBER("forja", "forja", Blow.EMBER, List.of(), 0.42f, 3.4f, 6.4f, BossEvent.BossBarColor.YELLOW, 6.2f, new float[] {-0.7f, 0.9f}, 1.9f,
                Map.of("alabarda", new float[] {1.34f, 0.16f}, "sino", new float[] {1.44f, 0.16f}, "foice", new float[] {1.20f, 0.14f}, "espada", new float[] {1.14f, 0.14f}, "martelo", new float[] {0.84f, 0.14f})),
        BARE("forja", "arranca", Blow.BARE, List.of(), 0.44f, 4.2f, 7.6f, BossEvent.BossBarColor.RED, 5.6f, new float[] {-0.7f, 0.9f}, 1.9f,
                Map.of("esmaga", new float[] {0.52f, 0.14f}, "martelo3", new float[] {0.56f, 0.12f}));

        public final String look;
        public final String change;                                               // the movement in which he becomes what he is in the second half
        final List<Blow> blows, all;
        final float pace, turn, turnBlow;
        final BossEvent.BossBarColor color;
        final float stop;                                                         // blocks from the target at which he no longer comes closer
        public final float[] trunk;                                               // circles of his body, along where he looks: nobody stands inside them
        public final float girth;
        /** Blows he may hold back, or let go early: the instant at which the arm is already up, and how long that moment is in the record. Both sides play it the same. */
        final Map<String, float[]> holds;

        Kind(String look, String change, List<Blow> blows, List<Blow> later, float pace, float turn, float turnBlow, BossEvent.BossBarColor color, float stop, float[] trunk, float girth, Map<String, float[]> holds) {
            this.look = look;
            this.change = change;
            this.blows = blows;
            List<Blow> both = new ArrayList<>(blows);
            both.addAll(later);
            all = List.copyOf(both);
            this.pace = pace;
            this.turn = turn;
            this.turnBlow = turnBlow;
            this.color = color;
            this.stop = stop;
            this.trunk = trunk;
            this.girth = girth;
            this.holds = holds;
        }

        /** How he stands, walks and runs. */
        public String still() {
            return switch (this) { case CRAWL -> "chao"; case FREE -> "solto"; case MAW -> "fome"; case EMBER -> "brasa"; case BARE -> "nua"; default -> "vigilia"; };
        }
        String walks() {
            return switch (this) { case CRAWL -> "rasto"; case FREE -> "andar"; case STONE -> "avanca"; case MAW -> "persegue"; case FORGE -> "arrasta"; case EMBER -> "corre"; case BARE -> "corre3"; default -> "passo"; };
        }
        String runs() {
            return switch (this) { case STRAW, KING, RINGER, SKY -> "corrida"; case FREE -> "dispara"; case STONE, MAW, FORGE, EMBER, BARE -> walks(); default -> "galope"; };
        }
        /** How much of the recorded pace he uses when he runs. */
        float swift() {
            return switch (this) { case FREE -> 0.62f; case STONE -> 1.75f; case MAW -> 0.74f; case FORGE -> 1.35f; case EMBER -> 0.56f; case BARE -> 0.60f; default -> 0.85f; };
        }
        /** One of the three last ones. */
        public boolean last() { return ordinal() >= SKY.ordinal(); }
        /** The share of his life at which he becomes the next thing he is; 0 when there is nothing else. */
        float gives() {
            return switch (this) { case FORGE -> 0.66f; case EMBER -> 0.33f; case FREE, MAW, BARE, CRAWL -> 0; default -> 0.5f; };
        }
        /** Of the life of his era. */
        float life() { return this == STONE || this == MAW ? 0.95f : this == FORGE || this == EMBER || this == BARE ? 1.25f : 1; }
        String broken() { return this == CRAWL || this == FREE || this == MAW ? "quebra2" : this == BARE ? "quebra3" : "quebra"; }
        /** He has another body in the second half of the fight, or when something falls from under him. */
        Kind after() {
            return switch (this) { case KNIGHT -> FOOT; case KING -> CRAWL; case SKY -> FREE; case STONE -> MAW; case FORGE -> EMBER; case EMBER -> BARE; default -> this; };
        }
        /** What he is when he wakes. */
        Kind first() {
            return switch (this) { case FOOT -> KNIGHT; case CRAWL -> KING; case FREE -> SKY; case MAW -> STONE; case EMBER, BARE -> FORGE; default -> this; };
        }
        Kind on(int times) { Kind k = first(); for (int i = 0; i < times; i++) k = k.after(); return k; }
        int stage() { int n = 0; for (Kind k = first(); k != this; k = k.after()) n++; return n; }
    }

    /** By era of the world when he wakes, 1 to 8: his life and the blow that every part multiplies. The company's reinforcement comes on top, from the pack. */
    static final float[] LIFE = {480, 660, 880, 1150, 1450, 1800, 2200, 2640}, HIT = {15, 18, 21, 25, 30, 36, 42, 50};
    static final double SEES = 28, LEASH = 44, FURTHEST = 84, KNOWS = 52;      // from his place: how far he follows when calm, and when nothing holds him back
    static final float OPEN = 1.3f, BELL = 0.25f;                                 // harm he takes with the guard broken; harm that the bell on his back lets through
    static final float POSTURE = 0.20f, POSTURE_GROWS = 1.2f;                     // share of his life, in blows without a pause, that breaks his guard
    private static final boolean TELLS = System.getProperty("heartforge.photo") != null;   // the test rig wants to know what each blow did
    static final float FEEDS = 0.08f;                                              // share of his life that each fallen gives back

    private static final EntityDataAccessor<Integer> CLIP = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);   // movement + 64 * turn of the wheel
    private static final EntityDataAccessor<Integer> SINCE = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);  // game time of its start
    private static final EntityDataAccessor<Integer> GAZE = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);   // whom he looks at

    private static final EntityDataAccessor<Integer> LAG = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);    // ticks this blow is held back (below 0: hurried)
    private static final EntityDataAccessor<Boolean> SECOND = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> RISES = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);  // game time at which he is whole out of the ground
    private static final EntityDataAccessor<Integer> STAGE = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);   // how many bodies he has left behind
    // of the three last ones: how far from where it was recorded falls what he throws (px, his own sides); a place of the world that matters to this blow; who is caught there (-1: nobody, a thing); what she has hardened against
    private static final EntityDataAccessor<org.joml.Vector3f> SHIFT = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.VECTOR3), AIM = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.VECTOR3);
    private static final EntityDataAccessor<Integer> BOND = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT), HARD = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);

    /** What each instant of the movement does on the side of who sees: sound, dust, the ground that shakes. Set by the client. */
    public static Consumer<Guardian> feel = g -> {};
    private static final Set<String> LOOSE = Set.of("onda", "roda", "brasa", "marca", "jorro", "pancada", "nevasca", "espinho", "caco", "seca", "suga", "estoura", "labareda", "puxa");   // instants at which a movement lets something go over the ground
    private static final int ANSWERS = 2;                                         // after so many answers in a row he has to breathe whole

    public Object shown;                                                          // the client's own notes about him

    public Kind kind;                                                             // changes once: the knight, when his horse falls
    public Motion motion;
    private Motion.Clip clip;
    private int since;                                                            // tickCount at the start of the movement
    private float[] pose, before;
    private final ServerBossEvent bar;                                            // his life; the horse has no bar: it is seen in the fight (owner, 2027-01-01)
    private float steed = 1;                                                      // of the horse, 1 to 0
    private boolean falls, onHorse, whole;                                        // the horse will fall as soon as it can; this harm is the horse's; nothing holds his life back
    private final Map<String, Integer> rested = new HashMap<>();
    private final Set<UUID> struck = new HashSet<>();
    private final Focus focus = new Focus();
    private int turnsTo;                                                          // ticks spent turning to who matters instead of hitting who is at hand
    private Blow blow;
    private boolean burst;
    private Player target;
    private BlockPos home;
    private float homeYaw;
    private Seat seat;
    private boolean awake;
    private int pause, alone, blocked, unseen;
    private boolean turning, chains;                                              // half of him is gone: he changes as soon as this movement ends; he will not rest after this blow
    private int chained;
    private int patience = 2, answers;                                            // blows he still takes in this rest; rests already cut short
    private boolean eager, left;                                                  // the next one is an answer; to somebody who is stepping back
    private float stride = 1;                                                     // how much of the recorded leap he needs to reach them
    private String lastBlow = "";
    private final Map<String, Integer> landed = new HashMap<>();                  // what has worked against each of them
    private final Map<UUID, Float> archers = new HashMap<>();
    private final List<Wave> waves = new ArrayList<>();
    private final List<Mark> marks = new ArrayList<>();
    private final List<Fire> fires = new ArrayList<>();

    private record Mark(double x, double y, double z, int turn) {}                // the water boils there before it rises
    private record Fire(double x, double y, double z, int until) {}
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
        if (kind == Kind.CROWNED) limbs = new Limb[] {new Limb(this, "head", new float[] {0, 70, 54}, 1.9f, 2.0f), new Limb(this, "hips", new float[] {0, 42, -34}, 1.8f, 2.6f)};
        if (kind == Kind.KING) limbs = new Limb[] {new Limb(this, "litter", new float[] {0, 30, 46}, 2.8f, 3.6f), new Limb(this, "litter", new float[] {0, 30, -46}, 2.8f, 3.6f)};
        if (kind == Kind.STONE) limbs = new Limb[] {new Limb(this, "palmaR", new float[] {88, 118, 33}, 2.4f, 2.4f), new Limb(this, "palmaL", new float[] {-75, 73, 56}, 2.4f, 2.4f), new Limb(this, TIE, null, 2.6f, 2.9f)};
        if (kind == Kind.FORGE) limbs = new Limb[] {new Limb(this, "maR", new float[] {68, 22, 50}, 2.5f, 2.5f), new Limb(this, "maL", new float[] {-66, 24, 62}, 2.7f, 2.7f), new Limb(this, TIE, null, 2.6f, 2.9f)};
        last = kind.last() ? new Last(this) : null;
        setId(getId());
        setPersistenceRequired();
        xpReward = 0;
    }

    // ---- what of him is out of his box: the head, far ahead, and the rump ------------------------------------------------------------------------------

    private static final String TIE = "elo";                                      // not of his body: the slabs around somebody, the chain that holds them, the heart that lies there
    private Limb[] limbs;
    private Limb through;                                                         // the part that this blow came in by
    private float[] felt;

    public static final class Limb extends net.neoforged.neoforge.entity.PartEntity<Guardian> {
        private final String bone;
        private final float[] at;
        private final net.minecraft.world.entity.EntityDimensions size;

        Limb(Guardian g, String bone, float[] at, float wide, float high) {
            super(g);
            this.bone = bone;
            this.at = at;
            size = net.minecraft.world.entity.EntityDimensions.scalable(wide, high);
            refreshDimensions();
        }

        @Override protected void defineSynchedData(SynchedEntityData.Builder b) {}
        @Override protected void readAdditionalSaveData(CompoundTag t) {}
        @Override protected void addAdditionalSaveData(CompoundTag t) {}
        boolean of(String bone) { return this.bone.equals(bone); }
        @Override public boolean isPickable() { return getParent().isAlive() && (at != null || getParent().bond() != 0); }
        @Override public boolean hurt(DamageSource s, float amount) {
            Guardian g = getParent();
            if (isInvulnerableTo(s) || at == null && g.bond() == 0) return false;
            if (at == null) return !level().isClientSide && g.last.hits(s);
            g.through = this;
            boolean done = g.hurt(s, amount);
            g.through = null;
            return done;
        }
        @Override public boolean is(Entity e) { return this == e || getParent() == e; }
        @Override public net.minecraft.world.entity.EntityDimensions getDimensions(net.minecraft.world.entity.Pose p) { return size; }
        @Override public boolean shouldBeSaved() { return false; }
    }

    @Override public boolean isMultipartEntity() { return limbs != null; }
    @Override public net.neoforged.neoforge.entity.PartEntity<?>[] getParts() { return limbs; }

    /** The numbers of the parts follow his own, on both sides. */
    @Override public void setId(int id) {
        super.setId(id);
        if (limbs != null) for (int i = 0; i < limbs.length; i++) limbs[i].setId(id + i + 1);
    }

    private void limbs() {
        if (felt == null) felt = new float[motion.width];
        sampled(clip, clip.stopped(time(0), false), felt);
        for (Limb l : limbs) {
            Vec3 to = l.at == null ? bond() == 0 ? position().add(0, 3, 0) : aim().add(0, 1.4, 0) : kind == Kind.CRAWL ? place(felt, "chest", new float[] {0, 82, 4}) : place(felt, l.bone, l.at);
            l.xo = l.xOld = l.getX();
            l.yo = l.yOld = l.getY();
            l.zo = l.zOld = l.getZ();
            l.setPos(to.x, to.y - l.getBbHeight() / 2, to.z);
        }
    }

    static AttributeSupplier.Builder attributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, LIFE[0]).add(Attributes.ATTACK_DAMAGE, HIT[0]).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.STEP_HEIGHT, 1.6).add(Attributes.FOLLOW_RANGE, 48).add(Attributes.MOVEMENT_SPEED, 0.2).add(Attributes.ARMOR, 4).add(Attributes.EXPLOSION_KNOCKBACK_RESISTANCE, 1);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder b) {
        super.defineSynchedData(b);
        b.define(CLIP, 0);
        b.define(SINCE, Integer.MIN_VALUE);
        b.define(GAZE, 0);
        b.define(SECOND, false);
        b.define(LAG, 0);
        b.define(STAGE, 0);
        b.define(SHIFT, new org.joml.Vector3f());
        b.define(AIM, new org.joml.Vector3f());
        b.define(BOND, 0);
        b.define(HARD, 0);
        b.define(RISES, 0);
    }

    /** On either of his two bodies: the one that rides and the one that walks. */
    public boolean knight() { return kind == Kind.KNIGHT || kind == Kind.FOOT; }

    public boolean crowned() { return kind == Kind.CROWNED; }

    public boolean straw() { return kind == Kind.STRAW; }

    /** Carried or not. */
    public boolean king() { return kind == Kind.KING || kind == Kind.CRAWL; }

    public boolean afoot() { return kind == Kind.FOOT; }

    /** Nobody carries him any more. */
    public boolean crawls() { return kind == Kind.CRAWL; }

    /** Under the ground, on his way to somewhere else: nothing reaches him there. */
    private boolean buried() { return last != null && Last.burrows(kind.look, clip.name, time(0)) || straw() && (clip.name.equals("some") && time(0) > 1.25f || clip.name.equals("brota") && time(0) < 0.3f); }

    private BossEvent.BossBarColor raging() { return last != null ? kind.color : knight() || straw() ? BossEvent.BossBarColor.RED : king() ? BossEvent.BossBarColor.YELLOW : crowned() ? BossEvent.BossBarColor.BLUE : BossEvent.BossBarColor.GREEN; }

    /** Another body, with its own record of movements. */
    private void become(Kind k) {
        if (kind == k) return;
        kind = k;
        motion = Motion.of(k.look);
        pose = new float[motion.width];
        before = new float[motion.width];
        clip = motion.clip(k.still());
        refreshDimensions();
    }

    @Override protected net.minecraft.world.entity.EntityDimensions getDefaultDimensions(net.minecraft.world.entity.Pose p) {
        return kind == Kind.MAW ? net.minecraft.world.entity.EntityDimensions.scalable(2.8f, 7.2f).withEyeHeight(5.4f) : kind == Kind.FOOT ? net.minecraft.world.entity.EntityDimensions.scalable(1.4f, 3.7f).withEyeHeight(3.2f) : kind == Kind.CRAWL ? net.minecraft.world.entity.EntityDimensions.scalable(2.4f, 3.7f).withEyeHeight(3.2f) : super.getDefaultDimensions(p);
    }

    // ---- the movement he is in --------------------------------------------------------------------------------------------------------------------

    public Motion.Clip clip() { return clip; }

    /** Seconds since the movement began, by this side's own clock. */
    public float time(float partial) {
        float t = (tickCount - since + partial) / 20f;
        int lag = entityData.get(LAG);
        float[] hold = lag == 0 ? null : kind.holds.get(clip.name);
        if (hold == null || t <= hold[0]) return t;
        float takes = hold[1] + lag / 20f;
        return t < hold[0] + takes ? hold[0] + (t - hold[0]) * hold[1] / takes : t - lag / 20f;
    }

    /** The tick of this side in which it began: tells two blows alike apart. */
    public int startedAt() { return since; }

    /** Past the half of his life. */
    public boolean second() { return entityData.get(SECOND); }

    /** 0 when the second half begins, 1 when there is nothing left: the nearer his end, the less he rests. */
    public float fury() {
        float left = getHealth() / getMaxHealth();
        if (kind == Kind.EMBER) return 0.5f * Mth.clamp((0.66f - left) / 0.33f, 0, 1);
        if (kind == Kind.BARE) return 0.45f + 0.55f * Mth.clamp(1 - left / 0.33f, 0, 1);
        return halved();
    }

    private float halved() { return second() ? Mth.clamp(1 - getHealth() / (getMaxHealth() * 0.5f), 0, 1) : 0; }

    public int gaze() { return entityData.get(GAZE); }

    private void play(String name) { play(name, 0); }

    private void play(String name, int lag) {
        clip = motion.clip(name);
        entityData.set(LAG, lag);
        if (last != null) entityData.set(SHIFT, new org.joml.Vector3f());
        since = tickCount;
        if (TELLS) tell("plays " + name + (second() ? String.format(java.util.Locale.ROOT, " fury %.2f", fury()) : "") + (target == null ? "" : String.format(java.util.Locale.ROOT, " at %.1f blocks, %.1f up, for %s, anger %.2f", target.distanceTo(this), target.getY() - getY(), target.getScoreboardName(), anger)));
        int turn = (entityData.get(CLIP) >> 6) + 1 & 1023;
        entityData.set(CLIP, clip.index | turn << 6);
        entityData.set(SINCE, (int) level().getGameTime());
        blow = null;
        burst = false;
        chains = false;
        stride = 1;
        leaps = false;
        struck.clear();
        sampled(clip, 0, pose);
    }

    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!level().isClientSide || !CLIP.equals(key) && !SINCE.equals(key) && !STAGE.equals(key) || motion == null) return;
        become(kind.on(entityData.get(STAGE)));
        clip = motion.clips[Math.min(entityData.get(CLIP) & 63, motion.clips.length - 1)];
        int late = entityData.get(SINCE) == Integer.MIN_VALUE ? 0 : (int) level().getGameTime() - entityData.get(SINCE);
        since = tickCount - (late > 12 ? late : 0);                               // the clocks differ by a few ticks; only who arrives midway has to catch up
    }

    // ---- each tick ----------------------------------------------------------------------------------------------------------------------------------

    @Override public void tick() {
        super.tick();
        yBodyRot = yHeadRot = getYRot();
        if (limbs != null) limbs();
        if (level().isClientSide) feel.accept(this);
    }

    static final int RISING = 64;

    /** Called back by a wake: he comes up out of the ground where his heart was, and until he is whole he neither sees nor can be hurt. */
    void rises() { entityData.set(RISES, (int) level().getGameTime() + RISING); }

    /** How much of him is out of the ground, 0 to 1. */
    public float risen(float partial) {
        int until = entityData.get(RISES);
        return until == 0 ? 1 : Mth.clamp(1 - (until - (int) level().getGameTime() - partial) / RISING, 0, 1);
    }

    private boolean comes(ServerLevel level) {
        if (entityData.get(RISES) == 0) return false;
        float up = risen(0);
        if (up >= 1) { entityData.set(RISES, 0); return false; }
        BlockState under = level.getBlockState(blockPosition().below());
        double wide = getBbWidth() * 0.5;
        if (!under.isAir()) level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, under), getX(), getY() + 0.15, getZ(), 40, wide, 0.1, wide, 0.2);
        level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, getX(), getY() + 0.1, getZ(), 2, wide, 0.05, wide, 0.01);
        if (tickCount % 9 == 1) {
            level.playSound(null, getX(), getY(), getZ(), under.getSoundType().getBreakSound(), net.minecraft.sounds.SoundSource.HOSTILE, 2.5f, 0.5f);
            level.playSound(null, getX(), getY(), getZ(), Guardians.FAR.get(), net.minecraft.sounds.SoundSource.HOSTILE, 1.5f, 0.7f + 0.3f * up);
        }
        return true;
    }

    @Override protected void registerGoals() {}

    @Override protected void customServerAiStep() {
        ServerLevel level = (ServerLevel) level();
        wish = Vec3.ZERO;
        if (home == null) settle(blockPosition(), getYRot(), null);
        if (born) { born(); return; }
        if (comes(level)) { loop(kind.still()); return; }
        bar.setProgress(getHealth() / getMaxHealth());
        powers(level);
        if (last != null) last.tick(level);
        if (isRemoved()) return;
        float t = time(0);
        if (held != null) {
            if (!clip.name.equals(held) || !clip.loop && t > clip.length + 0.4f) {
                play(held);
                if (TELLS) for (Blow b : kind.all) if (b.clip().equals(held)) blow = b;       // under the test rig it also lands
            }
            advance(level);
            if (clip.loop && clip.floor > 0) wish = turned(0, 0, clip.floor / 20 * (clip.name.equals(kind.walks()) ? kind.pace : 0.85f));
            return;
        }
        if (tickCount - lastHurt > 60) posture = Math.max(0, posture - getMaxHealth() * 0.002f);
        look(level);
        if (falls && !dismounts() && !clip.name.equals(kind.change) && !clip.name.equals("desafio") && !(clip.name.equals("salto") && t > 0.9f && t < 2.3f)) {
            falls = false;
            chained = 0;
            posture = 0;
            play("desmonta");
            return;
        }
        if (dismounts()) {                                                        // from one body to the other: he does nothing else until he has both feet on the ground
            advance(level);
            if (t < clip.length - 0.1f) return;
            become(Kind.FOOT);
            entityData.set(STAGE, 1);
            rested.clear();
            landed.clear();
            play("vigilia");
            pause = 8;
            return;
        }
        if (turning && awake && (clip.loop || t >= clip.length - 0.25f)) {
            turning = false;
            if (kind == Kind.KING || last != null) {
                become(kind.after());
                entityData.set(STAGE, kind.stage());
            }
            if (last != null) last.rest();
            entityData.set(SECOND, true);
            bar.setColor(raging());
            rested.clear();
            marks.clear();
            posture = 0;
            chained = 0;
            play(kind.change);
            return;
        }
        if (clip.loop) {
            if (target == null) goHome(level);
            else if (!awake) wake(level);
            else hunt(level);
        } else {
            if ((clip.name.equals("desafio") || clip.name.equals(kind.change)) && target != null) face(target.position(), 0, kind.turn * 0.6f);
            if (blow != null && target != null) {
                if (t < blow.aims()) face(ahead(target, blow.aims() - t), blow.face(), kind.turnBlow);
                else if (blow.later() != null && t > blow.later()[0] && t < blow.later()[1]) face(ahead(target, 0.2f), blow.later()[2], kind.turnBlow);
                if (blow.step() != null && t < blow.step().until()) stride = blow.step().of(ahead(target, blow.step().ahead()).subtract(position()).horizontalDistance());
                if (blow.clip().equals("investida") && second() && t > 1.3f && t < 2.5f && tickCount % 3 == 0) fire(getX(), getZ(), 70);
            }
            advance(level);
            if (clip.name.equals("some")) {                                       // he is gone, and comes out of the ground beside them
                if (t >= clip.length - 0.05f) sprouts(level);
                return;
            }
            if (t >= recovers()) {
                boolean struckNow = blow != null, more = chains;
                play(kind.still());
                if (more) pause = 0;
                else {                                                            // after the sequence he breathes: that is when he can be reached
                    chained = 0;
                    pause = !struckNow ? 6 : second() ? Math.round(Mth.lerp(fury(), 18, 9) + random.nextInt(12) * Mth.lerp(fury(), 1, 0.5f)) : quick() ? 20 + random.nextInt(14) : 24 + random.nextInt(16);
                    patience = (second() ? 1 : 2) + random.nextInt(2);
                }
            }
        }
    }

    /** When he is free again. In his fury he no longer puts himself back together after each blow, but what the blow still has to do is always done. */
    private float recovers() {
        float end = clip.length - (chains ? 0.7f : 0.25f), hurry = kind == Kind.RINGER ? Math.max(fury(), second() ? 0.6f : 0.4f) : fury();      // the ringer takes long to straighten up: some of it is always left out
        if (blow == null || hurry == 0) return end;
        float over = 0;
        for (Blow.Part p : blow.parts()) over = Math.max(over, p.to());
        if (blow.burst() != null) over = Math.max(over, blow.burst().at());
        for (Motion.Event e : clip.events) if (LOOSE.contains(e.kind())) over = Math.max(over, e.at());
        if (clip.name.equals("sopro")) over = BREATH[1];
        if (last != null) over = Math.max(over, Last.over(kind.look, clip));
        if (last != null && Last.burrows(kind.look, clip.name, Last.arrives(clip.name))) return end - 0.15f;     // the record brings her back to where she went down: it is cut before
        if (clip.name.equals("tombo")) return end;                                // he is lying on the bell, and has to turn round: it is the price of it
        return Math.min(end, Math.max(over + (chains ? 0.35f : 0.7f), end - (chains ? 1.6f : 0.8f) * hurry));
    }

    /** The blow itself: what moves him, whom it finds. */
    private void advance(ServerLevel level) {
        float a = clip.stopped(time(0), false), from = clip.stopped(Math.max(0, time(-1)), false);
        motion.sample(clip, from, before);
        sampled(clip, a, pose);
        if (!clip.loop && !(last != null && Last.burrows(kind.look, clip.name, Last.arrives(clip.name)))) wish = turned(pose[0] - before[0], 0, pose[1] - before[1]).scale(stride);
        if (last != null && blow != null && target != null && a < blow.aims()) {             // arms this long do not close on who hugs him: he makes room while he raises them
            Vec3 off = position().subtract(target.position()).multiply(1, 0, 1);
            double d = off.length(), need = Blow.room(kind.look, clip.name) - d;
            if (need > 0 && d > 0.05) wish = wish.add(off.scale(Math.min(0.42, 0.06 + need / 4) / d));
        }
        for (Motion.Event e : clip.events) if (e.at() > from && e.at() <= a) power(level, e);
        if (blow == null) return;
        if (clip.name.equals("sopro") && a > BREATH[0] && a < BREATH[1]) breathe(level);
        for (float again : blow.again()) if (from < again && a >= again) struck.clear();
        for (Blow.Part p : blow.parts()) {
            if (a < p.from() || from > p.to()) continue;
            cut(level, p, from, a);
        }
        Blow.Burst b = blow.burst();
        if (b != null && !burst && a >= b.at()) {
            burst = true;
            sampled(clip, b.at(), pose);
            Vec3 at = place(pose, b.bone(), b.p());
            double floor = getY() + (last == null ? 0 : lands(clip, b.at()));
            for (Player p : near(last == null ? 8 : 34)) {
                double dx = p.getX() - at.x, dz = p.getZ() - at.z, d = Math.sqrt(dx * dx + dz * dz);
                if (d > b.round() + p.getBbWidth() / 2 || p.getY() - floor > 1.2 || floor - p.getY() > 2.5 || !struck.add(p.getUUID())) continue;
                strike(p, b.harm(), new Vec3(dx, 0, dz), b.push(), 0.35f, false, blow.heavy() && d < b.round() * 0.6);      // under a heavy blow, the middle of it fells as well
            }
        }
    }

    // ---- what the three last ones add ({@link Last}) ------------------------------------------------------------------------------------------------

    private final Last last;
    private boolean born, fresh;

    /** The stone has just opened: she comes out of it, and nobody touches her until she is whole. */
    public void borns() { born = true; }

    private void born() {
        born = false;
        fresh = true;
        wake((ServerLevel) level());
        fresh = false;
    }

    void built(BlockPos at, Player who) { if (last != null) last.built(at, who); }
    boolean awake() { return awake || TELLS && held != null; }
    Player target() { return target; }
    void chase(Player p) { target = p; }
    boolean vulnerable() { return open(); }
    void let(Wave w) { waves.add(w); }

    public int bond() { return entityData.get(BOND); }
    void bond(int who) { entityData.set(BOND, who); }
    public int hard() { return entityData.get(HARD); }
    void hard(int what) { entityData.set(HARD, what); }
    public Vec3 aim() { return new Vec3(entityData.get(AIM)); }
    void aim(Vec3 at) { entityData.set(AIM, at.toVector3f()); }
    void shift(float x, float y, float z) { entityData.set(SHIFT, new org.joml.Vector3f(x, y, z)); }

    /** The movement as it was recorded, and then what he throws goes to where they really are. */
    public void sampled(Motion.Clip c, float t, float[] out) {
        motion.sample(c, t, out);
        org.joml.Vector3f v = entityData.get(SHIFT);
        if (c != clip || v.x == 0 && v.y == 0 && v.z == 0) return;
        Last.Throw q = Last.thrown(kind.look, c.name);
        if (q == null) return;
        for (int i = 0; i < motion.bones.length; i++) {
            int o = Motion.BONES + i * 7;
            if (!Last.loose(motion.bones[i]) || out[o + 1] <= Motion.NOWHERE) continue;
            float w = q.share(out[o + 2]);
            out[o] += v.x * w;
            out[o + 1] += v.y * w;
            out[o + 2] += v.z * w;
        }
    }

    /** How much above his own ground falls what he throws, in blocks. */
    private double lands(Motion.Clip c, float t) { return Last.thrown(kind.look, c.name) == null ? 0 : entityData.get(SHIFT).y / 16; }

    /** Where this instant of the movement really happens. */
    public Vec3 spot(Motion.Event e) {
        Last.Throw q = Last.thrown(kind.look, clip.name);
        org.joml.Vector3f v = entityData.get(SHIFT);
        float w = q == null ? 0 : q.share(e.z());
        return position().add(turned(e.x() + v.x * w, e.y() + v.y * w, e.z() + v.z * w));
    }

    void returns() {
        moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, homeYaw, 0);
        setDeltaMovement(Vec3.ZERO);
        path = null;
    }

    /** Under the ground, to that place: only if there is room for him there, and not out of his own field. */
    void surfaces(Vec3 at) {
        if (Vec3.atCenterOf(home).distanceToSqr(at) > leash() * leash() || !room(at.add(0, 0.1, 0), 1.6, 5)) return;
        moveTo(at.x, at.y, at.z, getYRot(), 0);
        path = null;
    }

    /** The guard goes down, whatever he was doing. */
    void breaks() {
        posture = 0;
        chained = 0;
        if (last != null) last.rest();
        play(kind.broken());
    }

    /** What he had been preparing comes to nothing, and he has to think again. */
    void lose(int ticks) {
        play(kind.still());
        chained = 0;
        pause = ticks;
    }

    /** What he threw comes back to him. */
    void stagger(float harm, Player by) {
        invulnerableTime = 0;
        hurt(damageSources().playerAttack(by), harm);
        if (isAlive() && !clip.name.startsWith("quebra") && !turning && !changing()) { posture += getMaxHealth() * 0.05f; lose(30); }
    }

    // ---- what obeys him ----------------------------------------------------------------------------------------------------------------------------

    /** The instants of the movement that let something loose on the ground. */
    private void power(ServerLevel level, Motion.Event e) {
        waves.addAll(Wave.of(this, e));
        if (last != null) { last.event(level, e); return; }
        int turn = Math.round(e.force());
        switch (e.kind()) {
            case "roda" -> {
                if (!second() && !clip.name.equals(kind.change)) return;          // the fire only comes with the second half
                Vec3 c = position().add(turned(e.x(), 0, e.z()));
                for (int i = 0; i < 6; i++) {
                    double a = random.nextDouble() * Math.PI * 2, r = (0.6 + random.nextDouble() * 3.4) * e.force();
                    fire(c.x + Math.cos(a) * r, c.z + Math.sin(a) * r, 90);
                }
            }
            case "espinho" -> thorn(level, e);
            case "caco" -> shard(e);
            case "seca" -> {
                for (Player p : near(16)) {
                    if (Math.abs(side(p.position())) > 62 || p.distanceTo(this) > 16.5) continue;
                    pulls(p, 0.30);
                    p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 1), this);
                    p.causeFoodExhaustion(3);                                      // his thirst is catching
                }
            }
            case "suga" -> { for (Player p : near(14)) if (p.distanceTo(this) < 14) pulls(p, 0.16 + 0.12 * e.force()); }
            case "puxa" -> {                                                       // the blade comes back, and who was on its way comes along
                if (straw()) for (Player p : near(12)) if (struck.contains(p.getUUID())) pulls(p, 0.95);
            }
            case "labareda" -> {
                boolean round = clip.name.equals("redemoinho");
                for (int i = 0; i < 6; i++) {
                    double a = (random.nextDouble() * 2 - 1) * (round ? Math.PI : 1.15), r = 84 + random.nextDouble() * 44;
                    Vec3 at = position().add(turned((float) (Math.sin(a) * r), 0, (float) (Math.cos(a) * r)));
                    fire(at.x, at.z, 70);
                }
            }
            case "acende" -> {
                if (straw() && !isDeadOrDying()) for (int i = 0; i < 12; i++) {
                    double a = i * Math.PI / 6;
                    fire(getX() + Math.cos(a) * 3.2, getZ() + Math.sin(a) * 3.2, 120);
                }
            }
            case "marca" -> {
                for (Player p : near(24)) {
                    BlockPos under = p.blockPosition();
                    for (int i = 0; i < 5 && level.getBlockState(under.below()).getCollisionShape(level, under.below()).isEmpty(); i++) under = under.below();
                    marks.add(new Mark(p.getX(), p.onGround() ? p.getY() : under.getY(), p.getZ(), turn));
                    level.playSound(null, p.getX(), p.getY(), p.getZ(), Guardians.heard("borbulha"), net.minecraft.sounds.SoundSource.HOSTILE, 1.2f, 1f);
                }
            }
            case "jorro" -> {
                for (Mark m : marks) if (m.turn == turn) rise(level, m);
                marks.removeIf(m -> m.turn == turn);
            }
            case "pancada" -> {                                                    // whoever the tongue caught comes back with it, to where the other hand falls
                for (Player p : near(11)) {
                    if (!struck.contains(p.getUUID())) continue;
                    Vec3 to = position().add(turned(30, 0, 50)).subtract(p.position());
                    double d = to.horizontalDistance(), k = Math.min(d, 7) * 0.155 / Math.max(d, 0.1);
                    p.setDeltaMovement(to.x * k, 0.38, to.z * k);
                    p.hurtMarked = true;
                    if (TELLS) tell("drags " + String.format(java.util.Locale.ROOT, "%.1f", d));
                }
            }
            default -> {}
        }
    }

    /** Seconds of the breath in which the winter really comes out. */
    public static final float[] BREATH = {1.5f, 3.35f};
    public static final float[] MOUTH = {0, 64, 70}, NAPE = {0, 74, 42};

    /** Where his mouth is, and where it points, along the ground. Of a pose of his. */
    public Vec3[] mouth(float[] s) {
        Vec3 from = place(s, "head", MOUTH), way = from.subtract(place(s, "head", NAPE));
        return new Vec3[] {from, new Vec3(way.x, 0, way.z).normalize()};
    }

    /** It goes from one side to the other; behind a stone there is no wind. */
    private void breathe(ServerLevel level) {
        Vec3[] m = mouth(pose);
        for (Player p : near(13)) {
            Vec3 to = p.position().subtract(m[0].x, p.getY(), m[0].z);
            double d = to.length();
            if (d > 11.5 || p.getY() - getY() > 4 || d > 1.4 && to.normalize().dot(m[1]) < 0.90) continue;
            if (level.clip(new net.minecraft.world.level.ClipContext(m[0], p.getEyePosition(), net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this)).getType() != net.minecraft.world.phys.HitResult.Type.MISS) continue;
            chill(p, 12);
            if (p.invulnerableTime <= 10) strike(p, 0.35f, m[1], 0.35f, 0.05f, false, false);
        }
    }

    /** The cold of him stays in who he touches: the body grows heavy, and past a point it hurts by itself. Fire, or time, takes it away. */
    private static void chill(Player p, int ticks) {
        if (p.canFreeze()) p.setTicksFrozen(Math.min(p.getTicksFrozen() + ticks, p.getTicksRequiredToFreeze() + 90));
    }

    /** The ice that has just broken out of the ground here. */
    private void thorn(ServerLevel level, Motion.Event e) {
        Vec3 at = position().add(turned(e.x(), 0, e.z()));
        double r = 0.55 * e.force() + 0.45;
        for (Player p : near(20)) {
            double dx = p.getX() - at.x, dz = p.getZ() - at.z;
            if (dx * dx + dz * dz > r * r || Math.abs(p.getY() - at.y) > 2.4 || !struck.add(p.getUUID())) continue;
            strike(p, 0.8f, new Vec3(dx, 0, dz), 0.35f, 0.62f, false, false);
        }
    }

    /** Towards him, over the ground. */
    private void pulls(Player p, double force) {
        Vec3 to = position().add(turned(0, 0, 34)).subtract(p.position());
        double d = to.horizontalDistance();
        if (d < 1.2) return;
        double k = force * Math.min(1, d / 4) * (1 - 0.5 * p.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE)) / d;
        p.setDeltaMovement(p.getDeltaMovement().scale(0.6).add(to.x * k, p.onGround() ? 0.12 : 0, to.z * k));
        p.hurtMarked = true;
        if (TELLS) tell("pulls " + String.format(java.util.Locale.ROOT, "%.1f", d));
    }

    /** A jar that breaks here. */
    private void shard(Motion.Event e) {
        Vec3 at = position().add(turned(e.x(), 0, e.z()));
        for (Player p : near(18)) {
            double dx = p.getX() - at.x, dz = p.getZ() - at.z;
            if (dx * dx + dz * dz > 1.9 * 1.9 || Math.abs(p.getY() - at.y) > 2.4 || !struck.add(p.getUUID())) continue;
            strike(p, 0.75f, new Vec3(dx, 0, dz), 0.4f, 0.25f, false, false);
            p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), this);
        }
    }

    /** Out of the ground, behind whoever he was looking at: as near as the place allows, never inside a wall and never far from his own field. */
    private void sprouts(ServerLevel level) {
        if (target != null && foe(target)) {
            BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
            float back = target.getYRot() + 180;
            tries: for (int i = 0; i < 14; i++) {
                float a = (back + (i % 2 == 0 ? 1 : -1) * (i / 2) * 27 + random.nextInt(16) - 8) * Mth.DEG_TO_RAD;
                double d = 4.1 - (i > 9 ? 1 : 0), x = target.getX() - Mth.sin(a) * d, z = target.getZ() + Mth.cos(a) * d;
                if (Vec3.atCenterOf(home).distanceToSqr(x, home.getY(), z) > leash() * leash()) continue;
                for (int y = target.getBlockY() + 2; y > target.getBlockY() - 4; y--) {
                    var shape = level.getBlockState(b.set(Mth.floor(x), y - 1, Mth.floor(z))).getCollisionShape(level, b);
                    if (shape.isEmpty()) continue;
                    double top = y - 1 + shape.max(net.minecraft.core.Direction.Axis.Y);
                    AABB room = getDimensions(getPose()).makeBoundingBox(x, top + 0.05, z).deflate(0.25, 0, 0.25).setMaxY(top + 4.5);
                    if (!level.noCollision(this, room)) continue tries;
                    float yaw = (float) (Mth.atan2(target.getZ() - z, target.getX() - x) * Mth.RAD_TO_DEG) - 90;
                    moveTo(x, top, z, yaw, 0);
                    if (TELLS) tell("comes out " + String.format(java.util.Locale.ROOT, "%.1f", target.distanceTo(this)) + " from them");
                    break tries;
                }
            }
        }
        path = null;
        play("brota");
        blow = Blow.SPROUT;
    }

    private void rise(ServerLevel level, Mark m) {
        level.sendParticles(ParticleTypes.SPLASH, m.x, m.y + 0.3, m.z, 90, 0.5, 0.6, 0.5, 0.5);
        level.sendParticles(WATER, m.x, m.y + 1.6, m.z, 46, 0.4, 1.3, 0.4, 0.2);
        level.sendParticles(ParticleTypes.CLOUD, m.x, m.y + 0.2, m.z, 10, 0.6, 0.1, 0.6, 0.06);
        level.playSound(null, m.x, m.y, m.z, Guardians.heard("jorro"), net.minecraft.sounds.SoundSource.HOSTILE, 1.5f, 1f);
        for (Player p : near(28)) {
            double dx = p.getX() - m.x, dz = p.getZ() - m.z;
            if (dx * dx + dz * dz > 1.9 * 1.9 || p.getY() - m.y > 3.5 || p.getY() - m.y < -1.5) continue;
            strike(p, 1.0f, new Vec3(dx, 0, dz), 0.25f, 0.95f, false, false);
        }
    }

    void fire(double x, double z, int lasts) {
        if (fires.size() < 24) fires.add(new Fire(x, getY(), z, tickCount + lasts));
    }

    /** What he has already let loose goes on by itself, whatever he does next. */
    private void powers(ServerLevel level) {
        for (var it = waves.iterator(); it.hasNext(); ) {
            Wave w = it.next();
            if (!w.step(level)) { it.remove(); continue; }
            for (Player p : near(22)) {
                if (!p.onGround() && (w.fire || !p.isInWater()) || !w.finds(p.position()) || !w.struck.add(p.getUUID())) continue;
                strike(p, w.harm, w.way == null ? new Vec3(p.getX() - w.x, 0, p.getZ() - w.z) : w.way, 0.3f, 0.3f, false, false);
                if (w.fire) p.igniteForSeconds(4);
                else if (w.cold) chill(p, 90);
                else p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), this);
            }
        }
        for (Mark m : marks) for (int i = 0; i < 4; i++) {
            double a = (tickCount * 0.35 + i * Math.PI / 2);
            level.sendParticles(WATER, m.x + Math.cos(a) * 1.7, m.y + 0.15, m.z + Math.sin(a) * 1.7, 1, 0.05, 0.05, 0.05, 0);
            level.sendParticles(ParticleTypes.SPLASH, m.x, m.y + 0.1, m.z, 3, 0.8, 0.02, 0.8, 0.1);
        }
        fires.removeIf(f -> f.until < tickCount);
        for (Fire f : fires) {
            if ((tickCount + f.until) % 2 == 0) level.sendParticles(ParticleTypes.FLAME, f.x, f.y + 0.15, f.z, 2, 0.4, 0.08, 0.4, 0.012);
            if ((tickCount + f.until) % 10 != 0) continue;
            for (Player p : near(24)) {
                double dx = p.getX() - f.x, dz = p.getZ() - f.z;
                if (dx * dx + dz * dz > 1.2 || Math.abs(p.getY() - f.y) > 1.2 || p.fireImmune()) continue;
                p.igniteForSeconds(2);
            }
        }
    }

    private static final net.minecraft.core.particles.DustParticleOptions WATER = new net.minecraft.core.particles.DustParticleOptions(new org.joml.Vector3f(0.36f, 0.80f, 0.76f), 2.2f);

    /** Where they will be, if they keep going as they go. */
    static Vec3 ahead(Player p, float seconds) {
        Vec3 v = p.getKnownMovement();
        double k = Math.min(seconds, 0.8) * 20 * 0.6;
        return p.position().add(Mth.clamp(v.x, -0.4, 0.4) * k, 0, Mth.clamp(v.z, -0.4, 0.4) * k);
    }

    /** Eating, drinking: the moment in which a hand is not on the weapon. */
    private static boolean mends(Player p) {
        if (!p.isUsingItem()) return false;
        var how = p.getUseItem().getUseAnimation();
        return how == net.minecraft.world.item.UseAnim.EAT || how == net.minecraft.world.item.UseAnim.DRINK;
    }

    @Override public boolean killedEntity(ServerLevel level, LivingEntity who) {
        if (who instanceof Player && awake) heal(getMaxHealth() * FEEDS);          // each one who falls is one more reason not to fall himself
        focus.falls(who.getUUID());
        return super.killedEntity(level, who);
    }

    private void cut(ServerLevel level, Blow.Part part, float from, float to) {
        List<Player> who = near(last != null ? Math.max(14, blow.far() + 4) : blow.far() > 12 ? 16 : 10);
        if (who.isEmpty()) return;
        float[] s = new float[motion.width];
        int steps = 6;
        Vec3 last = null;
        for (int i = 0; i <= steps; i++) {
            float t = from + (to - from) * i / steps;
            if (t < part.from() || t > part.to()) continue;
            sampled(clip, t, s);
            Vec3 a = place(s, part.bone(), part.a()), b = place(s, part.other(), part.b()), mid = a.add(b).scale(0.5);
            for (Player p : who) {
                if (struck.contains(p.getUUID())) continue;
                AABB box = p.getBoundingBox().inflate(part.thick());
                if (!box.contains(a) && !box.contains(b) && box.clip(a, b).isEmpty()) continue;
                struck.add(p.getUUID());
                Vec3 out = p.position().subtract(position());
                Vec3 along = last == null ? out : mid.subtract(last);
                strike(p, part.harm(), out.normalize().scale(0.6).add(along.lengthSqr() > 1e-5 ? along.normalize().scale(0.4) : Vec3.ZERO), part.push(), part.lift(), part.breaks(), part.heavy());
            }
            last = mid;
        }
    }

    void strike(Player p, float harm, Vec3 way, float push, float lift, boolean breaks, boolean heavy) {
        boolean guard = p.isBlocking(), down = Felled.isDown(p);
        if (down) harm *= Felled.MERCY;
        float had = p.getHealth();
        boolean hurt = p.hurt(damageSources().mobAttack(this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * harm);
        if (TELLS) tell("hits " + p.getScoreboardName() + " " + clip.name + " share " + harm + " life " + had + " -> " + p.getHealth() + (guard ? " guarded" : ""));
        if (hurt) {
            landed.merge(p.getUUID() + clip.name, 1, Integer::sum);
            focus.hurts(p.getUUID(), Math.max(0, had - p.getHealth()) / p.getMaxHealth());
            anger = Math.min(1, anger + 0.03f);
        }
        if (guard && !hurt) {
            if (breaks) p.disableShield();
            push *= 0.5f;
            lift = 0;
        } else if (!hurt) return;
        if (crowned() && hurt) chill(p, heavy ? 90 : 55);
        if (hurt && (kind == Kind.EMBER || kind == Kind.BARE)) p.igniteForSeconds(heavy ? 4 : 2);
        if (straw() && hurt) {
            if (clip.name.equals("corvos")) p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 35, 0), this);      // they go for the eyes
            else if (second()) p.igniteForSeconds(3);
        }
        Vec3 flat = new Vec3(way.x, 0, way.z);
        if (flat.lengthSqr() > 1e-6) flat = flat.normalize().scale(push * (1 - p.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE)));
        if (down) return;                                                         // who is already rolling is not thrown about
        if (heavy && hurt && Felled.fell(p, position().add(0, 1, 0), new Vec3(flat.x * 0.8, 0.48, flat.z * 0.8), harm > 1.3f ? 1.55f : 1.3f)) {
            if (TELLS) tell("fells " + clip.name);
            return;
        }
        p.setDeltaMovement(p.getDeltaMovement().scale(0.3).add(flat.x, p.onGround() ? lift : lift * 0.4, flat.z));
        p.hurtMarked = true;
    }

    private void tell(String what) { com.mojang.logging.LogUtils.getLogger().info("GUARDIAN {} {} {}", kind.look, String.format(java.util.Locale.ROOT, "%.2f", tickCount / 20f), what); }

    List<Player> near(double far) {
        return level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(far, 6, far), this::foe);
    }

    boolean foe(Player p) { return p.isAlive() && !p.isCreative() && !p.isSpectator() && level() == p.level(); }

    /** What is cutting the air at this instant: between two points of a bone, and while it does. For who draws it. */
    public record Swing(String bone, float[] a, float[] b, float from, float to) {}

    public Swing swing(float t) {
        Blow b = clip.name.equals("brota") ? Blow.SPROUT : null;
        for (Blow q : kind.all) if (q.clip().equals(clip.name)) b = q;
        if (b != null) for (Blow.Part p : b.parts()) if (t > p.from() && t < p.to() + 0.13f && p.bone().equals(p.other()) && !p.bone().equals("litter") && !p.bone().equals("chest") && !p.bone().equals("hips") && !p.bone().startsWith("voo") && !p.bone().startsWith("roda") && !p.bone().equals("base"))
            return new Swing(p.bone(), p.a(), p.b(), p.from(), p.to());
        return null;
    }

    /** A point of his body, in the world. What the movement already walked is in his position. */
    Vec3 place(float[] s, String bone, float[] at) {
        float[] p = motion.point(s, motion.bone(bone), at[0], at[1], at[2]);
        return position().add(turned(p[0], p[1], p[2]));
    }

    /** From his own px (left, up, forward) to blocks of the world. */
    public Vec3 turned(float x, float y, float z) {
        float r = getYRot() * Mth.DEG_TO_RAD, s = Mth.sin(r), c = Mth.cos(r);
        return new Vec3((x * c - z * s) / 16, y / 16, (x * s + z * c) / 16);
    }

    // ---- whom, where, when ------------------------------------------------------------------------------------------------------------------------

    /** 0 calm, 1 beside himself: what was taken from him, the blows that landed, the time spent close to him. Away from them it goes down, slowly; past the half of his life never all the way. */
    private float anger;
    private static final float ANGERS = 2.5f;                                     // 40% of his life taken leaves him beside himself

    /** How far from his place he goes after somebody. */
    private double leash() { return Mth.lerp(anger, LEASH, FURTHEST); }

    /** He lets go of who is too far from his place, but never of who is still within reach of his iron (what goes far does not count). */
    private boolean followed(Player p) {
        if (awake && Math.hypot(p.getX() - getX(), p.getZ() - getZ()) <= arm() && Math.abs(p.getY() - getY()) < 9) return true;
        double far = awake ? leash() : LEASH;
        return p.distanceToSqr(Vec3.atCenterOf(home)) <= far * far;
    }

    private double arm() {
        float most = 0;
        for (Blow b : kind.blows) if (!b.reaches() && !b.parts().isEmpty()) most = Math.max(most, b.far());
        return most + 1;
    }

    private void look(ServerLevel level) {
        if (target != null && (!foe(target) || !followed(target))) target = null;
        if (tickCount % 10 == 0 || target == null && tickCount % 4 == 0) {
            Player best = null;
            double least = Double.MAX_VALUE;
            for (Player p : level.players()) {
                if (!foe(p) || !followed(p)) continue;
                double d = p.distanceTo(this);
                if (!awake && (d > SEES || Math.abs(p.getY() - getY()) > 12 || d > 8 && !hasLineOfSight(p))) continue;
                if (awake && d > KNOWS) continue;
                if (awake) d = -wants(p) * (p == target ? 1.25f : 1);              // he does not change his mind for little
                if (d < least) { least = d; best = p; }
            }
            if (TELLS && best != target && best != null && target != null) tell(String.format(java.util.Locale.ROOT, "turns to %s (%.2f) from %s (%.2f)", best.getScoreboardName(), wants(best), target.getScoreboardName(), wants(target)));
            if (blow == null || target == null) target = best;                     // a blow already drawn goes to whom it was meant for
            if (tickCount % 10 == 0) {
                for (Player p : level.players()) if (!p.isAlive()) focus.falls(p.getUUID()); else if (mends(p) && p.distanceToSqr(this) < KNOWS * KNOWS) focus.mends(p.getUUID());
                focus.fades();
            }
            archers.replaceAll((k, v) -> v * 0.93f);
        }
        alone = target == null ? alone + 1 : 0;
        anger = Mth.clamp(anger + (target == null ? -0.002f : target.distanceToSqr(this) < 12 * 12 ? 0.0003f : -0.0005f), second() ? 0.35f + 0.35f * fury() : 0, 1);
        int id = target == null ? 0 : target.getId();
        if (entityData.get(GAZE) != id) entityData.set(GAZE, id);
        if (awake && tickCount % 20 == 0) {
            for (ServerPlayer p : level.players()) {
                if (p.distanceToSqr(this) < KNOWS * KNOWS) shows(p);
                else hides(p);
            }
        }
    }

    private float wants(Player p) {
        double d = Math.hypot(p.getX() - getX(), p.getZ() - getZ());
        boolean hard = p.getY() - getY() > LEVEL || p == target && unseen > 40 || d > 4 && !hasLineOfSight(p);
        return focus.wants(p.getUUID(), d - arm(), mends(p), Felled.isDown(p), hard) * (last == null ? 1 : last.drawn(p));
    }

    private void wake(ServerLevel level) {
        awake = true;
        if (getHealth() >= getMaxHealth()) {                                       // he rises as strong as the world that wakes him
            int era = Mth.clamp(dev.porting.balance.tier.Tiers.current(level.getServer()), 1, 8) - 1;
            getAttribute(Attributes.MAX_HEALTH).setBaseValue(LIFE[era] * kind.life());
            getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(HIT[era]);
            setHealth(getMaxHealth());
        }
        if (getHealth() >= getMaxHealth()) turning = false;
        posture = 0;
        breaks = 1;
        rested.clear();
        landed.clear();
        archers.clear();
        focus.clear();
        chained = 0;
        bar.setVisible(true);
        for (ServerPlayer p : level.players()) if (p.distanceToSqr(this) < KNOWS * KNOWS) shows(p);
        play(fresh ? "desperta" : second() ? kind.still() : "desafio");           // who has already become something else does not present himself again
    }

    private void shows(ServerPlayer p) {
        bar.addPlayer(p);
    }

    private void hides(ServerPlayer p) {
        bar.removePlayer(p);
    }

    private void sleep() {
        awake = false;
        if (last != null) last.rest();
        bar.setVisible(false);
        bar.removeAllPlayers();
        anger = 0;
        focus.clear();
    }

    private void goHome(ServerLevel level) {
        Vec3 to = Vec3.atBottomCenterOf(home);
        double d = Math.hypot(to.x - getX(), to.z - getZ());
        if (alone > 200 && awake) sleep();
        if (alone > 100) {
            heal(getMaxHealth() * 0.002f);
            if (!falls && !afoot()) steed = Math.min(1, steed + 0.002f);
        }
        if (!awake && last != null && kind != kind.first() && getHealth() >= getMaxHealth()) {       // and he is again what he was before they came
            level.sendParticles(ParticleTypes.LARGE_SMOKE, getX(), getY() + 3, getZ(), 160, 2, 2.5, 2, 0.02);
            entityData.set(SECOND, false);
            become(kind.first());
            bar.setColor(kind.color);
            entityData.set(STAGE, 0);
            play(kind.still());
            return;
        }
        if (!awake && crawls() && getHealth() >= getMaxHealth()) {                // those who carried him carry him again
            level.sendParticles(ParticleTypes.POOF, getX(), getY() + 1, getZ(), 120, 1.6, 1, 2.2, 0.02);
            entityData.set(SECOND, false);
            become(Kind.KING);
            bar.setColor(kind.color);
            entityData.set(STAGE, 0);
            play(kind.still());
            return;
        }
        if (!awake && afoot() && getHealth() >= getMaxHealth()) {                  // he waits again, and what carries him waits with him
            level.sendParticles(ParticleTypes.LARGE_SMOKE, getX(), getY() + 1.4, getZ(), 90, 0.9, 0.9, 0.9, 0.02);
            steed = 1;
            become(Kind.KNIGHT);
            entityData.set(STAGE, 0);
            play("vigilia");
            return;
        }
        if (!awake && getHealth() >= getMaxHealth() && second()) {
            entityData.set(SECOND, false);
            bar.setColor(kind.color);
        }
        if (alone < 40) { loop(kind.still()); return; }
        if (d < 1.2) {
            if (Math.abs(Mth.wrapDegrees(homeYaw - getYRot())) > 4) {
                setYRot(Mth.approachDegrees(getYRot(), homeYaw, kind.turn));
                loop(kind.walks());
            } else loop(kind.still());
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
        if (pause > 2 && chained == 0) for (Player p : near(18)) if (mends(p)) pause = 2;    // who stops to mend calls him
        if (pause > 2 && chained == 0 && quick()) {                                // who hits and steps back out of his reach is followed
            Vec3 v = target.getKnownMovement();
            double away = d < 0.1 ? 0 : (v.x * (target.getX() - getX()) + v.z * (target.getZ() - getZ())) / d;
            if (away > 0.10 && d > 2.6 && d < 8 && tickCount - lastHurt < 16) answer(true);
        }
        if (pause == 1 && !eager) answers = 0;                                    // a rest nobody cut short: he starts counting again
        if (pause == 0 && choose()) return;
        if (perched(level, d)) return;
        float side = side(target.position());
        unseen = d > kind.stop + 1 && blocked > 30 ? unseen + 1 : Math.max(0, unseen - 2);
        if (unseen > 160 + 240 * anger) {                                                       // nobody he can reach: he does not stay there to be shot at
            unseen = 0;
            target = null;
            alone = 100;
            return;
        }
        if (d > kind.stop) {
            boolean ride = (tickCount > around ? Math.abs(side) < 50 : path != null && tickCount > bumped + 14)
                    && (last != null ? clip.name.equals(kind.runs()) ? d > kind.stop + 1.6 : d > kind.stop + 3.4 - fury() : kind == Kind.RINGER ? clip.name.equals(kind.runs()) ? d > 4.4 : d > 6.2 - fury() : straw() ? clip.name.equals(kind.runs()) ? d > 5.4 : d > 7.5 - 1.5f * fury() : kind == Kind.KING ? clip.name.equals(kind.runs()) ? d > 7 : d > 9.5
                    : crawls() ? clip.name.equals(kind.runs()) ? d > 4.6 : d > 6.5 - 1.5f * fury() : crowned() ? clip.name.equals("galope") ? d > 5.6 : d > 7.5 - 1.2f * fury() : afoot() ? clip.name.equals("galope") ? d > 3.6 : d > 5.5 - fury() : clip.name.equals("galope") ? d > 4.8 : d > (second() ? 7 - 1.5f * fury() : 8));
            walk(target.position(), ride);
        } else if (Math.abs(side) > 16) {
            face(target.position(), 0, kind.turn);
            loop(kind.walks());
        } else {
            face(target.position(), 0, kind.turn * 0.5f);
            loop(kind.still());
        }
    }

    private boolean quick() {
        for (Blow b : kind.blows) if (b.quick()) return true;
        return false;
    }

    /** The rest ends here: whoever was making use of it gets one of the short ones. Never more than twice in a row, so that there is always an opening to wait for. */
    private void answer(boolean leaving) {
        if (answers >= ANSWERS || eager) return;
        answers++;
        pause = 1;
        eager = true;
        left = leaving;
        if (TELLS) tell("answers " + (leaving ? "who steps back" : "who stays") + " " + answers);
    }

    private void loop(String name) { if (!clip.name.equals(name)) play(name); }

    /** First whom, then with what: who is opening him up, who he believes is about to fall, who mends; and whoever goes behind his back finds the blow that is for there. */
    private boolean choose() {
        List<Blow> can = new ArrayList<>();
        List<Player> whom = new ArrayList<>();
        List<Float> how = new ArrayList<>();
        List<Player> there = near(last == null ? 21 : 32);
        boolean many = there.size() > 1;
        for (Player p : there) {
            double up = p.getY() - getY();
            if (Math.abs(up) > (last == null ? 9 : Last.TALL)) continue;
            boolean off = Math.abs(up) > LEVEL;                                   // not on his own ground: only what really gets there
            double d = Math.hypot(p.getX() - getX(), p.getZ() - getZ());
            float side = side(p.position());
            for (Blow b : second() || up > LEVEL ? kind.all : kind.blows) {
                boolean leap = Blow.air(kind.look, b.clip()) != null;
                if (!second() && !leap && !b.wells() && !kind.blows.contains(b)) continue;      // in the first half only what goes after who climbed
                if (!b.fits(d, side, many && p == target ? Math.min(100, b.aims() * 10 * kind.turnBlow) : 0) || !ready(b, up)) continue;
                if (b.tears() && up <= LEVEL) continue;
                if (off && (leap ? up > HIGHEST || up < -4 : !(last != null && Last.climbs(kind.look, b.clip())) && !Reach.finds(kind.look, motion, b, d, up))) continue;
                if (b.near() > 4 && !hasLineOfSight(p) && !(last != null && Last.blind(b.clip()))) continue;
                if (b.clip().equals("corvos") && second()) continue;              // they fled the fire
                if ((b.clip().equals("investida") || b.clip().equals("salto") || b.clip().equals("tombo") || b.clip().equals("machado") && b.step() != null || b.clip().equals("bote") || b.clip().equals("redemoinho") || b.clip().equals("empurra") || b.clip().equals("bigorna")) && !(off && leap ? over(position(), p, b) : clear(p))) continue;
                can.add(b);
                whom.add(p);
                how.add(weight(b, p));
            }
        }
        if (can.isEmpty()) { eager = false; return false; }
        Player one = whom.getFirst();
        if (many) {
            Map<Player, Float> want = new java.util.LinkedHashMap<>();
            for (Player p : whom) want.computeIfAbsent(p, q -> { float w = wants(q); return w * w; });
            if (target != null && !want.containsKey(target) && turnsTo < 14 && Math.abs(side(target.position())) > 30 && Math.hypot(target.getX() - getX(), target.getZ() - getZ()) < arm()) {
                float w = wants(target), most = 0;
                for (float v : want.values()) most = Math.max(most, v);
                if (w * w > 2.2f * most) { turnsTo++; return false; }              // the one who matters is behind him: he turns instead of hitting whoever is at hand
            }
            float all = 0;
            for (float v : want.values()) all += v;
            all *= random.nextFloat();
            for (var e : want.entrySet()) { one = e.getKey(); if ((all -= e.getValue()) < 0) break; }
        }
        float sum = 0;
        for (int i = can.size() - 1; i >= 0; i--) {
            if (whom.get(i) == one) { sum += how.get(i); continue; }
            can.remove(i);
            whom.remove(i);
            how.remove(i);
        }
        float at = random.nextFloat() * sum;
        for (int i = 0; i < can.size(); i++) {
            Blow b = can.get(i);
            if ((at -= how.get(i)) >= 0 && i < can.size() - 1) continue;
            target = whom.get(i);
            play(b.clip(), !kind.holds.containsKey(b.clip()) || eager || second() && random.nextBoolean() ? 0 : timing());
            eager = left = false;
            vantage = null;
            lastTry = tickCount;
            blow = b;
            turnsTo = 0;
            focus.strikes(target.getUUID());
            rested.put(b.clip(), tickCount + (int) (clip.length * 20) + Math.round(b.rest() * (1 - 0.4f * fury())));
            lastBlow = b.clip();
            chained++;
            chains = chained < (second() ? 4 + Math.round(2 * fury()) : 3) && random.nextFloat() < (second() ? 0.62f + 0.22f * fury() : quick() ? 0.50f : 0.40f);
            return true;
        }
        return false;
    }

    /** Rested enough to be repeated. Whoever climbs to be safe is leapt at twice as often. */
    private boolean ready(Blow b, double up) {
        int until = rested.getOrDefault(b.clip(), 0);
        return until <= tickCount || up > LEVEL && Blow.air(kind.look, b.clip()) != null && until - b.rest() * 0.6f <= tickCount;
    }

    /** The same blow does not always fall at the same instant: whoever moves by heart is caught. In ticks. */
    private int timing() {
        float r = random.nextFloat();
        return r < 0.38f ? 4 + random.nextInt(7) : r < 0.55f ? -2 : 0;
    }

    /** What he knows of each of them: who mends, who hides behind a shield, who shoots from far, and what has already worked. */
    private float weight(Blow b, Player p) {
        float w = b.weight();
        if ((b.clip().equals("giro") || b.clip().equals("varrida") || b.clip().equals("nevasca") || b.clip().equals("roda") || b.clip().equals("sorve")) && near(7).size() > 1) w *= 2;
        if (eager) w *= left ? b.chases() ? 6 : b.quick() ? 2 : 0.2f : b.quick() || b.clip().equals("escudada") ? 5 : 0.3f;
        if (b.clip().equals(lastBlow)) w *= 0.35f;
        if (mends(p)) w *= b.reaches() ? 4 : 2;
        if (p.isBlocking()) w *= b.breaks() ? 3.5f : 0.4f;
        if (b.reaches() && archers.getOrDefault(p.getUUID(), 0f) > 1) w *= 2.5f;
        if (second() && !kind.blows.contains(b)) w *= 1.4f;
        if (last != null) w *= last.taste(b, p, near(24).size());
        return w * (1 + 0.25f * Math.min(4, landed.getOrDefault(p.getUUID() + b.clip(), 0)));
    }

    // ---- who climbed -------------------------------------------------------------------------------------------------------------------------------

    static final double LEVEL = 1.2, HIGHEST = 8;                                 // up to here they stand on his own ground; the highest he leaps, in blocks
    private int perched, lastTry, vantageAt = -99;                                // ticks they have been up there; the last blow; when he last looked for a place
    private Vec3 vantage;                                                         // from where he is going to leap
    private boolean leaps;
    private double leapFrom, leapUp;

    /** They stand where the iron does not get to: he takes distance, to higher ground if there is any, and from there he leaps. */
    private boolean perched(ServerLevel level, double d) {
        double up = target.getY() - getY();
        perched = up > LEVEL ? Math.min(perched + 1, 400) : Math.max(0, perched - 4);
        if (perched == 0) { vantage = null; lastTry = tickCount; return false; }
        if (perched < 12) return false;
        if (perched > 200 && tickCount - lastTry > 240 + 160 * anger) {                         // nothing of his gets there: he does not stay to be shot at
            perched = 0;
            vantage = null;
            target = null;
            alone = 100;
            return true;
        }
        Blow leap = null;
        for (Blow b : kind.all) if (Blow.air(kind.look, b.clip()) != null) leap = b;
        if (leap == null || rested.getOrDefault(leap.clip(), 0) - leap.rest() * 0.6f > tickCount + 50) return stands(d, up);     // until then, what he has at hand
        if (tickCount - vantageAt > 50) {
            vantageAt = tickCount;
            vantage = vantage(level, target, leap);
            if (TELLS) tell(vantage == null ? "finds no place to leap from" : String.format(java.util.Locale.ROOT, "leaps from %.1f away, %.1f up", vantage.subtract(target.position()).horizontalDistance(), vantage.y - getY()));
        }
        if (vantage == null) return false;
        if (vantage.subtract(position()).horizontalDistance() > 1.7) walk(vantage, true);
        else {
            face(target.position(), 0, kind.turn * 1.5f);
            loop(Math.abs(side(target.position())) > 16 ? kind.walks() : kind.still());
        }
        return true;
    }

    private boolean serves(double r, double up) {
        for (Blow b : second() ? kind.all : kind.blows)
            if (Math.abs(b.side()) < 60 && !b.parts().isEmpty() && r >= b.near() && r <= b.far() && Blow.air(kind.look, b.clip()) == null && Reach.finds(kind.look, motion, b, r, up)) return true;
        return false;
    }

    /** Who does not leap looks for the distance from which something of his gets up there. */
    private boolean stands(double d, double up) {
        if (serves(d, up)) return false;
        double best = Double.NaN;
        for (double r = 1; r <= 10; r += 0.5) if ((Double.isNaN(best) || Math.abs(r - d) < Math.abs(best - d)) && serves(r, up)) best = r;
        if (Double.isNaN(best)) return false;
        best += best > d ? 0.4 : -0.4;
        Vec3 out = position().subtract(target.position()).multiply(1, 0, 1);
        if (out.lengthSqr() < 0.01) return false;
        Vec3 to = target.position().add(out.normalize().scale(best));
        if (best > d) to = new Vec3(to.x, getY(), to.z);
        if (!room(to.add(0, getY() - to.y + 0.1, 0), 1.2, 2)) return false;
        walk(new Vec3(to.x, getY(), to.z), false);
        return true;
    }

    /** A place around them with room to stand and air to leap through: near him, and the higher the better. */
    private Vec3 vantage(ServerLevel level, Player p, Blow leap) {
        record Spot(Vec3 at, double cost) {}
        List<Spot> found = new ArrayList<>();
        double own = Mth.atan2(getZ() - p.getZ(), getX() - p.getX());
        BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
        for (int i = 0; i < 16; i++) for (float r = leap.near() + 1.2f; r < Math.min(leap.far() - 1, 15); r += 2.6f) {
            double a = own + (i % 2 == 0 ? 1 : -1) * ((i + 1) / 2) * Math.PI / 8, x = p.getX() + Math.cos(a) * r, z = p.getZ() + Math.sin(a) * r;
            if (Vec3.atCenterOf(home).distanceToSqr(x, home.getY(), z) > (leash() - 3) * (leash() - 3)) continue;
            int top = Mth.floor(Math.max(p.getY(), getY())) + 3, low = Mth.floor(getY()) - 4;
            for (int y = top; y > low; y--) {
                BlockState st = level.getBlockState(b.set(Mth.floor(x), y - 1, Mth.floor(z)));
                var shape = st.getCollisionShape(level, b);
                if (shape.isEmpty() || loose(st)) continue;
                Vec3 at = new Vec3(x, y - 1 + shape.max(net.minecraft.core.Direction.Axis.Y), z);
                if (p.getY() - at.y <= HIGHEST && room(at.add(0, 0.1, 0), 1.4, 3) && over(at, p, leap))
                    found.add(new Spot(at, at.subtract(position()).horizontalDistance() - 1.3 * Math.max(0, at.y - getY())));
                break;
            }
        }
        found.sort(java.util.Comparator.comparingDouble(Spot::cost));
        for (int i = 0; i < Math.min(4, found.size()); i++) {
            Vec3 at = found.get(i).at;
            if (at.subtract(position()).horizontalDistance() < 2) return at;
            var way = getNavigation().createPath(BlockPos.containing(at), 1);
            if (way != null && way.canReach()) return at;
        }
        return null;
    }

    /** Through the air, from there to them: nothing of stone on the way. */
    private boolean over(Vec3 from, Player p, Blow leap) {
        Vec3 to = p.position().subtract(from);
        double d = to.horizontalDistance(), land = Math.max(0, d - leap.step().reach());
        for (int i = 1; i <= 7; i++) {
            double u = i / 7.0, k = d < 0.1 ? 0 : land * u / d;
            if (!room(new Vec3(from.x + to.x * k, from.y + to.y * climbs(u) + 0.25, from.z + to.z * k), 1.3, 2.7 + 2.5 * 4 * u * (1 - u))) return false;
        }
        return true;
    }

    /** How much of the height he already has at this share of the leap: early, so that he clears the edge. */
    private static double climbs(double u) { return Mth.smoothstep(Mth.clamp(u / 0.6, 0, 1)); }

    private boolean room(Vec3 at, double wide, double tall) {
        for (BlockPos b : BlockPos.betweenClosed(BlockPos.containing(at.x - wide / 2, at.y, at.z - wide / 2), BlockPos.containing(at.x + wide / 2, at.y + tall, at.z + wide / 2))) {
            BlockState st = level().getBlockState(b);
            if (!st.getCollisionShape(level(), b).isEmpty() && !loose(st)) return false;
        }
        return true;
    }

    /** Leaves that grew by themselves do not stop him, as they do not stop a ravager. The ones somebody placed stay. */
    private static boolean loose(BlockState st) {
        return st.is(net.minecraft.tags.BlockTags.LEAVES) && !(st.hasProperty(net.minecraft.world.level.block.LeavesBlock.PERSISTENT) && st.getValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT));
    }

    private void breaksLeaves() {
        if (!awake || !leaps && blocked < 3 || !net.neoforged.neoforge.event.EventHooks.canEntityGrief(level(), this)) return;
        AABB box = getBoundingBox().inflate(0.5, 0, 0.5);
        for (BlockPos b : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY + 0.1, box.minZ), BlockPos.containing(box.maxX, box.maxY, box.maxZ)))
            if (loose(level().getBlockState(b))) level().destroyBlock(b.immutable(), true, this);
    }

    /** In the air he goes up (or down) to where they are, and stays there until the iron has fallen. NaN: the ground holds him, as always. */
    private double lifts() {
        float[] air = blow == null ? null : Blow.air(kind.look, blow.clip());
        float t = time(0);
        if (air == null || t < air[0]) return Double.NaN;
        if (!leaps) {
            leaps = true;
            leapFrom = getY();
            double up = target == null ? 0 : target.getY() - getY();
            leapUp = Math.abs(up) > LEVEL ? Mth.clamp(up, -4, HIGHEST) : 0;
            if (TELLS && leapUp != 0) tell(String.format(java.util.Locale.ROOT, "leaps %.1f up", leapUp));
        }
        float end = air[1];
        for (Blow.Part p : blow.parts()) end = Math.max(end, p.to() + 0.05f);
        if (leapUp == 0 || t > end) return Double.NaN;
        return Mth.clamp(leapFrom + leapUp * climbs((t - air[0]) / (air[1] - air[0])) - getY(), -1.5, 1.5);
    }

    @Override public boolean causeFallDamage(float far, float by, DamageSource source) { return false; }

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
    float side(Vec3 to) {
        return Mth.wrapDegrees((float) (Mth.atan2(to.z - getZ(), to.x - getX()) * Mth.RAD_TO_DEG) - 90 - getYRot());
    }

    private void face(Vec3 to, float side, float most) {
        setYRot(getYRot() + Mth.clamp(Mth.wrapDegrees(side(to) - side), -most, most));
    }

    private int around = -1, bumped = -99, lean = 1;                                            // until when he goes around what stopped him, and to which side

    private void walk(Vec3 to, boolean ride) {
        Vec3 next = to;
        if (blocked > 3) bumped = tickCount;
        if (blocked > 8) {
            if (tickCount > around + 20) lean = -lean;
            around = tickCount + 30;
        }
        if (tickCount <= around || path != null) {                                       // something in the way: he goes around as the animals of this world do
            if (tickCount - pathAt > (path == null ? 10 : 30)) {
                path = getNavigation().createPath(BlockPos.containing(to), 1);
                pathAt = tickCount;
                if (TELLS) tell(path == null ? "finds no way" : "goes around, " + path.getNodeCount() + " steps, there " + path.canReach());
                if (blocked == 0 && clearStraight(to)) path = null;
            }
            while (path != null && !path.isDone() && path.getNextEntityPos(this).subtract(position()).horizontalDistance() < 1.6) path.advance();
            if (path != null && path.isDone()) path = null;
            if (path != null) next = path.getNextEntityPos(this);
            else if (tickCount <= around) {                                       // no way is known: along the thing, to one side and the next time to the other
                Vec3 v = to.subtract(position());
                double a = Math.toRadians(80 * lean);
                next = position().add(v.x * Math.cos(a) - v.z * Math.sin(a), 0, v.x * Math.sin(a) + v.z * Math.cos(a));
            }
        }
        face(next, 0, ride ? kind.turn * 1.5f : kind.turn);
        float off = Math.abs(side(next));
        loop(ride ? kind.runs() : kind.walks());
        float speed = clip.floor / 16 / 20 * (ride ? kind.swift() : kind.pace) * (second() ? 1.12f + 0.16f * fury() : 1) * Mth.clamp(1.3f - off / 70, 0.1f, 1);
        float ease = Mth.clamp(time(0) / (ride ? 0.8f : 0.4f), 0.2f, 1);
        wish = turned(0, 0, 16 * speed * ease);
    }

    /** What slept in the stone has no feet: she keeps to the height of the ground where there is any, over the edge she stays where she was, and what stops her she passes over. */
    private double floats() {
        double up = lifts();
        if (last == null || !kind.look.equals("pedra") || isDeadOrDying()) return up;
        double want = Double.NaN;
        BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
        for (int y = Mth.floor(getY() + 1.5); y > getY() - 7 && Double.isNaN(want); y--) {
            var shape = level().getBlockState(b.set(getBlockX(), y, getBlockZ())).getCollisionShape(level(), b);
            if (!shape.isEmpty()) want = y + shape.max(net.minecraft.core.Direction.Axis.Y);
        }
        if (Double.isNaN(want)) want = target == null ? home.getY() : Mth.clamp(target.getY(), home.getY() - 6, home.getY() + 10);
        if (blocked > 4) want = getY() + 1;
        return onGround() && want <= getY() + 0.01 ? Double.NaN : Mth.clamp((want - getY()) * 0.2, -0.35, 0.28);
    }

    private boolean clearStraight(Vec3 to) {
        return level().clip(new net.minecraft.world.level.ClipContext(position().add(0, 1.2, 0), to.add(0, 1.2, 0), net.minecraft.world.level.ClipContext.Block.COLLIDER,
                net.minecraft.world.level.ClipContext.Fluid.NONE, this)).getType() == net.minecraft.world.phys.HitResult.Type.MISS;
    }

    @Override public void travel(Vec3 ignored) {
        if (level().isClientSide) return;
        double up = floats(), fall = !Double.isNaN(up) ? up : onGround() ? -0.08 : Math.max(-2, getDeltaMovement().y - 0.08);
        breaksLeaves();
        Vec3 from = position();
        setDeltaMovement(wish.x, fall, wish.z);
        move(MoverType.SELF, getDeltaMovement());
        double went = position().subtract(from).horizontalDistance(), meant = wish.horizontalDistance();
        blocked = meant > 0.006 && went < meant * 0.35 ? Math.min(blocked + 1, 60) : Math.max(0, blocked - 1);
        setDeltaMovement(0, onGround() || !Double.isNaN(up) ? 0 : fall, 0);
    }

    // ---- what reaches him --------------------------------------------------------------------------------------------------------------------------

    private boolean dismounts() { return clip.name.equals("desmonta"); }

    /** He fell with the bell towards them: until he is up, his face is on the other side. */
    private boolean away() { return clip.name.equals("tombo") && time(0) > 1.35f && time(0) < 4.25f; }

    /** From one of his bodies to the next, fall from the saddle included: until the movement ends nothing wounds him. */
    public boolean changing() { return clip != null && (clip.name.equals(kind.change) || dismounts()); }
    private int lastDull;

    /** The guard is down: kneeling, open to every blow. */
    private boolean open() { return clip.name.startsWith("quebra") && time(0) >= clip.openFrom && time(0) <= clip.openTo; }

    @Override public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide || isDeadOrDying()) return false;
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            whole = true;
            boolean done = super.hurt(source, amount);
            whole = false;
            return done;
        }
        if (source.is(DamageTypeTags.IS_FALL) || source.is(DamageTypeTags.IS_DROWNING) || source.is(net.minecraft.world.damagesource.DamageTypes.IN_WALL)
                || source.is(net.minecraft.world.damagesource.DamageTypes.CACTUS) || source.is(net.minecraft.world.damagesource.DamageTypes.SWEET_BERRY_BUSH)) return false;
        if (buried() || entityData.get(RISES) != 0 && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        boolean rings = false;
        if (clip.name.equals("desperta")) return false;
        if (changing()) {                                                             // nothing reaches him until he has finished becoming what he becomes
            if (source.getEntity() instanceof Player && tickCount - lastDull >= 8) {
                lastDull = tickCount;
                playSound(SoundEvents.SHIELD_BLOCK, 0.9f, 0.55f + random.nextFloat() * 0.1f);
            }
            return false;
        }
        if (last != null) amount *= last.lets(source, through);
        if (open()) amount *= OPEN;
        else if (kind == Kind.RINGER && source.getSourcePosition() != null && (away() ? Math.abs(side(source.getSourcePosition())) < 62 : Math.abs(side(source.getSourcePosition())) > 118) && !source.is(DamageTypeTags.BYPASSES_ARMOR)) {
            amount *= BELL;
            rings = true;
        }
        float had = getHealth();
        onHorse = kind == Kind.KNIGHT && !falls && !dismounts() && finds(source);
        if (!super.hurt(source, amount)) { onHorse = false; return false; }
        float took = had - getHealth();
        if (last != null) last.took(source, took);
        if (source.getEntity() instanceof Player) anger = Math.min(1, anger + took / getMaxHealth() * ANGERS);
        if (onHorse) {
            steed -= took / (getMaxHealth() * STEED);
            if (steed <= 0 && !isDeadOrDying()) falls = true;
            if (TELLS) tell(String.format(java.util.Locale.ROOT, "horse %.2f", steed));
            onHorse = false;
        }
        if (TELLS) tell("takes " + took + (rings ? " on the bell" : "") + (open() ? " open" : "") + " left " + getHealth());
        lastHurt = tickCount;
        if (rings) playSound(Guardians.BELL_DULL.get(), 1.4f, 0.95f + random.nextFloat() * 0.1f);
        if (source.getEntity() instanceof Player p && foe(p)) {
            focus.takes(p.getUUID(), took);
            if (!source.isDirect()) archers.merge(p.getUUID(), 1f, Float::sum);
            alone = 0;
            if (source.isDirect() && pause > 2 && chained == 0 && clip.loop && quick() && --patience <= 0) answer(false);
            if (target == null && followed(p)) target = p;
        }
        if (isDeadOrDying() || held != null) return true;
        if ((!second() || kind == Kind.EMBER) && getHealth() <= getMaxHealth() * kind.gives()) turning = true;
        if (!falls && !dismounts() && !clip.name.startsWith("quebra") && !clip.name.equals("desafio") && !clip.name.equals(kind.change)) {
            posture += took;
            if (posture >= getMaxHealth() * POSTURE * breaks) {
                posture = 0;
                breaks *= POSTURE_GROWS;
                if (last != null) last.rest();
                play(kind.broken());
            }
        }
        return true;
    }

    /** While the horse falls he does not: that is the only moment in which his life stops at the last drop. */
    @Override public void setHealth(float h) {
        if (kind != null && !whole && !level().isClientSide && changing()) h = Math.max(h, getHealth());      // not even what does not go through hurt()
        if (kind != null && kind.last() && !whole && held == null && !level().isClientSide && kind.gives() > 0 && awake) h = Math.max(h, getMaxHealth() * (kind.gives() - PASSES));     // what he still has to become is never skipped
        super.setHealth(clip != null && !whole && !level().isClientSide && h < 1 && (dismounts() || carried()) ? 1 : h);
    }
    static final float PASSES = 0.08f;                                            // share of his life that one blow may take past the point where he changes

    /** The king does not die up there, nor on the way down: first he has to touch the ground. */
    private boolean carried() { return kind == Kind.KING && held == null || crawls() && clip.name.equals(kind.change); }

    // ---- the horse -----------------------------------------------------------------------------------------------------------------------------------------

    static final float STEED = 0.30f;                                             // how much of his whole life has to be taken out of the horse for it to fall

    /** From joint to joint, and how thick (px); the last ones are the rider's. */
    private record Flesh(String a, String b, float thick, boolean horse, boolean aimed) {
        Flesh(String a, String b, float thick, boolean horse) { this(a, b, thick, horse, false); }
    }
    private static final List<Flesh> BODY = List.of(new Flesh("rump", "neck1", 10, true), new Flesh("uHL", "uHR", 9, true), new Flesh("neck1", "neck2", 6, true), new Flesh("neck2", "hhead", 5.5f, true),
            new Flesh("hhead", "jaw", 7, true), new Flesh("uFL", "lFL", 4.5f, true), new Flesh("lFL", "fFL", 4, true), new Flesh("uFR", "lFR", 4.5f, true), new Flesh("lFR", "fFR", 4, true),
            new Flesh("uHL", "lHL", 5, true), new Flesh("lHL", "fHL", 4, true), new Flesh("uHR", "lHR", 5, true), new Flesh("lHR", "fHR", 4, true),
            new Flesh("seat", "torso", 7, false), new Flesh("torso", "chest", 7, false, true), new Flesh("chest", "head", 8, false, true), new Flesh("head", "head", 8, false, true), new Flesh("upL", "foL", 5, false), new Flesh("upR", "foR", 5, false),
            new Flesh("foL", "haL", 6, false), new Flesh("foR", "haR", 4.5f, false), new Flesh("thL", "shL", 4.5f, false), new Flesh("thR", "shR", 4.5f, false), new Flesh("shL", "ftL", 4, false), new Flesh("shR", "ftR", 4, false));

    /** Whether this blow lands on the horse: where the eye of who strikes points, where the arrow comes in, or what is nearest to where it came from. */
    private boolean finds(DamageSource source) {
        Entity by = source.getDirectEntity();
        Vec3 from, way;
        if (by instanceof LivingEntity who) {
            from = who.getEyePosition();
            way = who.getViewVector(1);
        } else if (by != null && by.getDeltaMovement().lengthSqr() > 0.01) {
            way = by.getDeltaMovement().normalize();
            from = by.position().add(0, by.getBbHeight() / 2, 0).subtract(way.scale(2));
        } else if (source.getSourcePosition() != null) {
            from = source.getSourcePosition();
            way = Vec3.ZERO;
        } else return false;
        float[] s = new float[motion.width];
        motion.sample(clip, clip.stopped(time(0), false), s);
        int n = BODY.size();
        Vec3[] a = new Vec3[n], b = new Vec3[n];
        for (int i = 0; i < n; i++) {
            a[i] = joint(s, BODY.get(i).a);
            b[i] = joint(s, BODY.get(i).b);
        }
        boolean horse = false, head = false;
        double least = Double.MAX_VALUE, far = way == Vec3.ZERO ? 0 : from.distanceTo(position()) + 3;
        for (double at = 0; at <= far; at += 0.12) {                              // the first thing it meets; if it meets nothing, what it passes nearest to
            Vec3 p = from.add(way.scale(at));
            for (int i = 0; i < n; i++) {
                Flesh f = BODY.get(i);
                double gap = apart(p, a[i], b[i]) - f.thick / 16;
                if (gap <= 0 && f.aimed && !head && way != Vec3.ZERO) return false;         // who points at the rider finds the rider, over the neck of the horse
                if (least <= 0 || gap >= least) continue;
                least = gap;
                horse = f.horse;
                head = gap <= 0 && f.a.equals("hhead");                       // its head is before him: who points there means it
            }
        }
        return horse;
    }

    private Vec3 joint(float[] s, String bone) {
        int o = Motion.BONES + motion.bone(bone) * 7;
        return position().add(turned(s[o], s[o + 1], s[o + 2]));
    }

    private static double apart(Vec3 p, Vec3 a, Vec3 b) {
        Vec3 ab = b.subtract(a), ap = p.subtract(a);
        double l = ab.lengthSqr();
        return ap.subtract(ab.scale(l < 1e-6 ? 0 : Mth.clamp(ap.dot(ab) / l, 0, 1))).length();
    }

    @Override public void die(DamageSource source) {
        if (held != null && !level().isClientSide) { discard(); return; }
        killer = source;
        killedBy = lastHurtByPlayer;
        super.die(source);
        if (!level().isClientSide && dead) {
            if (kind == Kind.KING) {
                become(Kind.CRAWL);
                entityData.set(STAGE, 1);
            }
            if (last != null) {
                while (kind.after() != kind) become(kind.after());
                entityData.set(STAGE, kind.stage());
            }
            sleep();
            play("queda");
            if (seat != null) seat.fallen(this);
        }
    }

    /** What he leaves is only there when he is gone. */
    @Override protected void dropAllDeathLoot(ServerLevel level, DamageSource source) {}

    private boolean gone;
    /** He has finished falling. */
    public boolean gone() { return gone; }

    @Override protected void tickDeath() {
        deathTime++;
        if (!(level() instanceof ServerLevel level) || isRemoved()) return;
        if (time(0) < clip.length) return;
        if (killer != null) {
            if (killedBy != null) { lastHurtByPlayer = killedBy; lastHurtByPlayerTime = 100; }
            int era = Mth.clamp(dev.porting.balance.tier.Tiers.current(level.getServer()), 1, 8);
            xpReward = 120 + 60 * era;
            super.dropAllDeathLoot(level, killer);
            gone = true;
            dev.porting.balance.tier.BossHearts.onBossDeath(this, killer.getEntity());
            if (kind.look.equals("pedra")) Rift.opens(level, position());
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
        if (last != null && !level().isClientSide) last.rest();
        super.remove(reason);
    }

    @Override public void stopSeenByPlayer(ServerPlayer p) {
        super.stopSeenByPlayer(p);
        hides(p);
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
        if (born) tag.putBoolean("Born", true);
        if (last != null) tag.putInt("Stage", kind.stage());
        if (second()) tag.putBoolean("Second", true);
        if (afoot() || crawls() || dismounts()) tag.putBoolean("Afoot", true);                // who leaves in the middle of the fall finds him already standing
        else if (kind == Kind.KNIGHT) tag.putFloat("Steed", steed);
    }

    @Override public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("Home")) settle(BlockPos.of(tag.getLong("Home")), tag.getFloat("HomeYaw"), null);
        entityData.set(SECOND, tag.getBoolean("Second"));
        if (second()) bar.setColor(raging());
        if (tag.contains("Steed")) steed = Math.max(0.01f, tag.getFloat("Steed"));
        born = tag.getBoolean("Born");
        if (last != null && tag.getInt("Stage") > 0) {
            become(kind.on(Math.min(tag.getInt("Stage"), 2)));
            entityData.set(STAGE, kind.stage());
            bar.setColor(kind.color);
        }
        if (last == null && tag.getBoolean("Afoot") && kind.after() != kind) {
            become(kind.after());
            entityData.set(STAGE, 1);
        }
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
    @Override public boolean fireImmune() { return kind != null && kind.look.equals("forja") || knight() || straw() && second(); }
    @Override public boolean canFreeze() { return !crowned() && super.canFreeze(); }
    @Override protected void playStepSound(BlockPos pos, BlockState state) {}
    @Override protected SoundEvent getAmbientSound() { return null; }
    @Override protected SoundEvent getHurtSound(DamageSource s) { return kind.look.equals("atlante") ? SoundEvents.STONE_HIT : kind.look.equals("forja") ? SoundEvents.IRON_GOLEM_HURT : straw() ? Guardians.heard("palha") : onHorse || !knight() ? Guardians.FLESH.get() : SoundEvents.IRON_GOLEM_HURT; }
    @Override protected SoundEvent getDeathSound() { return null; }
    @Override public float getVoicePitch() { return 0.6f + random.nextFloat() * 0.1f; }
    @Override public boolean addEffect(MobEffectInstance e, Entity by) { return e.getEffect().value().isBeneficial() && super.addEffect(e, by); }
    @Override public AABB getBoundingBoxForCulling() { return last != null ? getBoundingBox().inflate(28, 12, 28) : crowned() || straw() || king() ? getBoundingBox().inflate(16, 5, 16) : getBoundingBox().inflate(5, 3, 5); }
}
