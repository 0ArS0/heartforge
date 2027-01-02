package dev.porting.balance.guardian;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * What the three last guardians do to the place and to who is in it, beyond the iron that falls. Each of them has one idea, and everything of theirs comes
 * out of it:
 * <ul>
 * <li><b>the Weight of the Sky</b> carries a star, and a star pulls: the nearer, the heavier everybody is, and what is shot near it falls into it and comes
 * back later. Once he lets go of it nobody weighs anything.</li>
 * <li><b>what slept in the Stone</b> looks: whoever is under her eye drags their feet, and she looks at who looks at her. What is built against her is thrown back.</li>
 * <li><b>the Forge</b> beats and learns: the ground jumps with her heart, and the way of hurting her that is used the most is the one she hardens against.</li>
 * </ul>
 */
final class Last {
    /** Something thrown that must fall where somebody is: where it falls in the record (px), from how far before him it starts to be led there, until when it is led, and how far ahead they are looked for. */
    record Throw(float x, float z, float from, float whole, float locks, float ahead) {
        /** How much of the way it is led by the time it is so far before him. */
        float share(float z) { return Mth.clamp((z - from) / (whole - from), 0, 1) * Mth.clamp((z - from) / (whole - from), 0, 1) * (3 - 2 * Mth.clamp((z - from) / (whole - from), 0, 1)); }
    }

