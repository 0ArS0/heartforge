package dev.porting.balance.guardian;

import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The wake itself. The oil runs out into a ring, five flames stand on it, and the wind comes for them: one shivers for a while, and if nobody is beside it
 * when the gust arrives, it goes out. Whoever stands by a dead flame lights it again. Three dark at the same time and it is over, and the oil
 * is still in the lamp. Held to the end, the heart beats, the five go out by themselves, and he stands up. The lamp is here, not in anybody's hands, until it ends.
 */
public final class Vigil extends Entity {
    /** Ticks: the oil runs and the five are lit; the watch; the last beats. */
    public static final int OPENS = 50, WATCH = 640, CLOSES = 124, LIGHTS = 5, LOST = 3;
    public static final double RING = 6;
    private static final double BY = 2.3, AROUND = 24;
    private static final int SHIVERS = 34, RELIGHTS = 8;
    private static final EntityDataAccessor<Integer> TIME = SynchedEntityData.defineId(Vigil.class, EntityDataSerializers.INT);      // where it is, in ticks, sent now and then
    private static final EntityDataAccessor<Integer> LIT = SynchedEntityData.defineId(Vigil.class, EntityDataSerializers.INT);       // bits 0-4 burning, 5-9 shivering, 10 ended badly
    private static final EntityDataAccessor<Integer> WHO = SynchedEntityData.defineId(Vigil.class, EntityDataSerializers.INT);

    private int time, next = -1, gust, empty, ending;
    private final int[] near = new int[LIGHTS];
    private UUID owner;
    private ItemStack lamp = ItemStack.EMPTY;
    /** The client's own count, and what it keeps to draw. */
    public int shownTime, shownParticles = -1;
    public Object shown;

    public Vigil(EntityType<? extends Vigil> type, Level level) {
        super(type, level);
        noPhysics = true;
        setNoGravity(true);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder b) {
        b.define(TIME, 0);
        b.define(LIT, 0);
        b.define(WHO, 0);
    }

