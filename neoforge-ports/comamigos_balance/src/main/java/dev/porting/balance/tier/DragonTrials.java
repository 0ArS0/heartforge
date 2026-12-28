package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * The feats that make a Dracônico at Ápice a Dragão da Montanha, and the Rite that closes the form, O Voo Sem Chão. Ids and targets
 * are those of linhagens.py / lembrancas.py (form 4). Called by LineageTrials, which already knows who may live what and
 * undoes everything on death, on leaving and on being carried by magic.
 */
final class DragonTrials {
    private DragonTrials() {}

    static final double CLOUDS = 192;
    private static final String D = "draconico";

    private static final class Try {
        double peak = Double.NEGATIVE_INFINITY, top, low, skim, mended, under;
        boolean flying, frozen, emptied;
        float health;
        long erupted = -1, breath = -1;
        Vec3 last, last1;
        final Set<String> lands = new HashSet<>(), riteLands = new HashSet<>();
        final Set<UUID> hit = new HashSet<>();
        int rite;                                                               // 0 none, 1 called, 2 flying away, 3 breathed above the clouds
    }

    private static final Map<UUID, Try> TRIES = new HashMap<>();

    private static Try of(ServerPlayer p) { return TRIES.computeIfAbsent(p.getUUID(), k -> new Try()); }

    private static boolean open(ServerPlayer p, String id) { return LineageMemories.open(p, D, id); }

    private static void set(ServerPlayer p, String id, int n) { LineageMemories.set(p, id, n); }

    private static int get(ServerPlayer p, String id) { return LineageMemories.get(p, id); }

    private static void say(ServerPlayer p, String key, Object... args) { p.displayClientMessage(Component.translatable("comamigos_balance.rite." + key, args), true); }

    static void stop(ServerPlayer p) {
        Try t = TRIES.remove(p.getUUID());
        if (t != null && t.rite > 1) fail(p, t);
    }

