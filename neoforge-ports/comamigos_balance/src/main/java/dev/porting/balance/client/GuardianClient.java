package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.guardian.Guardian;
import dev.porting.balance.guardian.Guardians;
import dev.porting.balance.guardian.Motion;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * The guardians on the side of who sees: the sculpted body moved by the recorded movements, and the weight of them. A step is a thing that happens to the
 * place: the ground gives a jolt that fades with the distance, the dust (or the water) jumps, and the low sound of it arrives long before he is seen.
 */
public final class GuardianClient {
    private GuardianClient() {}

    public static void register(IEventBus modBus, IEventBus bus) {
        modBus.addListener(EntityRenderersEvent.RegisterRenderers.class, e -> {
            e.registerEntityRenderer(Guardians.KNIGHT.get(), Body::new);
            e.registerEntityRenderer(Guardians.RINGER.get(), Body::new);
        });
        bus.addListener(ViewportEvent.ComputeCameraAngles.class, GuardianClient::camera);
        Guardian.feel = GuardianClient::tick;
    }

    /** What this side keeps about each of them. */
    private static final class Shown {
        final float[] now, from, mix;
        Motion.Clip clip;
        int start = Integer.MIN_VALUE;
        float since, blend;                                                       // age of the body when the movement changed, seconds the change takes
        boolean had;
        float walked, walkedO, heard;                                             // seconds of the movement of his feet
        double x, z;
        float yaw, look, lookO, tilt, tiltO;
        final List<dev.porting.balance.guardian.Wave> waves = new ArrayList<>();  // what he let loose and still runs over the ground

        Shown(Motion m) {
            now = new float[m.width];
            from = new float[m.width];
            mix = new float[m.width];
        }
    }

    private static Shown shown(Guardian g) {
        if (g.shown instanceof Shown s) return s;
        Shown s = new Shown(g.motion);
        s.x = g.getX();
        s.z = g.getZ();
        s.yaw = g.getYRot();
        g.shown = s;
        return s;
    }

    private static boolean walking(Motion.Clip c) { return c.loop && c.floor > 0; }

    private static float time(Guardian g, Shown s, Motion.Clip c, float partial) {
        if (walking(c)) return Mth.lerp(partial, s.walkedO, s.walked);
        float t = g.time(partial);
        return c.loop ? t : c.stopped(t, c.name.startsWith("que"));               // the blows that break him and that kill him are always felt
    }

    private static float change(Motion.Clip to) {
        return to.name.startsWith("que") ? 0.10f : to.loop ? 0.45f : to.name.equals("desafio") || to.name.equals("juramento") || to.name.equals("cheia") ? 0.5f : 0.22f;
    }

    /** The pose of this frame: the movement he is in, coming out of the one he was in. */
    private static float[] pose(Guardian g, float partial) {
        Shown s = shown(g);
        Motion.Clip c = g.clip();
        float age = (g.tickCount + partial) / 20f;
        if (s.clip != c || s.start != g.startedAt()) {
            if (s.had) {
                System.arraycopy(s.mix, 0, s.from, 0, s.from.length);
                s.since = age;
                s.blend = change(c);
            }
            if (walking(c) && (s.clip == null || !walking(s.clip))) s.walked = s.walkedO = s.heard = 0;
            s.clip = c;
            s.start = g.startedAt();
        }
        g.motion.sample(c, time(g, s, c, partial), s.now);
        float w = s.blend <= 0 ? 1 : Mth.clamp((age - s.since) / s.blend, 0, 1);
        if (w < 1 && s.had) g.motion.blend(s.from, s.now, w * w * (3 - 2 * w), s.mix);
        else System.arraycopy(s.now, 0, s.mix, 0, s.now.length);
        s.had = true;
        return s.mix;
    }

    // ---- the weight ---------------------------------------------------------------------------------------------------------------------------------