    void begin(BlockPos at, String who, ServerPlayer by, ItemStack lamp) {
        this.lamp = lamp;
        moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, Mth.wrapDegrees(by.getYRot() + 180), 0);
        entityData.set(WHO, Wake.NAMES.indexOf(who));
        owner = by.getUUID();
    }

    public String who() { return Wake.NAMES.get(Mth.clamp(entityData.get(WHO), 0, Wake.NAMES.size() - 1)); }
    public boolean burns(int i) { return (entityData.get(LIT) >> i & 1) != 0; }
    public boolean shivers(int i) { return (entityData.get(LIT) >> i + LIGHTS & 1) != 0; }
    public boolean failed() { return (entityData.get(LIT) >> 2 * LIGHTS & 1) != 0; }
    private void bit(int i, boolean on) { int v = entityData.get(LIT); entityData.set(LIT, on ? v | 1 << i : v & ~(1 << i)); }

    public static double x(int i) { return RING * Mth.sin(i * Mth.TWO_PI / LIGHTS); }
    public static double z(int i) { return RING * Mth.cos(i * Mth.TWO_PI / LIGHTS); }

    /** The top of the ground there, within two blocks of the height of the middle; NaN when there is none. */
    public static double floor(BlockGetter level, BlockPos at, int dx, int dz) {
        for (int dy = 2; dy >= -2; dy--) {
            BlockPos q = at.offset(dx, dy - 1, dz);
            BlockState s = level.getBlockState(q);
            var shape = s.getCollisionShape(level, q);
            if (!shape.isEmpty()) return q.getY() + shape.max(net.minecraft.core.Direction.Axis.Y);
        }
        return Double.NaN;
    }

    private double ground(int i) {
        double y = floor(level(), blockPosition(), Mth.floor(getX() + x(i)) - blockPosition().getX(), Mth.floor(getZ() + z(i)) - blockPosition().getZ());
        return Double.isNaN(y) ? getY() : y;
    }

    @Override public void tick() {
        super.tick();
        if (!(level() instanceof ServerLevel level)) {
            int told = entityData.get(TIME);
            shownTime = Math.abs(told - shownTime) > 12 ? told : shownTime + 1;
            return;
        }
        time++;
        if (time % 10 == 1) entityData.set(TIME, time);
        if (ending > 0) {
            if (--ending == 0) discard();
            return;
        }
        List<ServerPlayer> who = level.getPlayers(p -> p.isAlive() && !p.isSpectator() && p.distanceToSqr(this) < AROUND * AROUND);
        empty = who.isEmpty() ? empty + 1 : 0;
        if (empty > 100 || level.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) { fails(level, who); return; }
        if (time < OPENS) opens(level, who);
        else if (time < OPENS + WATCH) watches(level, who);
        else closes(level, who);
    }

    private void opens(ServerLevel level, List<ServerPlayer> who) {
        if (time == 1) {
            heard(level, SoundEvents.BOTTLE_EMPTY, 1.2f, 0.5f);
            heard(level, SoundEvents.RESPAWN_ANCHOR_CHARGE, 0.8f, 0.5f);
        }
        if (time == 14) shine(level, true);
        if (time >= 20 && (time - 20) % 6 == 0 && (time - 20) / 6 < LIGHTS) light(level, (time - 20) / 6);
        if (time == OPENS - 1) for (ServerPlayer p : who) p.displayClientMessage(WakeLamp.text("comeca"), true);
    }

    private void light(ServerLevel level, int i) {
        bit(i, true);
        double y = ground(i);
        level.sendParticles(ParticleTypes.FLAME, getX() + x(i), y + 0.7, getZ() + z(i), 10, 0.08, 0.1, 0.08, 0.02);
        level.playSound(null, getX() + x(i), y, getZ() + z(i), SoundEvents.FIRECHARGE_USE, SoundSource.HOSTILE, 0.5f, 1.3f);
    }

    /** Seconds between gusts: one person has to run the whole ring alone, five can almost stand at their own flame. Towards the end it blows harder. */
    private int pace(int people) {
        float s = people <= 1 ? 4.4f : people == 2 ? 3.4f : people == 3 ? 2.7f : people == 4 ? 2.2f : 1.9f;
        return Math.round(20 * s * (1.15f - 0.45f * (time - OPENS) / WATCH));
    }

    private void watches(ServerLevel level, List<ServerPlayer> who) {
        float done = (time - OPENS) / (float) WATCH;
        int beat = Math.round(40 - 18 * done);
        if (time % beat == 0) heard(level, Guardians.heard("coracao"), 0.8f + 1.4f * done, 0.8f + 0.2f * done);
        if (time % 70 == 20) heard(level, SoundEvents.BREEZE_IDLE_AIR, 0.8f + 0.9f * done, 0.55f);
        float turn = (time - OPENS) * 0.05f;                                      // the wind goes round them
        level.sendParticles(ParticleTypes.WHITE_ASH, getX() + 7 * Mth.cos(turn), getY() + 1.2, getZ() + 7 * Mth.sin(turn), 6, 1.5, 0.8, 1.5, 0.4);
        int dark = 0;
        for (int i = 0; i < LIGHTS; i++) {
            if (burns(i)) { near[i] = 0; continue; }
            near[i] = by(who, i) ? near[i] + 1 : Math.max(0, near[i] - 1);
            if (near[i] >= RELIGHTS) { near[i] = 0; light(level, i); }
            else dark++;
        }
        if (dark >= LOST) { fails(level, who); return; }
        if (next < 0) {
            if (++gust < pace(who.size())) return;
            gust = 0;
            next = pick(who);
            if (next < 0) return;
            bit(next + LIGHTS, true);
            level.playSound(null, getX() + x(next), getY(), getZ() + z(next), SoundEvents.PHANTOM_FLAP, SoundSource.HOSTILE, 0.9f, 0.5f);
        } else if (++gust >= SHIVERS) {
            gust = 0;
            bit(next + LIGHTS, false);
            double x = getX() + x(next), y = ground(next), z = getZ() + z(next);
            level.sendParticles(ParticleTypes.POOF, x, y + 0.7, z, 8, 0.2, 0.2, 0.2, 0.05);
            if (by(who, next)) level.playSound(null, x, y, z, SoundEvents.CANDLE_AMBIENT, SoundSource.HOSTILE, 1.6f, 0.8f);      // somebody was there: it holds
            else {
                bit(next, false);
                level.sendParticles(ParticleTypes.LARGE_SMOKE, x, y + 0.7, z, 12, 0.08, 0.15, 0.08, 0.02);
                level.playSound(null, x, y, z, SoundEvents.CANDLE_EXTINGUISH, SoundSource.HOSTILE, 2f, 0.6f);
            }
            next = -1;
        }
    }

    private boolean by(List<ServerPlayer> who, int i) {
        for (ServerPlayer p : who) if (Mth.square(p.getX() - getX() - x(i)) + Mth.square(p.getZ() - getZ() - z(i)) < BY * BY && Math.abs(p.getY() - getY()) < 3) return true;
        return false;
    }

    /** The wind prefers the flame nobody is looking after: two are drawn, and it takes the one further from everybody. */
    private int pick(List<ServerPlayer> who) {
        int best = -1;
        double far = -1;
        for (int k = 0; k < 2; k++) {
            int i = random.nextInt(LIGHTS);
            for (int n = 0; n < LIGHTS && !burns(i); n++) i = (i + 1) % LIGHTS;
            if (!burns(i)) return -1;
            double d = Double.MAX_VALUE;
            for (ServerPlayer p : who) d = Math.min(d, Mth.square(p.getX() - getX() - x(i)) + Mth.square(p.getZ() - getZ() - z(i)));
            if (d > far) { far = d; best = i; }
        }
        return best;
    }

    private void closes(ServerLevel level, List<ServerPlayer> who) {
        int t = time - OPENS - WATCH;
        String name = who();
        if (t == 0) {
            next = -1;
            for (int i = 0; i < LIGHTS; i++) { bit(i, true); bit(i + LIGHTS, false); }
            for (ServerPlayer p : who) p.displayClientMessage(WakeLamp.text("bate"), true);
        }
        if (t < 60 && t % Math.max(5, 16 - t / 5) == 0) heard(level, Guardians.heard("coracao"), 2.6f, 1f + t * 0.006f);
        if (t >= 20 && t < 60 && (t - 20) % 8 == 0) {                             // they go by themselves, one after the other
            int i = (t - 20) / 8;
            bit(i, false);
            level.sendParticles(ParticleTypes.LARGE_SMOKE, getX() + x(i), ground(i) + 0.7, getZ() + z(i), 10, 0.08, 0.15, 0.08, 0.02);
            level.playSound(null, getX() + x(i), getY(), getZ() + z(i), SoundEvents.CANDLE_EXTINGUISH, SoundSource.HOSTILE, 2f, 0.5f);
        }
        if (t == 60) heard(level, switch (name) {                                 // in the dark, what is his
            case "cavaleiro" -> Guardians.heard("relincho");
            case "sineiro" -> Guardians.BELL.get();
            case "coroado" -> Guardians.heard("bramido");
            case "espantalho" -> Guardians.heard("bando");
            default -> Guardians.heard("lamento");
        }, 3.5f, 1f);
        if (t > 60 && t % 2 == 0) {
            float k = (t - 60) / 64f;
            level.sendParticles(of(name), getX(), getY() + 0.2, getZ(), (int) (20 + 60 * k), 0.6 + 1.4 * k, 0.2 + 1.6 * k, 0.6 + 1.4 * k, name.equals("cavaleiro") ? 0.06 : 0.15);
        }
        if (t == 62) {
            heard(level, Guardians.CRASH.get(), 4f, 0.7f);
            shine(level, false);
            Guardian g = Wake.body(name).create(level);
            if (g != null) {
                float yaw = getYRot();
                g.moveTo(getX(), getY(), getZ(), yaw, 0);
                g.settle(blockPosition(), yaw, null);
                g.rises();
                level.addFreshEntity(g);
            }
            gives(level, false);
        }
        if (t >= CLOSES - 1) discard();
    }

    private static ParticleOptions of(String who) {
        return switch (who) {
            case "cavaleiro" -> ParticleTypes.FLAME;
            case "sineiro" -> ParticleTypes.SPLASH;
            case "coroado" -> ParticleTypes.SNOWFLAKE;
            case "espantalho" -> new BlockParticleOption(ParticleTypes.BLOCK, Blocks.HAY_BLOCK.defaultBlockState());
            case "atlante" -> new BlockParticleOption(ParticleTypes.BLOCK, Blocks.STONE_BRICKS.defaultBlockState());
            default -> new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SAND.defaultBlockState());
        };
    }

    private void fails(ServerLevel level, List<ServerPlayer> who) {
        for (int i = 0; i < LIGHTS; i++) if (burns(i)) level.sendParticles(ParticleTypes.LARGE_SMOKE, getX() + x(i), ground(i) + 0.7, getZ() + z(i), 12, 0.1, 0.2, 0.1, 0.02);
        entityData.set(LIT, 1 << 2 * LIGHTS);
        heard(level, SoundEvents.FIRE_EXTINGUISH, 1.6f, 0.5f);
        heard(level, SoundEvents.PHANTOM_FLAP, 1.4f, 0.4f);
        shine(level, false);
        gives(level, true);
        for (ServerPlayer p : who) p.displayClientMessage(WakeLamp.text("apagou"), true);
        ending = 30;
    }

    /** The lamp goes back to the hands that lit it; if they are not here any more, it waits on the ground for as long as it takes. */
    private void gives(ServerLevel level, boolean oil) {
        ItemStack s = lamp;
        lamp = ItemStack.EMPTY;
        if (s.isEmpty()) return;
        if (!oil) s.remove(Wake.HOLDS);
        s.set(Wake.COLD_AT, level.getGameTime() + (oil ? Wake.COOLS_FAILED : Wake.COOLS));
        if (owner != null && level.getPlayerByUUID(owner) instanceof ServerPlayer p && p.isAlive() && p.distanceToSqr(this) < 4 * AROUND * AROUND && p.getInventory().add(s)) return;
        ItemEntity left = new ItemEntity(level, getX(), getY() + 1.2, getZ(), s, 0, 0.1, 0);
        left.setUnlimitedLifetime();
        left.setGlowingTag(true);
        left.setDefaultPickUpDelay();
        level.addFreshEntity(left);
    }

    /** A little light that is really there, while the lamp burns. */
    private void shine(ServerLevel level, boolean on) {
        BlockPos at = blockPosition().above(2);
        BlockState now = level.getBlockState(at);
        if (on && now.isAir()) level.setBlock(at, Blocks.LIGHT.defaultBlockState().setValue(net.minecraft.world.level.block.LightBlock.LEVEL, 11), 2);
        else if (!on && now.is(Blocks.LIGHT)) level.setBlock(at, Blocks.AIR.defaultBlockState(), 2);
    }

    private void heard(ServerLevel level, SoundEvent s, float volume, float pitch) {
        if (s != null) level.playSound(null, getX(), getY() + 1, getZ(), s, SoundSource.HOSTILE, volume, pitch);
    }

    @Override protected void addAdditionalSaveData(CompoundTag t) {
        t.putInt("Time", time);
        t.putInt("Lit", entityData.get(LIT) & (1 << LIGHTS) - 1);
        t.putString("Who", who());
        t.putInt("Ending", ending);
        if (owner != null) t.putUUID("Owner", owner);
        if (!lamp.isEmpty()) t.put("Lamp", lamp.save(registryAccess()));
    }

    @Override protected void readAdditionalSaveData(CompoundTag t) {
        time = t.getInt("Time");
        ending = t.getInt("Ending");
        entityData.set(TIME, time);
        entityData.set(LIT, t.getInt("Lit"));
        entityData.set(WHO, Math.max(0, Wake.NAMES.indexOf(t.getString("Who"))));
        if (t.hasUUID("Owner")) owner = t.getUUID("Owner");
        if (t.contains("Lamp")) lamp = ItemStack.parseOptional(registryAccess(), t.getCompound("Lamp"));
    }

    @Override public boolean hurt(DamageSource s, float amount) { return false; }
    @Override public boolean isPickable() { return false; }
    @Override public boolean canChangeDimensions(Level a, Level b) { return false; }
    @Override public net.minecraft.world.phys.AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(RING + 1, 2, RING + 1); }
}