    /** How far the ground is below, up to a limit. */
    private static double above(ServerPlayer p, double most) {
        Vec3 at = p.position();
        var hit = p.level().clip(new ClipContext(at, at.add(0, -most, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, p));
        return hit.getType() == HitResult.Type.MISS ? most : at.y - hit.getLocation().y;
    }

    // ---- every tick: the flight
    static void tick(ServerPlayer p) {
        Try t = of(p);
        boolean fly = LineageTrials.winged(p), touch = p.onGround() || p.isInWaterOrBubble() || p.isInLava() || p.isPassenger();
        double y = p.getY();
        if (touch && !p.isCreative()) landed(p, t);
        // his wings brake any plain fall, so the plunge that counts is the dive: folded all the way down, opened at the last moment
        boolean folded = fly && !touch && DragonDive.folds(p);
        if (folded) {
            if (t.peak == Double.NEGATIVE_INFINITY || t.last != null && y > t.last.y + 0.05) t.peak = y;
            if (p.tickCount % 5 == 0 && open(p, "4.4")) set(p, "4.4", Math.min(99, (int) (t.peak - y)));
        } else {
            if (t.peak != Double.NEGATIVE_INFINITY && open(p, "4.4")) set(p, "4.4", !touch && fly && t.peak - y >= 100 && above(p, 16) < 15 ? 100 : 0);
            t.peak = Double.NEGATIVE_INFINITY;
        }
        if (fly && !touch) flying(p, t, y);
        t.flying = fly && !touch;
        t.last = p.position();
    }

    private static void flying(ServerPlayer p, Try t, double y) {
        if (!t.flying) { t.top = t.low = y; t.skim = 0; }
        if (open(p, "4.9")) {
            int step = get(p, "4.9");
            switch (step) {
                case 0 -> {                                                     // down 80 without climbing back on the way
                    if (y > t.top || y > t.low + 6) t.top = t.low = y;
                    t.low = Math.min(t.low, y);
                    if (t.top - y >= 80) { set(p, "4.9", 1); t.skim = 0; }
                }
                case 1 -> {                                                     // 40 at the level of the ground, right after
                    if (above(p, 6) < 5) t.skim += t.last == null ? 0 : p.position().subtract(t.last).horizontalDistance();
                    else if (t.skim > 0) t.skim = 0;
                    if (t.skim >= 40) { set(p, "4.9", 2); t.low = y; }
                }
                default -> {
                    t.low = Math.min(t.low, y);
                    if (y - t.low >= 40) set(p, "4.9", 3);
                }
            }
        }
    }

    /** Ground, water or lava: a flight ended. */
    private static void landed(ServerPlayer p, Try t) {
        if (t.flying && p.onGround() && p.level().dimension() == Level.NETHER && open(p, "4.8")) region(p);
        if (t.flying) {
            t.lands.clear();
            t.hit.clear();
            for (String id : new String[]{"4.7", "4.9", "4.10", "4.11"}) if (open(p, id) && get(p, id) > 0) set(p, id, 0);
        }
        if (t.rite > 1 && !p.isCreative()) fail(p, t);
    }

    /** Three places in the Nether at least 500 blocks from each other. */
    private static void region(ServerPlayer p) {
        for (String k : LineageMemories.notes(p, "4.8").getCompound("set").getAllKeys()) {
            String[] xz = k.split(" ");
            if (Math.hypot(p.getX() - Integer.parseInt(xz[0]), p.getZ() - Integer.parseInt(xz[1])) < 500) return;
        }
        LineageMemories.once(p, "4.8", p.getBlockX() + " " + p.getBlockZ());
    }

    // ---- once per second
    static void second(ServerPlayer p) {
        Try t = of(p);
        boolean cold = p.level().getBiome(p.blockPosition()).value().coldEnoughToSnow(p.blockPosition());
        if (open(p, "4.0")) {
            if (p.isFullyFrozen()) { t.frozen = true; set(p, "4.0", 1); }
            else if (t.frozen && p.getTicksFrozen() == 0) { t.frozen = false; set(p, "4.0", 0); }   // thawed some other way (breathed() comes first)
        }
        if (open(p, "4.1")) {
            boolean in = p.isEyeInFluid(FluidTags.LAVA);
            Vec3 at = p.position();
            if (!in) { t.under = 0; if (get(p, "4.1") > 0) set(p, "4.1", 0); }
            else if (t.last1 != null) set(p, "4.1", (int) (t.under += Math.min(12, at.subtract(t.last1).horizontalDistance())));
            t.last1 = at;
        }
        if (open(p, "4.2")) {
            float f = DragonBreath.fuel(p);
            if (!cold) t.emptied = false;
            else if (f <= DragonBreath.GLAND_MAX * 0.25f) t.emptied = true;         // they refill while he breathes: down to here takes about four breaths in a row
            set(p, "4.2", t.emptied ? f >= DragonBreath.GLAND_MAX - 0.01f ? 50 : Math.min(49, (int) f) : 0);
        }
        if (open(p, "4.3")) {
            if (t.erupted >= 0) {
                t.mended += Math.max(0, p.getHealth() - t.health);
                boolean near = !p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(24), e -> e instanceof Enemy && e.isAlive()).isEmpty();
                if (t.mended > 4 || !near) { t.erupted = -1; set(p, "4.3", 0); }
                else set(p, "4.3", get(p, "4.3") + 1);
            }
        }
        t.health = p.getHealth();
        BlockPos home = Lair.level(p) > 0 ? Lair.place(p) : null;
        if (open(p, "4.5")) {
            boolean deep = home != null && (home.getY() < 0 || home.getY() > 150);
            set(p, "4.5", deep && LineageTrials.night(p) && !p.isSleeping() ? get(p, "4.5") + 1 : 0);
        }
        if (home != null && p.tickCount % 200 < 20 && open(p, "4.6")) set(p, "4.6", worlds(p.level(), home));
        boolean fly = LineageTrials.winged(p) && !p.onGround();
        if (fly && open(p, "4.7") && t.lands.add(LineageTrials.land(p))) set(p, "4.7", t.lands.size());
        if (open(p, "4.11")) {
            if (fly && p.level().isThundering() && LineageTrials.sky(p)) set(p, "4.11", get(p, "4.11") + 1);
        }
        rite(p, t, fly);
    }

