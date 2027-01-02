package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.porting.balance.guardian.Guardian;
import dev.porting.balance.guardian.Motion;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** The three last guardians on the side of who sees: falling sky, a look that burns, a forge that beats. What is not made of bones is drawn here. */
final class LastClient {
    private LastClient() {}

    private static final DustParticleOptions VIOLET = new DustParticleOptions(new Vector3f(0.44f, 0.30f, 0.78f), 1.7f), STAR = new DustParticleOptions(new Vector3f(0.98f, 0.86f, 0.58f), 1.5f);
    private static final Map<String, Block> MADE = Map.of("atlante", Blocks.DEEPSLATE_TILES, "pedra", Blocks.OBSIDIAN, "forja", Blocks.ANVIL);

    private static void ring(Guardian g, Vec3 at, ParticleOptions what, double r, double speed, double up, int n) {
        for (int i = 0; i < n; i++) {
            double a = Math.PI * 2 * i / n, c = Math.cos(a), s = Math.sin(a);
            g.level().addParticle(what, at.x + c * r, at.y, at.z + s * r, c * speed, up, s * speed);
        }
    }

    /** Everything around goes to that point. */
    private static void drawn(Guardian g, Vec3 to, ParticleOptions what, double far, int n) {
        var r = g.getRandom();
        for (int i = 0; i < n; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = far * (0.35 + 0.65 * r.nextDouble()), x = g.getX() + Math.cos(a) * d, z = g.getZ() + Math.sin(a) * d, y = g.getY() + 0.2 + r.nextDouble() * 2;
            g.level().addParticle(what, x, y, z, (to.x - x) * 0.08, (to.y - y) * 0.06, (to.z - z) * 0.08);
        }
    }

    private static void sparks(Guardian g, double x, double y, double z, int n, double force) {
        var r = g.getRandom();
        for (int i = 0; i < n; i++) g.level().addParticle(i % 5 == 0 ? ParticleTypes.LAVA : ParticleTypes.FLAME, x, y, z, r.nextGaussian() * force, Math.abs(r.nextGaussian()) * force, r.nextGaussian() * force);
    }