    private static void tick(Guardian g) {
        Shown s = shown(g);
        Motion.Clip c = g.clip();
        double dx = g.getX() - s.x, dz = g.getZ() - s.z;
        float turn = Math.abs(Mth.wrapDegrees(g.getYRot() - s.yaw)) * Mth.DEG_TO_RAD;
        s.x = g.getX();
        s.z = g.getZ();
        s.yaw = g.getYRot();
        s.walkedO = s.walked;
        if (walking(c)) {                                                         // his feet go as far as he goes: they never slide
            double went = Math.sqrt(dx * dx + dz * dz);
            if (went < 4) s.walked += (float) Math.min((went * 16 + turn * 13) / c.floor, 0.12);
        }
        gaze(g, s);
        float to = walking(c) ? s.walked : g.time(0), at = walking(c) ? s.heard : to - 0.05f;
        if (s.clip == c || to < 0.06f) for (Motion.Event e : c.events) {
            if (c.loop) {
                float turns = Mth.floor((to - e.at()) / c.length) * c.length + e.at();
                if (turns > at && turns <= to && to > 0) happen(g, c, e);
            } else if (e.at() > at && e.at() <= to) happen(g, c, e);
        }
        if (to < 0.06f && at <= 0.001f && !c.loop) begins(g, c);
        s.heard = to;
        s.waves.removeIf(w -> !w.step(g.level()));
        for (var w : s.waves) wave(g, w);
        if (g.second() && !g.isDeadOrDying()) burns(g, s, c, to);
        if (c.name.startsWith("queda")) leaving(g, c, to);
        keepOut(g);
    }

    private static void gaze(Guardian g, Shown s) {
        s.lookO = s.look;
        s.tiltO = s.tilt;
        float yaw = 0, pitch = 0, much = g.clip().loop ? 1 : g.clip().name.startsWith("que") ? 0 : 0.35f;
        Entity who = g.gaze() == 0 || much == 0 ? null : g.level().getEntity(g.gaze());
        if (who != null) {
            Vec3 to = who.getEyePosition().subtract(g.getEyePosition());
            yaw = Mth.clamp(Mth.wrapDegrees((float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90 - g.getYRot()), -75, 75);
            pitch = Mth.clamp((float) (-Mth.atan2(to.y, to.horizontalDistance()) * Mth.RAD_TO_DEG), -20, 40);
            boolean ringer = g.kind == Guardian.Kind.RINGER;
            yaw = Mth.clamp(yaw, ringer ? -24 : -55, ringer ? 24 : 55) * much;
            pitch = (ringer ? Mth.clamp(pitch * 0.4f, -6, 8) : Mth.clamp(pitch * 0.7f, -10, 22)) * much;
        }
        s.look += Mth.clamp((yaw - s.look) * 0.16f, -5, 5);
        s.tilt += Mth.clamp((pitch - s.tilt) * 0.16f, -3, 3);
    }

    /** Nobody stands inside him: who tries is taken out by the side of whoever plays. */
    private static void keepOut(Guardian g) {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p == null || p.isSpectator() || p.noPhysics || p.isPassenger() || p.getAbilities().flying || p.getY() > g.getY() + 3.6 || p.getY() < g.getY() - 1.5 || p.distanceToSqr(g) > 36) return;
        float r = g.getYRot() * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(r), fz = Mth.cos(r), least = g.kind.girth + p.getBbWidth() / 2, px = 0, pz = 0;
        for (float o : g.kind.trunk) {
            double dx = p.getX() - g.getX() - fx * o, dz = p.getZ() - g.getZ() - fz * o, d = Math.sqrt(dx * dx + dz * dz);
            if (d >= least) continue;
            if (d < 0.01) { dx = fz; dz = -fx; d = 1; }
            double k = (least - d) / d;
            if (k * d > Math.sqrt(px * px + pz * pz)) { px = dx * k; pz = dz * k; }
        }
        double l = Math.sqrt(px * px + pz * pz);
        if (l < 1e-4) return;
        double nx = px / l, nz = pz / l, out = Math.min(0.32, l * 0.5);
        Vec3 v = p.getDeltaMovement();
        double in = v.x * nx + v.z * nz;
        if (in < out) p.setDeltaMovement(v.x + nx * (out - in), v.y, v.z + nz * (out - in));
    }

    private static void sound(Guardian g, double x, double y, double z, SoundEvent s, float volume, float pitch) {
        g.level().playLocalSound(x, y, z, s, SoundSource.HOSTILE, volume, pitch * (0.95f + g.getRandom().nextFloat() * 0.1f), false);
    }