    /** Treasure of the surface, of the Nether and of the End in one hoard. */
    private static int worlds(Level l, BlockPos at) {
        Set<String> out = new HashSet<>();
        for (BlockPos b : BlockPos.betweenClosed(at.offset(-Lair.HOARD, -Lair.HOARD_HEIGHT, -Lair.HOARD), at.offset(Lair.HOARD, Lair.HOARD_HEIGHT, Lair.HOARD))) {
            BlockState s = l.getBlockState(b);
            if (s.isAir()) continue;
            String id = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
            if (id.matches("dragon_egg|dragon_(wall_)?head|purpur_.*|end_stone_bricks|.*shulker_box")) out.add("end");
            else if (id.matches("quartz_block|netherite_block|ancient_debris|glowstone|gilded_blackstone")) out.add("nether");
            else if (Lair.kind(s) != null && !Lair.kind(s).equals("relic")) out.add("surface");
        }
        return out.size();
    }

    // ---- moments the powers tell
    static void erupted(ServerPlayer p) {
        if (!open(p, "4.3")) return;
        Try t = of(p);
        t.erupted = p.level().getGameTime();
        t.mended = 0;
        t.health = p.getHealth();
        set(p, "4.3", 0);
    }

    static void fed(ServerPlayer p) {
        Try t = TRIES.get(p.getUUID());
        if (t != null && t.erupted >= 0) { t.erupted = -1; if (open(p, "4.3")) set(p, "4.3", 0); }
    }

    /** The breath leaves the throat; whole = with the chamber full. */
    static void exhaled(ServerPlayer p, boolean whole) {
        if (LineageMemories.now(p).tier < 3) return;
        Try t = of(p);
        if (t.frozen && p.getTicksFrozen() > 0 && open(p, "4.0")) set(p, "4.0", 2);
        t.frozen = false;
        t.hit.clear();
        t.breath = whole ? p.level().getGameTime() : -1;
        if (t.rite == 2 && whole && p.getY() >= CLOUDS && t.riteLands.size() >= 3 && LineageTrials.winged(p)) {
            t.rite = 3;
            p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.ENDER_DRAGON_GROWL, SoundSource.PLAYERS, 1f, 1f);
            say(p, "return");
        }
    }

    static void breathed(ServerPlayer p, LivingEntity e) {
        if (LineageMemories.now(p).tier < 3 || !open(p, "4.10")) return;
        Try t = of(p);
        if (t.breath < 0 || p.level().getGameTime() - t.breath > 100 || !LineageTrials.winged(p) || p.onGround()) return;
        if (e instanceof Enemy && t.hit.add(e.getUUID())) set(p, "4.10", Math.max(get(p, "4.10"), t.hit.size()));
    }

    // ---- O Voo Sem Chão
    /** The dragon touched his heart: does the Rite begin? True when it answered him. */
    static boolean callRite(ServerPlayer p) {
        if (LineageMemories.now(p).tier < 3) return false;
        int r = LineageMemories.rite(p);
        if (r < 0 || r == 1 || r == 2 || r == 3) return false;                   // nothing to do here yet: the heart just tells of itself
        if (r > 3) { say(p, "wait", r - 3); return true; }
        if (!p.level().isThundering()) { say(p, "storm"); return true; }
        Try t = of(p);
        t.rite = 1;
        t.riteLands.clear();
        p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.BELL_RESONATE, SoundSource.PLAYERS, 1f, 0.6f);
        say(p, "begin");
        return true;
    }

    private static void rite(ServerPlayer p, Try t, boolean fly) {
        if (t.rite == 0) return;
        BlockPos home = Lair.place(p);
        if (home == null) { fail(p, t); return; }
        boolean in = Lair.level(p) > 0;
        if (t.rite == 1) {                                                       // it only counts once he is truly gone
            if (fly && !in) { t.rite = 2; say(p, "away"); }
            return;
        }
        if (t.rite == 2 && fly && !in && t.riteLands.add(LineageTrials.land(p))) say(p, t.riteLands.size() >= 3 ? "breathe" : "lands", t.riteLands.size());
        if (t.rite == 3 && in && fly) {
            t.rite = 0;
            LineageMemories.riteDone(p);
            p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 0.8f, 0.7f);
            say(p, "done");
        }
    }

    private static void fail(ServerPlayer p, Try t) {
        t.rite = 0;
        LineageMemories.riteFailed(p);
        p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.8f, 0.6f);
        say(p, "failed");
    }
}