    static void happen(Guardian g, Motion.Clip c, Motion.Event e, Vec3 at, float f) {
        double x = at.x, y = Math.max(at.y, g.getY()), z = at.z;
        ParticleOptions crumb = GuardianClient.crumb(MADE.get(g.kind.look));
        boolean forge = g.kind.look.equals("forja"), stone = g.kind.look.equals("pedra");
        switch (e.kind()) {
            case "passo" -> { GuardianClient.ground(g, x, z, (int) (20 * f), 0.18f); GuardianClient.shake(at, 1.15f * f, 40); }
            case "punho" -> { GuardianClient.ground(g, x, z, (int) (16 * f), 0.18f); GuardianClient.shake(at, 1.1f * f, 34); }
            case "pisa", "baque", "martelo", "palma" -> {
                boolean soft = f < 0.8f;
                if (soft) { GuardianClient.ground(g, x, z, 8, 0.12f); GuardianClient.shake(at, 0.4f, 20); return; }
                GuardianClient.burst(g, x, z, (int) (46 * f));
                GuardianClient.shake(at, 2.4f * f, 42);
                if (forge && g.second()) sparks(g, x, g.getY() + 0.4, z, 24, 0.16);
            }
            case "desaba", "nova", "tomba", "espeta", "fecha" -> {
                GuardianClient.burst(g, x, z, (int) (70 * f));
                GuardianClient.throwsUp(g, crumb, x, y + 0.3, z, 26, 0.9, 5);
                if (!stone) sparks(g, x, y + 0.6, z, (int) (22 * f), 0.22);
                if (e.kind().equals("nova")) {
                    g.level().addParticle(ParticleTypes.FLASH, x, y + 1, z, 0, 0, 0);
                    ring(g, new Vec3(x, y + 0.6, z), ParticleTypes.END_ROD, 0.8, 0.55, 0.02, 48);
                }
                GuardianClient.shake(at, 3.0f * f, 52);
            }
            case "lasca" -> { GuardianClient.burst(g, x, z, 34); GuardianClient.throwsUp(g, crumb, x, y + 0.2, z, 12, 0.5, 4); sparks(g, x, y + 0.4, z, 8, 0.14); GuardianClient.shake(at, 1.3f, 26); }
            case "rola" -> {
                GuardianClient.ground(g, x, z, 18, 0.24f);
                if (stone) GuardianClient.throwsUp(g, crumb, x, g.getY() + 0.4, z, 8, 1.4, 3);
                else sparks(g, x, y + 0.3, z, 6, 0.1);
                GuardianClient.shake(at, 1.1f * f, 26);
            }
            case "ergue" -> {                                                       // the ground lets go of everything
                for (int i = 0; i < 90; i++) {
                    double a = g.getRandom().nextDouble() * Math.PI * 2, d = Math.sqrt(g.getRandom().nextDouble()) * 13;
                    g.level().addParticle(i % 3 == 0 ? STAR : ParticleTypes.DUST_PLUME, g.getX() + Math.cos(a) * d, g.getY() + 0.2, g.getZ() + Math.sin(a) * d, 0, 0.22, 0);
                }
                GuardianClient.shake(g.position(), 1.6f, 40);
            }
            case "casca", "caem" -> { GuardianClient.throwsUp(g, crumb, x, y, z, 60, 1.6, 4); GuardianClient.shake(at, 2f * f, 44); }
            case "pedra", "mexe" -> GuardianClient.throwsUp(g, crumb, x, y, z, (int) (7 * f), 0.8, 1);
            case "estala", "racha" -> { GuardianClient.throwsUp(g, crumb, x, y, z, (int) (34 * f), 1.1, 4); GuardianClient.shake(at, 1.7f * f, 38); if (y < g.getY() + 1) GuardianClient.burst(g, x, z, 40); }
            case "brado" -> {
                ring(g, at, forge ? ParticleTypes.FLAME : stone ? VIOLET : STAR, 1.2, 0.5, 0.03, 44);
                GuardianClient.shake(at, 1.9f * f, 60);
            }
            case "pulso" -> { ring(g, new Vec3(g.getX(), g.getY() + 0.3, g.getZ()), ParticleTypes.REVERSE_PORTAL, 1.4, 0.7, 0.02, 64); GuardianClient.shake(at, 1.5f * f, 50); }
            case "puxa" -> { drawn(g, at, stone ? ParticleTypes.PORTAL : STAR, stone ? 9 : 15, (int) (60 * f)); GuardianClient.shake(at, 0.6f, 30); }
            case "raio" -> GuardianClient.shake(at, 0.9f * f, 34);
            case "morde" -> { GuardianClient.throwsUp(g, VIOLET, x, y, z, 14, 0.6, 0.1); GuardianClient.shake(at, 0.9f * f, 24); }
            case "treme" -> { Vec3 a = g.aim(); GuardianClient.ground(g, a.x, a.z, 30, 0.26f); ring(g, a.add(0, 0.2, 0), VIOLET, 2.6, 0, 0.04, 26); GuardianClient.shake(a, 1.5f, 24); }
            case "engole" -> { GuardianClient.burst(g, g.getX(), g.getZ(), 120); GuardianClient.throwsUp(g, crumb, g.getX(), g.getY() + 0.4, g.getZ(), 50, 1.6, 6); GuardianClient.shake(g.position(), 3.8f, 48); }
            case "bum" -> {                                                         // it is heard, and it is seen
                if (f > 0.65f) ring(g, at, ParticleTypes.SMALL_FLAME, 0.5, 0.09 * f, 0.01, 12);
                GuardianClient.shake(at, 0.5f * f, 26);
            }
            case "batida" -> { sparks(g, g.getX(), g.getY() + 0.5, g.getZ(), 14, 0.2); GuardianClient.shake(g.position(), 2.0f * f, 44); }
            case "malha" -> sparks(g, x, y, z, (int) (7 * f), 0.10);
            case "ronca", "apaga" -> { for (int i = 0; i < 14; i++) g.level().addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, x + g.getRandom().nextGaussian() * 0.8, y + 1, z + g.getRandom().nextGaussian() * 0.8, 0, 0.09, 0); }
            case "saca" -> { sparks(g, x, y, z, 30, 0.16); GuardianClient.shake(at, 0.8f, 24); }
            case "entorna", "pinga", "jorro" -> sparks(g, x, y + 0.2, z, 8, 0.1);
            case "explode" -> {
                Vec3 a = g.aim();
                sparks(g, a.x, a.y + 0.8, a.z, 90, 0.34);
                g.level().addParticle(ParticleTypes.EXPLOSION, a.x, a.y + 1, a.z, 0, 0, 0);
                GuardianClient.burst(g, a.x, a.z, 70);
                GuardianClient.shake(a, 3.4f, 40);
            }
            case "fere" -> { GuardianClient.burst(g, x, z, 56); sparks(g, x, g.getY() + 0.4, z, 34, 0.2); GuardianClient.shake(at, 2.4f * f, 40); }
            case "sino" -> { GuardianClient.burst(g, x, z, 64); sparks(g, x, g.getY() + 0.4, z, 30, 0.2); GuardianClient.shake(at, 3.2f, 48); }
            case "parte" -> { sparks(g, x, y, z, 26, 0.16); }
            case "raspa", "arrasta" -> { GuardianClient.ground(g, x, z, 9, 0.16f); if (g.second()) sparks(g, x, g.getY() + 0.15, z, 3, 0.05); GuardianClient.shake(at, 0.45f * f, 20); }
            case "arranca" -> { sparks(g, x, y, z, (int) (40 * f), 0.24); GuardianClient.shake(at, 2.2f * f, 44); }
            case "porta" -> { ring(g, at, ParticleTypes.REVERSE_PORTAL, 0.6, 0.4, 0.02, 60); GuardianClient.shake(at, 2.6f, 50); }
            case "golpe" -> { if (c.name.startsWith("que") || c.name.equals(g.kind.change)) { GuardianClient.shake(at, 1.5f, 28); GuardianClient.throwsUp(g, crumb, x, y, z, 24, 0.9, 3); } }
            default -> {}
        }
    }

    /** What goes on by itself, whatever movement he is in. */
    static void tick(Guardian g, Motion.Clip c, float t, float[] pose) {
        if (g.isDeadOrDying() && t > c.length * 0.6f) return;
        var r = g.getRandom();
        switch (g.kind.look) {
            case "atlante" -> {
                Vec3 star = g.position().add(g.turned(point(g, pose, "star", 0, 150, -11)[0], point(g, pose, "star", 0, 150, -11)[1], point(g, pose, "star", 0, 150, -11)[2]));
                if (r.nextInt(2) == 0) {                                            // the grit of the ground goes up to it
                    double a = r.nextDouble() * Math.PI * 2, d = 1 + r.nextDouble() * (g.second() ? 9 : 5);
                    double x = star.x + Math.cos(a) * d, z = star.z + Math.sin(a) * d;
                    g.level().addParticle(r.nextInt(3) == 0 ? STAR : ParticleTypes.WHITE_ASH, x, g.getY() + 0.3, z, (star.x - x) * 0.04, 0.14, (star.z - z) * 0.04);
                }
                if (r.nextInt(3) == 0) g.level().addParticle(ParticleTypes.SMALL_FLAME, star.x + r.nextGaussian(), star.y + r.nextGaussian(), star.z + r.nextGaussian(), 0, 0.01, 0);
            }
            case "pedra" -> {
                if (c.name.equals("olhar") && t > 1.15f && t < 3.05f || c.name.equals("horizonte") && t > 1.5f && t < 3.9f) {
                    Vec3[] b = beam(g, pose, c, t);
                    if (b != null) {
                        for (int i = 0; i < 7; i++) g.level().addParticle(i % 2 == 0 ? ParticleTypes.LARGE_SMOKE : VIOLET, b[1].x + r.nextGaussian() * 0.35, b[1].y + 0.1, b[1].z + r.nextGaussian() * 0.35, 0, 0.06, 0);
                        g.level().addParticle(ParticleTypes.LAVA, b[1].x, b[1].y + 0.1, b[1].z, 0, 0, 0);
                    }
                }
                if (g.tickCount % 2 == 0) { double a = r.nextDouble() * Math.PI * 2, d = 1.5 + r.nextDouble() * 4; g.level().addParticle(ParticleTypes.PORTAL, g.getX() + Math.cos(a) * d, g.getY() + 2 + r.nextDouble() * 6, g.getZ() + Math.sin(a) * d, 0, -0.4, 0); }
            }
            default -> {
                float[] h = point(g, pose, "coracao", 0, 92, 16);
                Vec3 heart = g.position().add(g.turned(h[0], h[1], h[2]));
                for (int i = 0, n = g.second() ? 1 + Math.round(3 * g.fury()) : 1; i < n; i++) {
                    g.level().addParticle(r.nextInt(4) == 0 ? ParticleTypes.LAVA : ParticleTypes.SMALL_FLAME, heart.x + r.nextGaussian() * 0.5, heart.y + r.nextGaussian() * 0.5, heart.z + r.nextGaussian() * 0.5, 0, 0.05, 0);
                }
                if (g.tickCount % 4 == 0) g.level().addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, g.getX() + r.nextGaussian() * 1.2, g.getY() + 9, g.getZ() + r.nextGaussian() * 1.2, 0, 0.07, 0);
            }
        }
    }

    /** What is left of him goes. */
    static void leaves(Guardian g, Motion.Clip c, float t) {
        if (t < c.length * 0.72f || t > c.length) return;
        var r = g.getRandom();
        for (int i = 0; i < 9; i++) {
            Vec3 at = g.position().add(g.turned((r.nextFloat() - 0.5f) * 90, r.nextFloat() * 70, (r.nextFloat() - 0.5f) * 90));
            g.level().addParticle(switch (g.kind.look) { case "atlante" -> i % 3 == 0 ? ParticleTypes.END_ROD : ParticleTypes.WHITE_ASH; case "pedra" -> i % 2 == 0 ? ParticleTypes.REVERSE_PORTAL : ParticleTypes.ASH; default -> i % 3 == 0 ? ParticleTypes.FLAME : ParticleTypes.LARGE_SMOKE; },
                    at.x, at.y, at.z, 0, 0.05 + r.nextFloat() * 0.05, 0);
        }
    }

    private static float[] point(Guardian g, float[] pose, String bone, float x, float y, float z) { return g.motion.point(pose, g.motion.bone(bone), x, y, z); }

    /** From her eye to where it burns; null while there is nothing. */
    private static Vec3[] beam(Guardian g, float[] pose, Motion.Clip c, float t) {
        float[] q = point(g, pose, "iris", 0, 112, 16);
        Vec3 from = g.position().add(g.turned(q[0], q[1], q[2])), to;
        if (c.name.equals("olhar")) to = g.aim();
        else {
            int o = Motion.BONES + g.motion.bone("fim") * 7;
            if (pose[o + 1] < -400) return null;
            to = g.position().add(g.turned(pose[o], pose[o + 1], pose[o + 2]));
        }
        if (to.distanceToSqr(from) > 60 * 60) return null;
        return new Vec3[] {from, g.level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, g)).getLocation()};
    }

    private static final ItemStack[] HEART = new ItemStack[1];

    /** The light of her eye, the chains, the heart that lies there. The stack is at his feet, not turned. */
    static void draw(Guardian g, float partial, float[] pose, PoseStack stack, MultiBufferSource buffers) {
        Motion.Clip c = g.clip();
        float t = g.time(partial);
        Vec3 me = new Vec3(Mth.lerp(partial, g.xOld, g.getX()), Mth.lerp(partial, g.yOld, g.getY()), Mth.lerp(partial, g.zOld, g.getZ()));
        if (g.kind.look.equals("pedra")) {
            if (c.name.equals("queda") && t > 12.5f) crack(g, t, pose[Motion.GONE], stack, buffers);
            boolean look = c.name.equals("olhar"), round = c.name.equals("horizonte");
            if (look && t > 0.55f && t < 3.1f || round && t > 1.45f && t < 3.95f) {
                Vec3[] b = beam(g, pose, c, t);
                if (b != null) {
                    float open = look ? Mth.clamp((t - 1.15f) / 0.12f, 0, 1) * Mth.clamp((3.1f - t) / 0.15f, 0, 1) : Mth.clamp((t - 1.45f) / 0.1f, 0, 1) * Mth.clamp((3.95f - t) / 0.15f, 0, 1);
                    float wide = open * (0.30f + 0.05f * Mth.sin(t * 50));
                    Vec3 a = b[0].subtract(me), z = b[1].subtract(me);
                    if (look && t < 1.2f) ray(stack, buffers, a, z, 0.02f, 150, 110, 235, 110);        // first a thread: who sees it has an instant
                    if (open > 0.02f) {
                        ray(stack, buffers, a, z, wide, 92, 60, 205, 120);
                        ray(stack, buffers, a, z, wide * 0.42f, 226, 216, 255, 230);
                    }
                }
            } else if (g.kind == Guardian.Kind.STONE && c.loop && g.gaze() != 0) {                       // whoever is under her eye sees it
                Entity who = g.level().getEntity(g.gaze());
                if (who instanceof Player p && p == Minecraft.getInstance().player && p.distanceToSqr(g) < 34 * 34) {
                    float[] q = point(g, pose, "iris", 0, 112, 16);
                    ray(stack, buffers, g.position().add(g.turned(q[0], q[1], q[2])).subtract(me), p.getPosition(partial).add(0, 0.9, 0).subtract(me), 0.012f, 130, 96, 220, 46);
                }
            }
        }
        if (g.kind.look.equals("forja") && g.bond() > 0 && g.level().getEntity(g.bond()) instanceof Player p) {
            Vec3 to = p.getPosition(partial).add(0, 1, 0).subtract(me);
            for (int i = 0; i < 5; i++) {                                                                 // out of the floor around them, and up to them
                double a = i * Math.PI * 2 / 5 + 0.35;
                chain(stack, buffers, g.aim().subtract(me).add(Math.cos(a) * 2.3, 0.05, Math.sin(a) * 2.3), to, t);
            }
            if (t > 2.25f) chain(stack, buffers, new Vec3(0, 4.5, 0), to, t);
        }
        if (g.bond() < 0) {
            if (HEART[0] == null) HEART[0] = new ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.get(net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("comamigos_balance", "tier_heart_8")));
            float beat = (float) Math.pow(Math.max(0, Mth.sin(t * t * 2.6f)), 6), size = 2.1f + 0.45f * beat;
            Vec3 at = g.aim().subtract(me);
            stack.pushPose();
            stack.translate(at.x, at.y + 0.9, at.z);
            stack.mulPose(com.mojang.math.Axis.YP.rotationDegrees((g.tickCount + partial) * 3));
            stack.scale(size, size, size);
            Minecraft.getInstance().getItemRenderer().renderStatic(HEART[0], ItemDisplayContext.GROUND, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, stack, buffers, g.level(), 0);
            stack.popPose();
        }
    }

    private static final float[] CRACK = {0, 2.6f, -2.4f, 3.2f, -3.0f, 2.2f, -1.8f, 0};

    /** What is lit on the other side shows through her, and stays when she is dust: the same numbers as in pedra_anim.js. */
    private static void crack(Guardian g, float t, float gone, PoseStack stack, MultiBufferSource buffers) {
        float k = 0.42f * Mth.clamp((t - 12.5f) / 0.14f, 0, 1) + 0.58f * (float) Mth.smoothstep(Mth.clamp((t - 13.3f) / 1.3f, 0, 1)), s = Mth.clamp(gone, 0, 1);
        float high = (6 + 92 * k) * (1 - s) + 61 * s, wide = (2.2f + 2.6f * k) * (1 - 0.35f * s) / 32 * (1 + 0.08f * Mth.sin(t * 31));
        if (k < 0.01f) return;
        for (int j = 0; j < 7; j++) {
            Vec3 a = g.turned(CRACK[j] * (1 - 0.5f * s), 3 + high * j / 7, 23 * (1 - s)), b = g.turned(CRACK[j + 1] * (1 - 0.5f * s), 3 + high * (j + 1) / 7, 23 * (1 - s));
            float w = wide * (0.35f + 0.65f * Mth.sin(Mth.PI * (j + 0.5f) / 7));
            ray(stack, buffers, a, b, w * 1.7f, 255, 96, 20, 90);
            ray(stack, buffers, a, b, w * 0.7f, 255, 214, 130, 230);
        }
    }

    /** Two crossed strips of light between two places. */
    private static void ray(PoseStack stack, MultiBufferSource buffers, Vec3 a, Vec3 b, float wide, int red, int green, int blue, int alpha) {
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        Matrix4f at = stack.last().pose();
        Vec3 way = b.subtract(a).normalize(), one = way.cross(Math.abs(way.y) > 0.95 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).normalize(), two = way.cross(one);
        for (Vec3 s : new Vec3[] {one.scale(wide), two.scale(wide), one.add(two).scale(wide * 0.707), one.subtract(two).scale(wide * 0.707)}) {
            out.addVertex(at, (float) (a.x - s.x), (float) (a.y - s.y), (float) (a.z - s.z)).setColor(red, green, blue, alpha);
            out.addVertex(at, (float) (a.x + s.x), (float) (a.y + s.y), (float) (a.z + s.z)).setColor(red, green, blue, alpha);
            out.addVertex(at, (float) (b.x + s.x), (float) (b.y + s.y), (float) (b.z + s.z)).setColor(red, green, blue, alpha);
            out.addVertex(at, (float) (b.x - s.x), (float) (b.y - s.y), (float) (b.z - s.z)).setColor(red, green, blue, alpha);
        }
    }

    /** Iron, link by link, and red where it is hot. */
    private static void chain(PoseStack stack, MultiBufferSource buffers, Vec3 a, Vec3 b, float t) {
        VertexConsumer out = buffers.getBuffer(RenderType.leash());
        Matrix4f at = stack.last().pose();
        double l = b.distanceTo(a);
        int n = Mth.clamp((int) (l * 3.2), 2, 60);
        Vec3 way = b.subtract(a).normalize(), one = way.cross(Math.abs(way.y) > 0.95 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).normalize(), two = way.cross(one);
        for (int i = 0; i < n; i++) {
            Vec3 p = a.add(b.subtract(a).scale((i + 0.08) / n)), q = a.add(b.subtract(a).scale((i + 0.98) / n)), s = (i % 2 == 0 ? one : two).scale(0.085);
            float hot = 0.5f + 0.5f * Mth.sin(i * 0.9f - t * 9);
            int red = (int) (96 + 130 * hot), green = (int) (74 + 30 * hot), blue = 62;
            strip(out, at, p.subtract(s), p.add(s), q.subtract(s), q.add(s), red, green, blue);
        }
    }

    private static void strip(VertexConsumer out, Matrix4f at, Vec3 a, Vec3 b, Vec3 c, Vec3 d, int red, int green, int blue) {
        int lit = LightTexture.pack(13, 13);
        out.addVertex(at, (float) a.x, (float) a.y, (float) a.z).setColor(0, 0, 0, 0).setLight(lit);      // a strip of its own: the ones between two links are not seen
        for (Vec3 v : new Vec3[] {a, b, c, d}) out.addVertex(at, (float) v.x, (float) v.y, (float) v.z).setColor(red, green, blue, 255).setLight(lit);
        out.addVertex(at, (float) d.x, (float) d.y, (float) d.z).setColor(0, 0, 0, 0).setLight(lit);
    }
}