    private static void happen(Guardian g, Motion.Clip c, Motion.Event e) {
        Vec3 at = g.position().add(g.turned(e.x(), e.y(), e.z()));
        double x = at.x, y = Math.max(at.y, g.getY()), z = at.z;
        float f = e.force();
        boolean knight = g.kind == Guardian.Kind.KNIGHT;
        shown(g).waves.addAll(dev.porting.balance.guardian.Wave.of(g, e));
        switch (e.kind()) {
            case "casco" -> {
                boolean run = f > 1.1f;
                sound(g, x, y, z, Guardians.HOOF.get(), run ? 2.2f : 1.7f, run ? 1.05f : 0.9f);
                sound(g, x, y, z, Guardians.FAR.get(), run ? 3.2f : 3.6f, run ? 1.35f : 1.15f);
                ground(g, x, z, run ? 9 : 6, run ? 0.16f : 0.09f);
                shake(at, run ? 0.42f : 0.55f, 26);
            }
            case "raspa" -> { sound(g, x, y, z, SoundEvents.GRAVEL_BREAK, 0.9f, 0.6f); ground(g, x, z, 5, 0.12f); }
            case "freia" -> { sound(g, x, y, z, SoundEvents.GRAVEL_BREAK, 1.3f, 0.5f); ground(g, x, z, 14, 0.2f); shake(at, 0.3f, 18); }
            case "pe" -> {
                boolean step = f > 2;
                float k = step ? 1 : 0.5f + f * 0.4f;
                sound(g, x, y, z, Guardians.STEP.get(), 2.4f * k, step ? 0.95f : 1.05f);
                sound(g, x, y, z, Guardians.FAR.get(), step ? 5f : 2.5f, 0.8f);
                ground(g, x, z, (int) (22 * k), 0.17f * k);
                shake(at, 1.25f * k, 36);
            }
            case "joelho", "mao" -> { sound(g, x, y, z, Guardians.STEP.get(), 2, 0.8f); ground(g, x, z, 18, 0.16f); shake(at, f, 26); }
            case "tremor" -> { sound(g, x, y, z, Guardians.CRASH.get(), 1.6f, 1.2f); sound(g, x, y, z, Guardians.FAR.get(), 3, 1); ground(g, x, z, 20, 0.2f); shake(at, 1.4f * f, 28); }
            case "esmaga", "baque", "punho", "lamina" -> {
                sound(g, x, y, z, Guardians.CRASH.get(), 3f, e.kind().equals("lamina") ? 1.15f : 0.9f);
                sound(g, x, y, z, Guardians.FAR.get(), 5f, 0.75f);
                if (e.kind().equals("lamina")) sound(g, x, y, z, Guardians.IRON.get(), 1.6f, 0.9f);
                if (e.kind().equals("baque")) sound(g, x, y, z, Guardians.BELL.get(), 4f, 0.8f);
                burst(g, x, z, e.kind().equals("baque") ? 60 : 44);
                shake(at, 2.6f * f, 34);
            }
            case "corte" -> sound(g, x, y, z, Guardians.CUT.get(), 2f, knight ? 1f : 0.7f);
            case "sai" -> sound(g, x, y, z, Guardians.CHAIN.get(), 1.8f, 0.9f);
            case "cai" -> { sound(g, x, y, z, Guardians.CRASH.get(), 1.6f, 1.25f); sound(g, x, y, z, Guardians.CHAIN.get(), 1.2f, 0.8f); ground(g, x, z, 18, 0.18f); shake(at, f, 22); }
            case "solta" -> { sound(g, x, y, z, knight ? Guardians.IRON.get() : Guardians.CHAIN.get(), 1.4f, 0.8f); if (knight) ground(g, x, z, 12, 0.2f); }
            case "finca" -> { sound(g, x, y, z, Guardians.IRON.get(), 1.8f, 0.75f); ground(g, x, z, 14, 0.15f); shake(at, 0.6f, 18); }
            case "golpe" -> { if (c.name.startsWith("que")) { sound(g, x, y, z, Guardians.IRON.get(), 2.4f, 0.7f); shake(at, 1.2f, 22); } }
            case "tine" -> sound(g, x, y, z, Guardians.BELL.get(), 0.5f + f * 0.9f, 1.02f);
            case "dobre" -> { sound(g, x, y, z, Guardians.BELL.get(), 7f, 0.72f); shake(at, 1.6f * f, 44); }
            case "sino" -> { sound(g, x, y, z, Guardians.BELL.get(), 6f, 0.62f); sound(g, x, y, z, Guardians.CRASH.get(), 3, 0.8f); burst(g, x, z, 50); shake(at, 3, 36); }
            case "dobre2" -> sound(g, x, y, z, Guardians.BELL.get(), 1.5f + f * 3, 0.62f);
            case "brasas", "some" -> sound(g, x, y, z, Guardians.EMBERS.get(), 3f, 1);
            case "acende" -> {                                                     // the fire of the tower comes down to the iron
                sound(g, x, y, z, Guardians.EMBERS.get(), 4f, 0.7f);
                sound(g, x, y, z, Guardians.HORN.get(), 5f, 0.8f);
                sound(g, x, y, z, SoundEvents.FIRECHARGE_USE, 2.5f, 0.6f);
                shake(at, 1.6f, 34);
                var r = g.getRandom();
                for (int i = 0; i < 90; i++) g.level().addParticle(ParticleTypes.FLAME, x + r.nextGaussian() * 0.25, y + r.nextDouble() * 14, z + r.nextGaussian() * 0.25, 0, -0.25 - r.nextDouble() * 0.2, 0);
            }
            case "roda", "brasa" -> { sound(g, x, y, z, SoundEvents.FIRECHARGE_USE, 2.2f, 0.7f); sound(g, x, y, z, Guardians.EMBERS.get(), 2f, 1.2f); }
            case "puxa" -> {                                                       // the water comes to fetch him
                sound(g, x, y, z, Guardians.WATER.get(), 4f, 0.6f);
                shake(at, 1.2f, 30);
                var r = g.getRandom();
                for (int i = 0; i < 160; i++) {
                    double a = r.nextDouble() * Math.PI * 2, d = 2.4 + r.nextDouble() * 1.4, h = r.nextDouble() * 4;
                    g.level().addParticle(i % 3 == 0 ? TEAL : ParticleTypes.SPLASH, g.getX() + Math.cos(a) * d, g.getY() + 0.3 + h, g.getZ() + Math.sin(a) * d, -Math.sin(a) * 0.3, 0.4, Math.cos(a) * 0.3);
                }
            }
            case "pancada" -> { sound(g, x, y, z, Guardians.CRASH.get(), 2.4f, 1.1f); sound(g, x, y, z, Guardians.CHAIN.get(), 3f, 0.7f); burst(g, x, z, 26); shake(at, 1.8f, 28); }
            default -> {}
        }
    }