    private static final Map<String, Throw> THROWS = Map.of(
            "atlante/estrela", new Throw(0, 78, 12, 52, 1.05f, 0.25f), "atlante/cometa", new Throw(0, 208, 12, 120, 1.16f, 0.30f),
            "atlante/lascas", new Throw(4, 165, 40, 120, 0.98f, 0.45f), "atlante/chuva", new Throw(0, 130, 40, 80, 1.25f, 0.45f),
            "pedra/lanca", new Throw(0, 205, 25, 95, 1.36f, 0.20f), "pedra/jaula", new Throw(0, 124, 15, 66, 0.68f, 0.10f));
    private static final ResourceLocation WEIGHS = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "peso_do_ceu"), SEEN = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "sob_o_olhar");

    static Throw thrown(String look, String clip) { return THROWS.get(look + "/" + clip); }

    /** Bones that are not part of a body: the star and what breaks off it, the slabs. Only these are led. */
    static boolean loose(String bone) { return bone.equals("star") || bone.equals("chains") || bone.startsWith("casca") || bone.startsWith("lasca") || bone.startsWith("roda") || bone.startsWith("ponta") || bone.startsWith("ombro"); }

    static final double TALL = 13;                                                // blocks above him at which something of theirs still gets there

    /** What does not care how high they stand. */
    static boolean climbs(String look, String clip) {
        return thrown(look, clip) != null || switch (clip) { case "olhar", "peso", "poco", "concha", "chave", "tenaz", "engole" -> true; default -> false; };
    }

    /** What does not need to see them. */
    static boolean blind(String clip) { return clip.equals("peso") || clip.equals("engole") || clip.equals("compasso"); }

    /** Until when this movement is still doing something. */
    static float over(String look, Motion.Clip c) {
        return switch (look + "/" + c.name) {
            case "atlante/empurra" -> 3.2f; case "atlante/lascas" -> 2.1f; case "atlante/peso" -> 2.6f; case "atlante/chuva" -> 3.3f; case "atlante/poco" -> 2.9f; case "atlante/furia" -> 4.8f;
            case "pedra/olhar" -> 3.2f; case "pedra/jaula" -> 2.7f; case "pedra/serra", "pedra/horizonte", "pedra/tempestade" -> 4.0f; case "pedra/engole" -> 3.4f; case "pedra/furia" -> 5.6f;
            case "forja/compasso" -> 4.6f; case "forja/concha" -> 2.2f; case "forja/chave" -> 3.4f; case "forja/tenaz" -> 3.1f; case "forja/crescendo" -> 6.6f; case "forja/bigorna" -> 1.8f;
            default -> 0;
        };
    }

    /** What the players do around them that they answer to. */
    public static void listen(net.neoforged.bus.api.IEventBus bus) {
        bus.addListener(net.neoforged.neoforge.event.level.BlockEvent.EntityPlaceEvent.class, e -> {
            if (!(e.getEntity() instanceof Player p) || !(e.getLevel() instanceof ServerLevel level) || p.isCreative()) return;
            for (Guardian g : level.getEntitiesOfClass(Guardian.class, p.getBoundingBox().inflate(26), q -> q.kind.look.equals("pedra"))) g.built(e.getPos(), p);
        });
        bus.addListener(net.neoforged.neoforge.event.entity.EntityTeleportEvent.EnderPearl.class, e -> {     // the pearl goes to an eye like hers: it lands before her
            for (Guardian g : e.getPlayer().serverLevel().getEntitiesOfClass(Guardian.class, e.getPlayer().getBoundingBox().inflate(40), q -> q.kind.look.equals("pedra") && q.awake() && q.foe(e.getPlayer()))) {
                Vec3 to = g.position().add(g.turned(0, 4, 104));
                if (!e.getPlayer().serverLevel().noCollision(e.getPlayer(), e.getPlayer().getDimensions(e.getPlayer().getPose()).makeBoundingBox(to))) return;
                e.setTargetX(to.x);
                e.setTargetY(to.y);
                e.setTargetZ(to.z);
                return;
            }
        });
    }

    private record Due(Vec3 at, int born, int when, float round, float harm, boolean hot) {}
    private record Put(BlockPos at, int when, UUID who) {}

    private final Guardian g;
    private final List<Due> dues = new ArrayList<>();
    private final List<Put> puts = new ArrayList<>();
    private final Map<UUID, Double> lifted = new HashMap<>();
    private final Map<UUID, Integer> close = new HashMap<>(), felt = new HashMap<>();
    private final List<UUID> swallowed = new ArrayList<>();                          // whose arrows the star has eaten
    private final List<Player> held = new ArrayList<>();                             // who carries one of the two marks below
    private final float[] taught = new float[5];                                     // harm taken lately by kind: blade, weight, shot, spell, fire
    private float[] pose;
    private int bound;                                                               // blows that the bond has taken
    private float began;                                                             // his life when this movement started
    private int startedAt = Integer.MIN_VALUE;
    private boolean led;
    private Vec3 look = Vec3.ZERO;

    Last(Guardian g) { this.g = g; }

    // ---- every tick -----------------------------------------------------------------------------------------------------------------------------------

    void tick(ServerLevel level) {
        if (pose == null || pose.length != g.motion.width) pose = new float[g.motion.width];
        float t = g.time(0);
        if (g.startedAt() != startedAt) {
            startedAt = g.startedAt();
            began = g.getHealth();
            led = false;
            lifted.clear();
            if (g.bond() != 0) g.bond(0);
        }
        lead(t);
        g.sampled(g.clip(), g.clip().stopped(t, false), pose);
        List<Player> near = g.near(24);
        dues(level);
        if (g.getY() < level.getMinBuildHeight() - 4) { g.returns(); return; }
        if (burrows(g.kind.look, g.clip().name, t) && t >= arrives(g.clip().name) && g.time(-1) < arrives(g.clip().name)) g.surfaces(g.aim());
        if (!g.awake()) { if (!held.isEmpty()) rest(); return; }
        switch (g.kind) {
            case SKY, FREE -> sky(level, near, t);
            case STONE, MAW -> stone(level, near, t);
            default -> forge(level, near, t);
        }
        crowd(level, near);
    }

    /** What he throws goes where they will be, whatever the record says. */
    private void lead(float t) {
        Throw q = thrown(g.kind.look, g.clip().name);
        if (q == null || led || g.target() == null || t > q.locks + 0.1f) return;
        Vec3 to = Guardian.ahead(g.target(), q.ahead + Math.max(0, q.locks - t)), v = to.subtract(g.position());
        float yaw = g.getYRot() * Mth.DEG_TO_RAD, s = Mth.sin(yaw), c = Mth.cos(yaw);
        float x = (float) (v.x * c + v.z * s) * 16, z = (float) (-v.x * s + v.z * c) * 16, y = (float) Mth.clamp(v.y, -3, 9) * 16;
        g.shift(Mth.clamp(x - q.x, -110, 110), Math.abs(y) < 14 ? 0 : y, Mth.clamp(z - q.z, -(q.whole - 10) * 0.85f, 300));
        if (t >= q.locks) led = true;
    }

    /** Who stays glued to him is where none of his blows is meant to fall: each of them has its own answer to that. */
    private void crowd(ServerLevel level, List<Player> near) {
        close.keySet().removeIf(u -> near.stream().noneMatch(p -> p.getUUID().equals(u)));
        for (Player p : near) {
            double d = Math.hypot(p.getX() - g.getX(), p.getZ() - g.getZ());
            if (d > g.kind.girth + 1.5 || Math.abs(p.getY() - g.getY()) > 7) { close.remove(p.getUUID()); continue; }
            int n = close.merge(p.getUUID(), 1, Integer::sum);
            if (g.kind.look.equals("forja") && n % 20 == 10) p.igniteForSeconds(2);   // she is an oven
            if (n < (g.kind.look.equals("forja") ? 70 : 55) || g.vulnerable()) continue;
            close.put(p.getUUID(), 0);
            Vec3 out = new Vec3(p.getX() - g.getX(), 0, p.getZ() - g.getZ());
            g.strike(p, 0.45f, out.lengthSqr() < 0.01 ? g.turned(0, 0, 16) : out.normalize(), 1.9f, 0.55f, false, false);
            ring(level, p.position().add(0, 0.2, 0), g.kind.look.equals("forja") ? ParticleTypes.FLAME : g.kind.look.equals("pedra") ? ParticleTypes.REVERSE_PORTAL : ParticleTypes.CLOUD, 1.2, 26);
        }
    }

    /** What is on its way down. */
    private void dues(ServerLevel level) {
        for (var it = dues.iterator(); it.hasNext(); ) {
            Due d = it.next();
            int left = d.when - g.tickCount;
            ParticleOptions what = d.hot ? ParticleTypes.FLAME : new BlockParticleOption(ParticleTypes.BLOCK, Blocks.STONE_BRICKS.defaultBlockState());
            if (left > 0) {
                double a = g.tickCount * 0.5, h = left * 0.9;
                for (int i = 0; i < 3; i++) level.sendParticles(d.hot ? ParticleTypes.SMALL_FLAME : ParticleTypes.CRIT, d.at.x + Math.cos(a + i * 2.1) * d.round, d.at.y + 0.1, d.at.z + Math.sin(a + i * 2.1) * d.round, 1, 0, 0, 0, 0);
                level.sendParticles(what, d.at.x, d.at.y + h, d.at.z, 8, 0.3, 0.3, 0.3, 0.01);
                if (d.hot) level.sendParticles(ParticleTypes.LAVA, d.at.x, d.at.y + h, d.at.z, 1, 0.1, 0.1, 0.1, 0);
                continue;
            }
            it.remove();
            level.sendParticles(what, d.at.x, d.at.y + 0.3, d.at.z, 46, d.round * 0.4, 0.3, d.round * 0.4, 0.14);
            level.sendParticles(d.hot ? ParticleTypes.LAVA : ParticleTypes.DUST_PLUME, d.at.x, d.at.y + 0.2, d.at.z, 12, d.round * 0.4, 0.1, d.round * 0.4, 0.04);
            says(level, d.at, d.hot ? "fogo" : "baque", 1.1f, d.hot ? 0.8f : 1.1f);
            for (Player p : g.near(40)) {
                if (Math.hypot(p.getX() - d.at.x, p.getZ() - d.at.z) > d.round + 0.3 || Math.abs(p.getY() - d.at.y) > 2.6) continue;
                g.strike(p, d.harm, p.position().subtract(d.at), 0.5f, 0.35f, false, false);
                if (d.hot) p.igniteForSeconds(4);
            }
            if (d.hot) g.fire(d.at.x, d.at.z, 80);
        }
    }

    private void falls(Vec3 at, int in, float round, float harm, boolean hot) { if (dues.size() < 24) dues.add(new Due(floor(at), g.tickCount, g.tickCount + in, round, harm, hot)); }

    /** The ground under there, as they stand on it. */
    private Vec3 floor(Vec3 at) {
        BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos();
        for (int y = Mth.floor(at.y + 0.5); y > at.y - 8; y--) {
            var shape = g.level().getBlockState(b.set(Mth.floor(at.x), y - 1, Mth.floor(at.z))).getCollisionShape(g.level(), b);
            if (!shape.isEmpty()) return new Vec3(at.x, y - 1 + shape.max(net.minecraft.core.Direction.Axis.Y), at.z);
        }
        return at;
    }

    private void says(ServerLevel level, Vec3 at, String voice, float loud, float pitch) {
        SoundEvent s = Guardians.heard(voice);
        if (s != null) level.playSound(null, at.x, at.y, at.z, s, SoundSource.HOSTILE, loud, pitch);
    }

    private static void ring(ServerLevel level, Vec3 at, ParticleOptions what, double round, int n) {
        for (int i = 0; i < n; i++) {
            double a = Math.PI * 2 * i / n;
            level.sendParticles(what, at.x + Math.cos(a) * round, at.y, at.z + Math.sin(a) * round, 1, 0, 0.05, 0, 0.01);
        }
    }

    private boolean sees(Vec3 from, Vec3 to) {
        return g.level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, g)).getType() == HitResult.Type.MISS;
    }

    private void mark(Player p, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> what, ResourceLocation id, double much) {
        var a = p.getAttribute(what);
        if (a == null) return;
        var was = a.getModifier(id);
        if (was != null && Math.abs(was.amount() - much) < 0.04) return;
        a.removeModifier(id);
        if (Math.abs(much) > 0.01) a.addTransientModifier(new AttributeModifier(id, much, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        if (!held.contains(p)) held.add(p);
    }

    private static void frees(Player p) {
        var a = p.getAttribute(Attributes.GRAVITY);
        if (a != null) a.removeModifier(WEIGHS);
        a = p.getAttribute(Attributes.JUMP_STRENGTH);
        if (a != null) a.removeModifier(SEEN);
    }

    /** The fight is over, for one reason or the other: nobody carries anything of him away. */
    void rest() {
        held.forEach(Last::frees);
        held.clear();
        dues.clear();
        puts.clear();
        lifted.clear();
        close.clear();
        swallowed.clear();
        java.util.Arrays.fill(taught, 0);
        if (g.bond() != 0) g.bond(0);
        if (g.hard() != 0) g.hard(0);
    }

    // ---- the sky ---------------------------------------------------------------------------------------------------------------------------------------

    static final double PULLS = 15;                                                  // blocks from the star at which its weight is no longer felt

    private void sky(ServerLevel level, List<Player> near, float t) {
        String clip = g.clip().name;
        Vec3 star = g.place(pose, "star", new float[] {0, 150, -11});
        boolean out = clip.equals("quebra2") && t > 0.5f && t < g.clip().openTo + 0.3f;                // she went out: for a moment everything weighs what it should
        held.removeIf(p -> { if (near.contains(p) && p.distanceToSqr(g) < 23 * 23) return false; frees(p); return true; });
        for (Player p : near) {
            double d = Math.hypot(p.getX() - star.x, p.getZ() - star.z);
            double much = out ? 0 : g.kind == Guardian.Kind.FREE ? -0.48 : 0.85 * Math.max(0, 1 - d / PULLS);
            mark(p, Attributes.GRAVITY, WEIGHS, Math.round(much * 10) / 10.0);
            if (g.kind == Guardian.Kind.FREE) p.resetFallDistance();
        }
        for (Projectile a : level.getEntitiesOfClass(Projectile.class, new AABB(star, star).inflate(9))) {
            if (!(a.getOwner() instanceof Player who) || out) continue;
            Vec3 to = star.subtract(a.position());
            double d = to.length();
            if (d < 2.9) {
                level.sendParticles(ParticleTypes.END_ROD, a.getX(), a.getY(), a.getZ(), 8, 0.2, 0.2, 0.2, 0.04);
                if (swallowed.size() < 24) swallowed.add(who.getUUID());
                a.discard();
                continue;
            }
            if (d > 7.5 || a instanceof AbstractArrow r && r.onGround()) continue;
            a.setDeltaMovement(a.getDeltaMovement().scale(0.93).add(to.normalize().scale(0.34 * (1 - d / 9))));
            a.hasImpulse = true;
        }
        if (!lifted.isEmpty()) for (Player p : near) {                               // the ground let go of them
            Double from = lifted.get(p.getUUID());
            if (from == null) continue;
            double rise = Mth.clamp((from + 4.6 - p.getY()) * 0.16, -0.05, 0.36);
            Vec3 v = p.getDeltaMovement();
            p.setDeltaMovement(v.x * 0.85, rise, v.z * 0.85);
            p.hurtMarked = true;
            p.resetFallDistance();
        }
        if (clip.equals("poco") && t > 0.9f && t < 2.5f) {                           // what is light goes first; who has a wall between them and the light does not go
            double k = Mth.lerp((t - 0.9) / 1.6, 0.05, 0.125);
            Vec3 down = new Vec3(star.x, g.getY() + 1, star.z);
            for (Player p : near) {
                double d = Math.hypot(p.getX() - star.x, p.getZ() - star.z);
                if (d > 17 || d < 1 || !sees(p.getEyePosition(), down.add(0, 1.5, 0)) && !sees(p.getEyePosition(), star)) continue;
                Vec3 to = down.subtract(p.position()).multiply(1, 0, 1).normalize();
                p.setDeltaMovement(p.getDeltaMovement().add(to.scale(k * (p.onGround() ? 1 : 0.6))));
                p.hurtMarked = true;
            }
            for (Entity e : level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new AABB(down, down).inflate(14))) e.setDeltaMovement(e.getDeltaMovement().add(down.subtract(e.position()).normalize().scale(0.09)));
        }
    }

    // ---- the eye ---------------------------------------------------------------------------------------------------------------------------------------

    /** How much she would rather look at them: who looks her in the eye, and who thinks that far is safe. */
    float drawn(Player p) {
        if (!g.kind.look.equals("pedra")) return 1;
        Vec3 eye = g.getEyePosition(), to = eye.subtract(p.getEyePosition()).normalize();
        return (p.getViewVector(1).dot(to) > 0.965 ? 2.4f : 1) * (float) (1 + Math.min(20, p.distanceTo(g)) / 26);
    }

    private void stone(ServerLevel level, List<Player> near, float t) {
        String clip = g.clip().name;
        Vec3 eye = g.place(pose, "iris", new float[] {0, 112, 16});
        Player under = null;
        if (g.kind == Guardian.Kind.STONE && !clip.startsWith("que") && !clip.equals("desperta") && g.target() != null && g.target().distanceToSqr(g) < 34 * 34 && Math.abs(g.side(g.target().position())) < 70 && sees(eye, g.target().getEyePosition())) under = g.target();
        for (var it = held.iterator(); it.hasNext(); ) { Player p = it.next(); if (p != under) { frees(p); it.remove(); } }
        if (under != null && !clip.equals("olhar")) {                                // her eye is a weight: on one of them at a time
            if (g.tickCount % 5 == 0) under.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 14, near.size() > 1 ? 1 : 0, true, false, false), g);
            mark(under, Attributes.JUMP_STRENGTH, SEEN, near.size() > 1 ? -0.35 : -0.15);
        }
        if (clip.equals("olhar") && g.target() != null) burns(level, eye, t);
        if (clip.equals("horizonte")) sweeps(level, near, t);
        if (clip.equals("jaula") && g.bond() > 0) cages(level, t);
        for (var it = puts.iterator(); it.hasNext(); ) {                             // what they built against her goes back to who built it
            Put q = it.next();
            if (q.when > g.tickCount) continue;
            it.remove();
            hurls(level, q);
        }
    }

    /** Where she looks the ground burns: it goes after them a little slower than a run, and stone stops it. */
    private void burns(ServerLevel level, Vec3 eye, float t) {
        Player p = g.target();
        if (t < 1.0f) {
            double a = g.tickCount * 0.01 + 1.3;
            look = p.position().add(Math.cos(a) * 5.5, 0, Math.sin(a) * 5.5);
            g.aim(look);
            return;
        }
        if (t > 3.05f) return;
        Vec3 to = p.position().subtract(look);
        double step = 0.235 + 0.05 * g.fury() + 0.02 * Math.min(1, (t - 1) / 2);
        look = look.add(to.lengthSqr() < step * step ? to : to.normalize().scale(step));
        g.aim(look);
        if (t < 1.15f) return;
        HitResult wall = level.clip(new ClipContext(eye, look.add(0, 0.3, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, g));
        Vec3 end = wall.getLocation();
        if (g.tickCount % 3 == 0) g.fire(end.x, end.z, 50);
        for (Player q : g.near(36)) {
            if (q.position().add(0, 0.6, 0).distanceTo(end) > 1.5 || felt.getOrDefault(q.getUUID(), 0) > g.tickCount) continue;
            felt.put(q.getUUID(), g.tickCount + 11);
            g.strike(q, 0.5f, to, 0.2f, 0.1f, false, false);
            q.igniteForSeconds(3);
        }
    }

    /** The line of light that goes all around. Behind one of her own slabs, or behind stone, it does not find anybody. */
    private void sweeps(ServerLevel level, List<Player> near, float t) {
        if (t < 1.55f || t > 3.9f) return;
        Vec3 from = new Vec3(g.getX(), g.getY(), g.getZ()), end = g.place(pose, "fim", new float[] {0, 0, 0});
        if (end.y < g.getY() - 20) return;
        double way = Mth.atan2(end.z - from.z, end.x - from.x);
        for (Player p : near) {
            double dx = p.getX() - from.x, dz = p.getZ() - from.z, d = Math.hypot(dx, dz);
            if (d > 18 || Math.abs(p.getY() - g.getY()) > 3 || Math.abs(Mth.wrapDegrees((Mth.atan2(dz, dx) - way) * Mth.RAD_TO_DEG)) * Mth.DEG_TO_RAD * d > 0.9 || felt.getOrDefault(p.getUUID(), 0) > g.tickCount) continue;
            boolean safe = !sees(new Vec3(from.x, p.getEyeY() - 0.5, from.z), p.getEyePosition().add(0, -0.5, 0));
            for (String n : Blow.SLAB) {
                if (safe) break;
                int o = Motion.BONES + g.motion.bone(n) * 7;
                Vec3 s = g.position().add(g.turned(pose[o], pose[o + 1], pose[o + 2]));
                double sx = s.x - from.x, sz = s.z - from.z, along = (sx * dx + sz * dz) / Math.max(d, 0.1);
                safe = s.y - g.getY() < 4 && along > 1 && along < d - 0.3 && Math.abs(sx * dz - sz * dx) / Math.max(d, 0.1) < 1.15;
            }
            if (safe) continue;
            felt.put(p.getUUID(), g.tickCount + 24);
            g.strike(p, 1.35f, new Vec3(-Math.sin(way), 0, Math.cos(way)), 1.3f, 0.45f, true, true);
        }
    }

    /** One of them, alone, between slabs that come closer. Who is outside can break one. */
    private void cages(ServerLevel level, float t) {
        if (!(level.getEntity(g.bond()) instanceof Player p) || !p.isAlive() || t > 2.5f) { g.bond(0); return; }
        Vec3 c = g.aim();
        double r = Mth.lerp(Mth.clamp((t - 0.7) / 1.6, 0, 1), 2.9, 1.1), dx = p.getX() - c.x, dz = p.getZ() - c.z, d = Math.hypot(dx, dz);
        if (d > 7) { g.bond(0); return; }
        if (d > r) {
            p.setDeltaMovement(-dx / d * Math.min(0.5, (d - r) * 0.5 + 0.08), Math.min(0, p.getDeltaMovement().y), -dz / d * Math.min(0.5, (d - r) * 0.5 + 0.08));
            p.hurtMarked = true;
        }
    }

    /** Somebody set a block down while she was awake. */
    void built(BlockPos at, Player who) { if (g.kind.look.equals("pedra") && g.awake() && puts.size() < 12) puts.add(new Put(at.immutable(), g.tickCount + 34, who.getUUID())); }

    private void hurls(ServerLevel level, Put q) {
        BlockState s = level.getBlockState(q.at);
        if (s.isAir() || s.getDestroySpeed(level, q.at) < 0 || s.hasBlockEntity() || !net.neoforged.neoforge.event.EventHooks.canEntityGrief(level, g)) return;
        Player p = level.getPlayerByUUID(q.who);
        level.destroyBlock(q.at, true, g);                                           // the block itself stays with whoever placed it: only its likeness flies
        if (p == null || !g.foe(p) || p.distanceToSqr(g) > 40 * 40) return;
        Vec3 from = Vec3.atBottomCenterOf(q.at), to = Guardian.ahead(p, 0.6f).subtract(from);
        FallingBlockEntity f = FallingBlockEntity.fall(level, q.at, s);
        f.disableDrop();
        f.setDeltaMovement(to.x / 14, 0.34 + Math.max(0, to.y) * 0.05, to.z / 14);
        f.hurtMarked = true;
        falls(from.add(to), 14, 1.6f, 0.7f, false);
        says(level, from, "parte", 1.2f, 0.9f);
    }

    // ---- the heart -------------------------------------------------------------------------------------------------------------------------------------

    private void forge(ServerLevel level, List<Player> near, float t) {
        String clip = g.clip().name;
        if (g.kind == Guardian.Kind.BARE && g.clip().loop && level.getGameTime() % 40 == 0) g.let(Wave.beat(g));
        if (clip.equals("chave") && g.bond() > 0) {
            if (!(level.getEntity(g.bond()) instanceof Player p) || !p.isAlive() || t > 3.4f) g.bond(0);
            else if (t < 2.3f) {                                                     // the floor has them
                Vec3 to = g.aim().subtract(p.position());
                p.setDeltaMovement(to.x * 0.3, Math.min(0, p.getDeltaMovement().y), to.z * 0.3);
                p.hurtMarked = true;
            } else {                                                                 // and brings them to her
                Vec3 to = g.position().subtract(p.position()).multiply(1, 0, 1);
                double d = to.length();
                if (d < 6.2) g.bond(0);
                else {
                    p.setDeltaMovement(to.x / d * 0.95, p.onGround() ? 0.12 : p.getDeltaMovement().y, to.z / d * 0.95);
                    p.hurtMarked = true;
                    g.aim(p.position());
                }
            }
        }
        if (g.bond() < 0 && g.tickCount % 3 == 0) level.sendParticles(ParticleTypes.LAVA, g.aim().x, g.aim().y + 1, g.aim().z, 1, 0.3, 0.3, 0.3, 0);
        if (clip.equals("crescendo") && t > 1 && t < 6.1f && began - g.getHealth() > g.getMaxHealth() * 0.05f) {      // her heart loses the count
            g.breaks();
            tells(near, "comamigos_balance.forja.perdeu", ChatFormatting.GOLD);
            return;
        }
        if (g.tickCount % 100 == 0) learns(level, near);
    }

    private static final String[] KINDS = {"lamina", "peso", "flecha", "feitico", "fogo"};

    private static int sort(DamageSource s) {
        if (s.is(DamageTypeTags.IS_PROJECTILE)) return 2;
        if (s.is(DamageTypeTags.IS_FIRE) || s.is(DamageTypeTags.IS_EXPLOSION)) return 4;
        if (!s.isDirect() || s.is(net.minecraft.world.damagesource.DamageTypes.MAGIC) || s.is(net.minecraft.world.damagesource.DamageTypes.INDIRECT_MAGIC)
                || s.typeHolder().unwrapKey().map(k -> k.location().getNamespace().contains("spell") || k.location().getPath().contains("magic")).orElse(false)) return 3;
        ItemStack w = s.getWeaponItem();
        return w != null && (w.is(net.minecraft.tags.ItemTags.AXES) || w.is(net.minecraft.world.item.Items.MACE) || w.is(net.minecraft.tags.ItemTags.PICKAXES) || w.is(net.minecraft.tags.ItemTags.SHOVELS)) ? 1 : 0;
    }

    static final float HARDENED = 0.60f;                                             // what still goes through of what she has hardened against

    /** Every five seconds she hammers herself where it hurt the most. Whoever changes the way of hurting her finds her soft again. */
    private void learns(ServerLevel level, List<Player> near) {
        float all = 0;
        int most = 0;
        for (int i = 0; i < 5; i++) { all += taught[i]; if (taught[i] > taught[most]) most = i; }
        int was = g.hard() - 1, now = all < g.getMaxHealth() * 0.02f ? was : taught[most] > all * 0.5f ? most : taught[Math.max(0, was)] < all * 0.25f ? -1 : was;
        for (int i = 0; i < 5; i++) taught[i] *= 0.72f;
        if (now == was) return;
        g.hard(now + 1);
        if (now < 0) return;
        says(level, g.position().add(0, 6, 0), "ferro", 2f, 0.7f);
        tells(near, "comamigos_balance.forja.tempera." + KINDS[now], ChatFormatting.GOLD);
    }

    private static void tells(List<Player> near, String key, ChatFormatting colour) { for (Player p : near) p.displayClientMessage(Component.translatable(key).withStyle(colour), true); }

    // ---- what comes to him -----------------------------------------------------------------------------------------------------------------------------

    /** How much of this blow goes through. */
    float lets(DamageSource s, Entity part) {
        if (!g.kind.look.equals("forja")) return 1;
        float k = g.hard() > 0 && sort(s) == g.hard() - 1 ? HARDENED : 1;
        if (g.kind == Guardian.Kind.BARE && part instanceof Guardian.Limb l && l.of("maR")) k *= 1.35f;      // the heart is in that hand
        return k;
    }

    void took(DamageSource s, float much) { if (g.kind.look.equals("forja")) taught[sort(s)] += much; }

    /** The slab of the cage, the chain, or the heart that lies there beating: something that is not him, and that can be hit. */
    boolean hits(DamageSource s) {
        if (!(s.getEntity() instanceof Player who) || g.bond() == 0 || !(g.level() instanceof ServerLevel level)) return false;
        Vec3 at = g.aim();
        if (g.bond() < 0) {                                                          // sent back to who threw it
            g.bond(0);
            Vec3 to = g.position().add(0, 5, 0), v = to.subtract(at);
            for (int i = 0; i < 40; i++) level.sendParticles(i % 4 == 0 ? ParticleTypes.LAVA : ParticleTypes.FLAME, at.x + v.x * i / 40, at.y + 1 + v.y * i / 40 + 3 * Math.sin(Math.PI * i / 40), at.z + v.z * i / 40, 2, 0.1, 0.1, 0.1, 0.02);
            says(level, at, "ferro", 1.6f, 1.3f);
            says(level, to, "fogo", 2f, 0.7f);
            g.stagger(g.getMaxHealth() * 0.03f, who);
            return true;
        }
        boolean own = who.getId() == g.bond();
        int alone = g.near(30).size() > 1 ? 7 : 4;
        bound += own ? 1 : 3;
        says(level, at, "parte", 1f, 1.2f);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, (g.kind.look.equals("pedra") ? Blocks.OBSIDIAN : Blocks.CHAIN).defaultBlockState()), who.getX() * 0.5 + at.x * 0.5, at.y + 1.2, who.getZ() * 0.5 + at.z * 0.5, 24, 0.5, 0.6, 0.5, 0.1);
        if (bound < alone) return true;
        g.bond(0);
        says(level, at, "estaca", 1.6f, 0.8f);
        if (g.kind.look.equals("pedra")) g.lose(16);                                 // what was going to close has nothing to close on
        return true;
    }

    // ---- what the movement lets loose ------------------------------------------------------------------------------------------------------------------

    void event(ServerLevel level, Motion.Event e) {
        String clip = g.clip().name;
        List<Player> near = g.near(40);
        Vec3 at = g.spot(e);
        switch (e.kind()) {
            case "ergue" -> {
                for (Player p : near) if (p.distanceToSqr(g) < 13.5 * 13.5) lifted.put(p.getUUID(), p.getY());
            }
            case "baque" -> {
                if (clip.equals("peso")) for (Player p : near) {                     // and the ground takes them back. Who had a roof over them rose little, and falls little
                    Double from = lifted.remove(p.getUUID());
                    if (from == null) continue;
                    float h = (float) Mth.clamp(p.getY() - from, 0, 5);
                    Vec3 was = p.position();
                    g.strike(p, 0.25f + 0.27f * h, p.position().subtract(g.position()), 0.1f, 0, true, h > 2);
                    p.setDeltaMovement(0, -1.9, 0);
                    p.resetFallDistance();
                    p.hurtMarked = true;
                    level.sendParticles(ParticleTypes.DUST_PLUME, was.x, from + 0.2, was.z, 20, 0.5, 0.1, 0.5, 0.06);
                }
            }
            case "lasca" -> {
                for (Player p : near) if (Math.hypot(p.getX() - at.x, p.getZ() - at.z) < 2.1 && Math.abs(p.getY() - at.y) < 3) g.strike(p, 0.85f, p.position().subtract(at), 0.6f, 0.35f, false, false);
                for (Player p : near) if (p != g.target() && g.getRandom().nextInt(3) == 0) falls(Guardian.ahead(p, 0.7f), 15, 1.9f, 0.8f, false);      // there is enough sky for everybody
                for (int i = 0; i < 3 && !swallowed.isEmpty(); i++) gives(level, swallowed.removeFirst());
            }
            case "nova" -> {
                if (!clip.equals("poco")) return;
                for (Player p : near) {
                    double d = Math.hypot(p.getX() - at.x, p.getZ() - at.z);
                    if (d > 9 || Math.abs(p.getY() - g.getY()) > 7) continue;
                    g.strike(p, d < 5.5 ? 1.8f : 0.8f, p.position().subtract(at), 1.8f, 0.7f, d < 5.5, d < 5.5);
                }
                while (!swallowed.isEmpty()) gives(level, swallowed.removeFirst());
            }
            case "finca" -> {
                if (!clip.equals("jaula")) return;
                Player p = g.target();
                if (p == null || Math.hypot(p.getX() - at.x, p.getZ() - at.z) > 3.6) return;
                g.aim(floor(at));
                g.bond(p.getId());
                bound = 0;
            }
            case "fecha" -> {
                for (Player p : near) if (Math.hypot(p.getX() - at.x, p.getZ() - at.z) < 2.3 && Math.abs(p.getY() - at.y) < 3.5) g.strike(p, p.getId() == g.bond() ? 1.8f : 0.9f, p.position().subtract(at), 0.2f, 0.3f, true, true);
                g.bond(0);
            }
            case "treme" -> { if (g.target() != null) g.aim(floor(Guardian.ahead(g.target(), 0.3f))); }
            case "engole" -> {
                for (Player p : near) if (Math.hypot(p.getX() - g.getX(), p.getZ() - g.getZ()) < 3.1 && Math.abs(p.getY() - g.getY()) < 4) {
                    g.strike(p, 1.9f, p.position().subtract(g.position()), 0.9f, 1.1f, true, true);
                    g.heal(g.getMaxHealth() * 0.01f);                                // it had been an age
                }
            }
            case "entorna" -> {
                int n = 0;
                for (Player p : near) if (p.distanceToSqr(g) < 30 * 30 && n++ < 5) falls(Guardian.ahead(p, 0.6f), 11 + n * 2, 2.0f, 0.9f, true);
                for (; n < 5 && g.target() != null; n++) falls(g.target().position().add(g.getRandom().nextGaussian() * 4, 0, g.getRandom().nextGaussian() * 4), 12 + n * 2, 2.0f, 0.9f, true);
            }
            case "atira" -> { if (g.target() != null) g.aim(floor(Guardian.ahead(g.target(), 0.7f))); }
            case "jorro" -> { if (clip.equals("tenaz")) { g.bond(-1); bound = 0; } }
            case "explode" -> {
                if (g.bond() >= 0) return;
                g.bond(0);
                for (Player p : near) {
                    double d = p.position().distanceTo(g.aim());
                    if (d > 5.5 || !sees(g.aim().add(0, 1, 0), p.getEyePosition())) continue;
                    g.strike(p, d < 3.2 ? 1.6f : 0.8f, p.position().subtract(g.aim()), 1.4f, 0.6f, true, d < 3.2);
                    p.igniteForSeconds(4);
                }
                for (int i = 0; i < 6; i++) g.fire(g.aim().x + g.getRandom().nextGaussian() * 2, g.aim().z + g.getRandom().nextGaussian() * 2, 90);
            }
            case "clique" -> {
                if (!clip.equals("chave")) return;
                Player far = null;
                for (Player p : near) if (p.distanceToSqr(g) < 30 * 30 && (far == null || p.distanceToSqr(g) > far.distanceToSqr(g))) far = p;
                if (far != null) g.aim(floor(far.position()));
            }
            case "correntes" -> {
                for (Player p : near) if (Math.hypot(p.getX() - g.aim().x, p.getZ() - g.aim().z) < 1.9 && Math.abs(p.getY() - g.aim().y) < 2.5) {
                    g.bond(p.getId());
                    bound = 0;
                    g.chase(p);
                    g.strike(p, 0.25f, Vec3.ZERO, 0, 0, false, false);
                    break;
                }
            }
            case "fere" -> { if (clip.equals("esmaga") && g.getHealth() > g.getMaxHealth() * 0.02f) g.setHealth(g.getHealth() - g.getMaxHealth() * 0.004f); }      // it hurts both
            case "tomba" -> {
                if (!clip.equals("crescendo")) return;
                for (Player p : near) {
                    double d = p.distanceTo(g);
                    if (d > 13 || !sees(g.position().add(0, 5, 0), p.getEyePosition())) continue;
                    g.strike(p, d < 7 ? 2.4f : 1.3f, p.position().subtract(g.position()), 2.2f, 0.7f, true, d < 9);
                    p.igniteForSeconds(5);
                }
            }
            case "puxa" -> {                                                       // before she looks, two of them are where the other one was
                if (!clip.equals("olhar") || g.target() == null || g.getHealth() > g.getMaxHealth() * 0.78f || g.getRandom().nextInt(5) > 2) return;
                Player other = null;
                for (Player p : near) if (p != g.target() && p.distanceToSqr(g) < 30 * 30 && (other == null || p.distanceToSqr(g) < other.distanceToSqr(g))) other = p;
                if (other == null || g.target().isPassenger() || other.isPassenger()) return;
                Vec3 a = g.target().position(), b = other.position();
                g.target().teleportTo(b.x, b.y, b.z);
                other.teleportTo(a.x, a.y, a.z);
                for (Vec3 q : new Vec3[] {a, b}) {
                    level.sendParticles(ParticleTypes.REVERSE_PORTAL, q.x, q.y + 1, q.z, 60, 0.4, 0.8, 0.4, 0.08);
                    level.playSound(null, q.x, q.y, q.z, SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 1.2f, 0.6f);
                }
                Player was = other;
                g.chase(was);                                                     // she looks at the same place: who is there now did not expect it
            }
            default -> {}
        }
    }

    /** The star gives back what it was given. */
    private void gives(ServerLevel level, UUID to) {
        if (!(level.getPlayerByUUID(to) instanceof Player p) || !g.foe(p) || p.distanceToSqr(g) > 60 * 60) return;
        Vec3 from = g.place(pose, "star", new float[] {0, 150, -11}), way = p.getEyePosition().subtract(from);
        Arrow a = new Arrow(level, from.x, from.y, from.z, new ItemStack(net.minecraft.world.item.Items.ARROW), null);
        a.setOwner(g);
        a.pickup = AbstractArrow.Pickup.DISALLOWED;
        a.setBaseDamage(g.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.11);
        a.setGlowingTag(true);
        a.shoot(way.x, way.y + way.horizontalDistance() * 0.06, way.z, 2.4f, 3);
        level.addFreshEntity(a);
        level.playSound(null, from.x, from.y, from.z, SoundEvents.ARROW_SHOOT, SoundSource.HOSTILE, 1.5f, 0.6f);
    }

    // ---- what he prefers ------------------------------------------------------------------------------------------------------------------------------

    /** Under the ground on her way to somebody: seconds in which she is there and nowhere. */
    static boolean burrows(String look, String clip, float t) { return look.equals("pedra") && (clip.equals("engole") && t > 0.75f && t < 2.5f || clip.equals("furia") && t > 2.95f && t < 4.72f); }

    /** The instant at which she is already under them. */
    static float arrives(String clip) { return clip.equals("engole") ? 2.40f : 4.45f; }

    float taste(Blow b, Player p, int many) {
        double d = p.distanceTo(g);
        return switch (b.clip()) {
            case "olhar", "chave", "engole" -> (float) (0.6 + d / 14);
            case "jaula", "tenaz" -> many > 1 ? 1.5f : 0.8f;
            case "peso", "compasso", "horizonte", "tempestade" -> 0.7f + 0.35f * g.near(13).size();
            case "poco" -> g.near(17).size() > 1 ? 1.6f : 0.8f;
            case "lascas", "chuva" -> 1 + 0.12f * swallowed.size();
            case "crescendo" -> g.fury() > 0.7f ? 1.6f : 0.7f;
            case "alabarda", "sino", "foice", "espada" -> 1.5f;
            default -> 1;
        };
    }
}