    private static final net.minecraft.core.particles.DustParticleOptions TEAL = new net.minecraft.core.particles.DustParticleOptions(new Vector3f(0.36f, 0.80f, 0.76f), 1.6f);

    private static void begins(Guardian g, Motion.Clip c) {
        boolean change = c.name.equals(g.kind.change);
        if (!c.name.equals("desafio") && !change) return;
        Vec3 e = g.getEyePosition();
        if (change && g.kind == Guardian.Kind.KNIGHT) sound(g, e.x, e.y, e.z, SoundEvents.HORSE_DEATH, 2.5f, 0.5f);
        else if (g.kind == Guardian.Kind.KNIGHT) {
            sound(g, e.x, e.y, e.z, SoundEvents.HORSE_ANGRY, 2.5f, 0.55f);
            sound(g, e.x, e.y, e.z, Guardians.HORN.get(), 6f, 1);
        } else sound(g, e.x, e.y, e.z, Guardians.CALL.get(), 5f, 1);
    }

    /** Where the foot falls: the surface there, and what it is made of. */
    private record Floor(double y, ParticleOptions dust, boolean wet) {}

    private static Floor floor(Guardian g, double x, double z) {
        ClientLevel level = (ClientLevel) g.level();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int y = Mth.floor(g.getY()) + 2; y > Mth.floor(g.getY()) - 4; y--) {
            BlockState b = level.getBlockState(p.set(x, y, z));
            if (b.getFluidState().is(FluidTags.WATER) && !level.getFluidState(p.above()).is(FluidTags.WATER)) return new Floor(y + 0.9, ParticleTypes.SPLASH, true);
            var shape = b.getCollisionShape(level, p);
            if (!shape.isEmpty()) return new Floor(y + shape.max(net.minecraft.core.Direction.Axis.Y), new BlockParticleOption(ParticleTypes.BLOCK, b), false);
        }
        return new Floor(g.getY(), ParticleTypes.POOF, false);
    }

    private static void ground(Guardian g, double x, double z, int n, float force) {
        Floor f = floor(g, x, z);
        var r = g.getRandom();
        if (f.wet) {
            n *= 3;
            sound(g, x, f.y, z, Guardians.WATER.get(), 0.8f + force * 5, 0.9f);
        }
        for (int i = 0; i < n; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 0.25 + r.nextDouble() * 0.5, s = force * (0.5 + r.nextDouble());
            g.level().addParticle(f.dust, x + Math.cos(a) * d, f.y + 0.06, z + Math.sin(a) * d, Math.cos(a) * s * 6, force * (f.wet ? 2 : 9) * r.nextDouble(), Math.sin(a) * s * 6);
        }
    }

    private static void burst(Guardian g, double x, double z, int n) {
        ground(g, x, z, n, 0.34f);
        Floor f = floor(g, x, z);
        var r = g.getRandom();
        for (int i = 0; i < n / 5; i++) {
            double a = Math.PI * 2 * i / (n / 5);
            g.level().addParticle(f.wet ? ParticleTypes.SPLASH : ParticleTypes.DUST_PLUME, x + Math.cos(a) * 0.9, f.y + 0.15, z + Math.sin(a) * 0.9, Math.cos(a) * 0.14, 0.02 + r.nextDouble() * 0.04, Math.sin(a) * 0.14);
        }
    }

    /** What runs over the ground this instant: the toll of the bell, or fire. */
    private static void wave(Guardian g, dev.porting.balance.guardian.Wave w) {
        var rnd = g.getRandom();
        if (w.way != null) {
            for (int i = 0; i < 7; i++) {
                double u = rnd.nextDouble() * 2 - 1, r = w.last + (w.r - w.last) * rnd.nextDouble() - 0.5 * u * u, x = w.x + w.way.x * r + w.way.z * u * 0.9, z = w.z + w.way.z * r - w.way.x * u * 0.9;
                g.level().addParticle(i == 0 ? ParticleTypes.LAVA : ParticleTypes.FLAME, x, floor(g, x, z).y + 0.1, z, 0, 0.05 + 0.09 * (1 - u * u), 0);
            }
            return;
        }
        float r = w.r;
        int n = (int) (14 + r * 5);
        for (int i = 0; i < n; i++) {
            double a = Math.PI * 2 * (i + rnd.nextFloat()) / n, x = w.x + Math.cos(a) * r, z = w.z + Math.sin(a) * r;
            Floor f = floor(g, x, z);
            if (w.fire) { g.level().addParticle(ParticleTypes.FLAME, x, f.y + 0.12, z, Math.cos(a) * 0.06, 0.07, Math.sin(a) * 0.06); continue; }
            g.level().addParticle(f.dust, x, f.y + 0.08, z, Math.cos(a) * 1.4, f.wet ? 0.3 : 2.4, Math.sin(a) * 1.4);
            if (i % 5 == 0) g.level().addParticle(f.wet ? ParticleTypes.SPLASH : ParticleTypes.DUST_PLUME, x, f.y + 0.2, z, Math.cos(a) * 0.1, 0.02, Math.sin(a) * 0.1);
        }
        LocalPlayer p = Minecraft.getInstance().player;
        double d = p == null ? 99 : Math.hypot(p.getX() - w.x, p.getZ() - w.z);
        if (d <= r && d > w.last) shake(p.position(), w.fire ? 0.8f : 1.4f, 10);
    }

    /** In the second half the iron burns, and the water does not leave the other one. */
    private static void burns(Guardian g, Shown s, Motion.Clip c, float t) {
        var r = g.getRandom();
        if (g.kind == Guardian.Kind.KNIGHT) {
            if (c.name.equals("juramento") && t < 1.3f || !s.had) return;
            int bone = g.motion.bone("arma");
            for (int i = 0; i < 4; i++) {
                float[] p = g.motion.point(s.mix, bone, r.nextFloat() * 2 - 1, 54 + r.nextFloat() * 46, r.nextFloat() * 12 - 2);
                Vec3 at = g.position().add(g.turned(p[0], p[1], p[2]));
                g.level().addParticle(i == 0 ? ParticleTypes.FLAME : ParticleTypes.SMALL_FLAME, at.x, at.y, at.z, 0, 0.02, 0);
            }
        } else if (r.nextInt(2) == 0) {
            double a = r.nextDouble() * Math.PI * 2, d = 1 + r.nextDouble() * 1.9;
            g.level().addParticle(r.nextInt(3) == 0 ? ParticleTypes.SCULK_SOUL : TEAL, g.getX() + Math.cos(a) * d, g.getY() + r.nextDouble() * 4, g.getZ() + Math.sin(a) * d, 0, 0.05, 0);
            g.level().addParticle(ParticleTypes.FALLING_WATER, g.getX() + Math.cos(a) * 1.2, g.getY() + 2 + r.nextDouble() * 2.5, g.getZ() + Math.sin(a) * 1.2, 0, 0, 0);
        }
    }

    private static void leaving(Guardian g, Motion.Clip c, float t) {
        float from = g.kind == Guardian.Kind.KNIGHT ? 5.2f : 6.6f;
        if (t < from || t > c.length) return;
        var r = g.getRandom();
        for (int i = 0; i < 5; i++) {
            Vec3 at = g.position().add(g.turned((r.nextFloat() - 0.5f) * 40, 6 + r.nextFloat() * 60, (r.nextFloat() - 0.5f) * 50));
            g.level().addParticle(r.nextInt(3) == 0 ? ParticleTypes.WHITE_ASH : ParticleTypes.ASH, at.x, at.y, at.z, 0, 0.05, 0);
            if (i == 0) g.level().addParticle(g.kind == Guardian.Kind.KNIGHT ? ParticleTypes.SMALL_FLAME : ParticleTypes.SCULK_SOUL, at.x, at.y, at.z, 0, 0.04 + r.nextFloat() * 0.03, 0);
        }
    }

    // ---- the jolt of the ground ---------------------------------------------------------------------------------------------------------------------

    private record Jolt(long at, float force, float side) {}
    private static final List<Jolt> JOLTS = new ArrayList<>();

    private static void shake(Vec3 from, float force, float far) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null) return;
        double d = p.position().distanceTo(from);
        if (d >= far) return;
        float near = (float) (1 - d / far);
        float k = force * near * near * (p.onGround() ? 1 : 0.35f) * mc.options.screenEffectScale().get().floatValue();
        if (k < 0.02f || JOLTS.size() > 24) return;
        JOLTS.add(new Jolt(net.minecraft.Util.getMillis(), Math.min(k, 3.5f), p.getRandom().nextBoolean() ? 1 : -1));
        if (k > 0.35f && p.onGround()) {                                          // the grit at one's own feet jumps
            BlockState b = p.level().getBlockState(p.getOnPos());
            if (!b.isAir()) for (int i = 0; i < 4; i++) p.level().addParticle(new BlockParticleOption(ParticleTypes.BLOCK, b), p.getX() + p.getRandom().nextGaussian() * 1.3, p.getY() + 0.05, p.getZ() + p.getRandom().nextGaussian() * 1.3, 0, 0.8, 0);
        }
    }

    private static void camera(ViewportEvent.ComputeCameraAngles e) {
        if (JOLTS.isEmpty()) return;
        long now = net.minecraft.Util.getMillis();
        JOLTS.removeIf(j -> now - j.at > 900);
        float pitch = 0, roll = 0;
        for (Jolt j : JOLTS) {
            float t = (now - j.at) / 1000f, fade = (float) Math.exp(-6.5 * t);
            pitch += j.force * fade * Mth.sin(t * 34) * 0.9f;                     // down first, and back
            roll += j.force * fade * Mth.sin(t * 23) * 0.35f * j.side;
        }
        e.setPitch(e.getPitch() + Mth.clamp(pitch, -5, 5));
        e.setRoll(e.getRoll() + Mth.clamp(roll, -2.5f, 2.5f));
    }

    // ---- the body -------------------------------------------------------------------------------------------------------------------------------------

    private static final Map<Guardian.Kind, GuardianMesh> MESHES = new EnumMap<>(Guardian.Kind.class);

    static final class Body extends EntityRenderer<Guardian> {
        private static final ResourceLocation[] LOOK = {look("cavaleiro"), look("sineiro")};
        private float[] bones = new float[0];

        Body(EntityRendererProvider.Context c) {
            super(c);
            shadowRadius = 1.6f;
        }

        private static ResourceLocation look(String who) { return ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "textures/entity/guardian/" + who + ".png"); }

        @Override public ResourceLocation getTextureLocation(Guardian g) { return LOOK[g.kind.ordinal()]; }

        @Override protected boolean shouldShowName(Guardian g) { return false; }

        @Override public void render(Guardian g, float yaw, float partial, PoseStack stack, MultiBufferSource buffers, int light) {
            GuardianMesh mesh = MESHES.computeIfAbsent(g.kind, k -> GuardianMesh.read(k.look));
            if (!mesh.ready()) return;
            Motion m = g.motion;
            float[] pose = pose(g, partial);
            Shown s = shown(g);
            int count = m.bones.length + m.nodes;
            if (bones.length < count * 12) bones = new float[count * 12];
            GuardianMesh.bones(m, pose, Mth.lerp(partial, s.lookO, s.look), Mth.lerp(partial, s.tiltO, s.tilt), bones);
            stack.pushPose();
            stack.mulPose(com.mojang.math.Axis.YP.rotationDegrees(-Mth.rotLerp(partial, g.yRotO, g.getYRot())));
            stack.scale(1 / 16f, 1 / 16f, 1 / 16f);
            Matrix4f at = stack.last().pose();
            Matrix3f turn = new Matrix3f(stack.last().normal());
            shadowStrength = 1 - Mth.clamp(pose[Motion.GONE] * 1.3f, 0, 1);
            boolean shadow = TakenClient.shadows(), flat = com.mojang.blaze3d.systems.RenderSystem.getProjectionMatrix().m33() != 0;
            double far = entityRenderDispatcher.camera == null ? 0 : entityRenderDispatcher.distanceToSqr(g);
            GuardianMesh.Shape shape = shadow || !flat && far > 28 * 28 ? mesh.far : mesh.near;
            Vector3f eye = null;
            if (!shadow && !flat) eye = new Matrix4f(at).invert().transformPosition(new Vector3f());   // the eye, as he sees it: what is turned away is not drawn
            int overlay = OverlayTexture.pack(OverlayTexture.u(0), OverlayTexture.v(g.hurtTime > 6 && !g.isDeadOrDying()));
            VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(g)));
            shape.draw(out, at, turn, bones, eye, light, overlay, pose[Motion.EYES], pose[Motion.GONE], g.kind == Guardian.Kind.KNIGHT);
            if (!shadow) trail(g, partial, at, buffers);
            stack.popPose();
            super.render(g, yaw, partial, stack, buffers, light);
        }

        /** The air the weapon opens, while it is fast. */
        private void trail(Guardian g, float partial, Matrix4f at, MultiBufferSource buffers) {
            Motion.Clip c = g.clip();
            Shown s = shown(g);
            if (c.trailTo <= 0 || s.clip != c) return;
            float t = time(g, s, c, partial);
            if (t < c.trailFrom || t > c.trailTo + 0.13f) return;
            boolean knight = g.kind == Guardian.Kind.KNIGHT;
            int bone = g.motion.bone(knight ? "arma" : "tongue"), n = 11;
            float y0 = knight ? 66 : 38, y1 = knight ? 99 : 21, zz = knight ? 2 : 0;
            VertexConsumer out = buffers.getBuffer(RenderType.lightning());
            float[] p = new float[g.motion.width], a = null, b = null;
            float end = Mth.clamp((c.trailTo + 0.13f - t) / 0.13f, 0, 1);
            float[] root = null;
            int last = 0;
            for (int i = 0; i < n; i++) {
                float u = t - i * 0.013f;
                if (u < c.trailFrom) break;
                g.motion.sample(c, u, p);
                if (root == null) root = new float[] {p[0], p[1]};
                float ox = p[0] - root[0], oz = p[1] - root[1];
                float[] q = g.motion.point(p, bone, 0, y0, zz), r = g.motion.point(p, bone, 0, y1, zz);
                q[0] += ox; r[0] += ox; q[2] += oz; r[2] += oz;
                float fade = 1 - i / (float) (n - 1);
                int alpha = (int) (74 * fade * fade * end);
                if (a != null) {
                    int red = knight ? 214 : 150, green = knight ? 206 : 196, blue = 190;
                    out.addVertex(at, a[0], a[1], a[2]).setColor(red, green, blue, last / 4);
                    out.addVertex(at, b[0], b[1], b[2]).setColor(red, green, blue, last);
                    out.addVertex(at, r[0], r[1], r[2]).setColor(red, green, blue, alpha);
                    out.addVertex(at, q[0], q[1], q[2]).setColor(red, green, blue, alpha / 4);
                }
                a = q;
                b = r;
                last = alpha;
            }
        }
    }
}
