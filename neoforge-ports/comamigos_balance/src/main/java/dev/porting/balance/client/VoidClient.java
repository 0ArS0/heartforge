package dev.porting.balance.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.logging.LogUtils;
import dev.porting.balance.tier.TakenHearts;
import dev.porting.balance.tier.TakenKinds;
import dev.porting.balance.tier.VoidBeat;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

/** Draws the open Vazio (shapes in VoidShape) for whoever is near. Beats come from tier/VoidBeat; without a new one it closes by itself. */
public final class VoidClient {
    private VoidClient() {}

    private static final int WIDE = 18, FADE = 9, SILENCE = 32;    // columns kept around him; ticks to close; ticks without a beat
    private static final double FAR = 72 * 72;
    private static final Map<Integer, Open> OPEN = new HashMap<>();
    private static int made;
    private static boolean broken;

    /** A creature held by it: where it last was (it may die on the way) and how firmly. */
    private static final class Held {
        Vec3 from, at;
        int left;
        float hold, before;
    }

    private static final class Open {
        final DynamicTexture dark = new DynamicTexture(VoidShape.SIZE, VoidShape.SIZE, true), glow = new DynamicTexture(VoidShape.SIZE, VoidShape.SIZE, true);
        final RenderType darkType, glowType;
        final ResourceLocation darkId, glowId;
        final int[] darkPx = new int[VoidShape.SIZE * VoidShape.SIZE], glowPx = new int[VoidShape.SIZE * VoidShape.SIZE];
        final double[] floor = new double[WIDE * WIDE];
        final int[] light = new int[WIDE * WIDE];
        final Map<Integer, Held> held = new HashMap<>();
        int radius, age, beat, closing = -1, x0, z0;
        VoidShape.Look a = VoidShape.VIOLET, b = a;

        Open() {
            int n = made++;
            darkId = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "void_dark_" + n);
            glowId = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "void_glow_" + n);
            var textures = Minecraft.getInstance().getTextureManager();
            textures.register(darkId, dark);
            textures.register(glowId, glow);
            darkType = RenderType.entityTranslucent(darkId);
            glowType = RenderType.eyes(glowId);
        }

        void release() {
            var textures = Minecraft.getInstance().getTextureManager();
            textures.release(darkId);
            textures.release(glowId);
        }

        float reach(float pt) {
            return VoidShape.reach(radius, age + pt, closing < 0 ? -1 : closing + pt);
        }

        /** Height of the floor in each column around him: the first top face from a little above his feet down. */
        void feel(ClientLevel level, Entity p) {
            x0 = p.getBlockX() - WIDE / 2;
            z0 = p.getBlockZ() - WIDE / 2;
            var pos = new BlockPos.MutableBlockPos();
            int top = p.getBlockY() + 2;
            for (int j = 0; j < WIDE; j++) for (int i = 0; i < WIDE; i++) {
                int at = j * WIDE + i;
                floor[at] = Double.NaN;
                boolean clear = false;
                for (int y = top; y > top - 7; y--) {
                    pos.set(x0 + i, y, z0 + j);
                    VoxelShape s = level.getBlockState(pos).getCollisionShape(level, pos);
                    if (s.isEmpty()) {
                        clear = true;
                        continue;
                    }
                    double h = s.max(Direction.Axis.Y);
                    if (clear || h < 1) {
                        floor[at] = y + h;
                        light[at] = LevelRenderer.getLightColor(level, h < 1 ? pos : pos.move(0, 1, 0));
                        break;
                    }
                }
            }
        }

        double floor(int x, int z) {
            int i = x - x0, j = z - z0;
            return i < 0 || j < 0 || i >= WIDE || j >= WIDE ? Double.NaN : floor[j * WIDE + i];
        }

        void paint(Entity p) {
            List<String> hearts = p instanceof Player q ? TakenHearts.held(q) : List.of();     // his light is what beats in the chest: two natures share the ground
            a = hearts.isEmpty() ? VoidShape.VIOLET : look(hearts.get(0));
            b = hearts.isEmpty() ? a : look(hearts.get(hearts.size() - 1));
            VoidShape.paint(p.getX(), p.getZ(), reach(0), beat, a, b, darkPx, glowPx);
            fill(dark, darkPx);
            fill(glow, glowPx);
        }

        private static VoidShape.Look look(String heart) {
            return VoidShape.LOOKS[TakenKinds.ALL.get(heart).nature().ordinal()];
        }

        private static void fill(DynamicTexture t, int[] px) {
            NativeImage img = t.getPixels();
            if (img == null) return;
            for (int i = 0; i < px.length; i++) {                  // the image keeps blue first
                int c = px[i];
                img.setPixelRGBA(i & VoidShape.SIZE - 1, i / VoidShape.SIZE, c & 0xFF00FF00 | c >> 16 & 255 | (c & 255) << 16);
            }
            t.upload();
        }
    }

    public static void register(IEventBus bus) {
        bus.addListener(ClientTickEvent.Post.class, e -> tick());
        bus.addListener(RenderLevelStageEvent.class, VoidClient::world);
    }

    public static void beat(VoidBeat b) {
        Open o = OPEN.get(b.who());
        if (b.radius() <= 0) {
            if (o != null && o.closing < 0) o.closing = 0;
            return;
        }
        if (broken) return;
        if (o == null) OPEN.put(b.who(), o = new Open());
        else if (o.closing >= 0) {
            o.age = 0;
            o.closing = -1;
        }
        o.radius = Math.min(7, b.radius());
        o.beat = 0;
        for (int id : b.held()) o.held.computeIfAbsent(id, k -> new Held()).left = 25;
    }

    private static void tick() {
        if (OPEN.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.isPaused() && mc.level != null) return;
        for (Iterator<Map.Entry<Integer, Open>> it = OPEN.entrySet().iterator(); it.hasNext(); ) {
            var entry = it.next();
            Open o = entry.getValue();
            Entity p = mc.level == null ? null : mc.level.getEntity(entry.getKey());
            if (p == null || o.closing >= FADE) {
                o.release();
                it.remove();
                continue;
            }
            o.age++;
            if (++o.beat > SILENCE && o.closing < 0) o.closing = 0;
            if (o.closing >= 0) o.closing++;
            if (o.age % 4 == 1 || p.getBlockX() - o.x0 != WIDE / 2 || p.getBlockZ() - o.z0 != WIDE / 2) o.feel(mc.level, p);
            if (o.age % 2 == 1 || o.closing >= 0) o.paint(p);
            for (var h = o.held.entrySet().iterator(); h.hasNext(); ) {
                var one = h.next();
                Held held = one.getValue();
                if (mc.level.getEntity(one.getKey()) instanceof LivingEntity a && a.isAlive()) {
                    Vec3 now = a.position().add(0, a.getBbHeight() * 0.55, 0);
                    held.from = held.at == null ? now : held.at;
                    held.at = now;
                } else {
                    held.from = held.at;
                    held.left = Math.min(held.left, 6);
                }
                held.before = held.hold;
                held.hold = Mth.approach(held.hold, --held.left > 0 && o.closing < 0 ? 1f : 0f, 0.17f);
                if (held.at == null || held.left <= 0 && held.hold <= 0) h.remove();
            }
        }
    }

    private static void world(RenderLevelStageEvent e) {
        if (OPEN.isEmpty() || broken || e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        try {
            Vec3 cam = e.getCamera().getPosition();
            PoseStack ps = e.getPoseStack();
            MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
            float pt = e.getPartialTick().getGameTimeDeltaPartialTick(true);
            for (var entry : OPEN.entrySet()) {
                Entity p = mc.level.getEntity(entry.getKey());
                if (p == null || p.distanceToSqr(cam) > FAR || entry.getValue().age == 0) continue;
                draw(entry.getValue(), p, cam, new Matrix4f(ps.last().pose()), buffers, pt, p == mc.getCameraEntity() && !e.getCamera().isDetached());
            }
        } catch (Throwable t) {
            broken = true;                                          // a look never brings the game down
            LogUtils.getLogger().warn("Open void look disabled: {}", t.toString());
        }
    }

    private static void draw(Open o, Entity p, Vec3 cam, Matrix4f m, MultiBufferSource.BufferSource buffers, float pt, boolean own) {
        Vec3 at = p.getPosition(pt);
        float reach = o.reach(pt), age = o.age + pt, beat = o.beat + pt;
        if (reach <= 0.05f) return;
        for (int pass = 0; pass < 2; pass++) {
            RenderType type = pass == 0 ? o.darkType : o.glowType;
            VertexConsumer vc = buffers.getBuffer(type);
            for (int j = 0; j < WIDE; j++) for (int i = 0; i < WIDE; i++) {
                double y = o.floor[j * WIDE + i];
                int bx = o.x0 + i, bz = o.z0 + j;
                double dx = Math.max(0, Math.abs(bx + 0.5 - at.x) - 0.5), dz = Math.max(0, Math.abs(bz + 0.5 - at.z) - 0.5);
                if (Double.isNaN(y) || Math.min(dx, dz) > reach || dx * dx + dz * dz > (reach + 0.5f) * (reach + 0.5f)) continue;
                float x = (float) (bx - cam.x), h = (float) (y + (pass == 0 ? 0.012 : 0.02) - cam.y), z = (float) (bz - cam.z);
                float u = (bx & 15) / 16f, v = (bz & 15) / 16f, s = 1 / 16f;
                int light = pass == 0 ? o.light[j * WIDE + i] : LightTexture.FULL_BRIGHT;
                flat(vc, m, x, h, z, u, v, light);
                flat(vc, m, x, h, z + 1, u, v + s, light);
                flat(vc, m, x + 1, h, z + 1, u + s, v + s, light);
                flat(vc, m, x + 1, h, z, u + s, v, light);
            }
            buffers.endBatch(type);
        }
        // the lit cubes are solid first and only then shine a little: light alone, added over a bright sky or skin, turns white and pink
        for (int pass = 0; pass < 2; pass++) {
            boolean lit = pass == 1;
            RenderType type = lit ? LineageGallery.GLOW_TYPE : LineageGallery.SOLID_TYPE;
            VertexConsumer vc = buffers.getBuffer(type);
            int light = LevelRenderer.getLightColor(p.level(), p.blockPosition().above());
            VoidShape.Cubes out = (x, y, z, half, rgb, glow) -> {
                if (lit && !glow || half < 0.004f) return;
                double cx = x - cam.x, cy = y - cam.y, cz = z - cam.z;
                if (own && cx * cx + cy * cy + cz * cz < 2.6) return;     // never in front of his own eyes
                cube(vc, m, (float) cx, (float) cy, (float) cz, half, 0xFF000000 | (lit ? rgb >> 2 & 0x3F3F3F : rgb), glow ? LightTexture.FULL_BRIGHT : light);
            };
            VoidShape.flames(at.x, at.z, reach, age, beat, o.a, o.b, o::floor, out);
            float yaw = (p instanceof LivingEntity a ? Mth.rotLerp(pt, a.yBodyRotO, a.yBodyRot) : p.getYRot()) * Mth.DEG_TO_RAD;
            double hx = at.x - Mth.sin(yaw) * 0.13, hy = at.y + p.getBbHeight() * 0.68, hz = at.z + Mth.cos(yaw) * 0.13;
            if (o.closing < 0) VoidShape.crumbs(at.x, at.y, at.z, hx, hy, hz, reach, age, o.a, o.b, out);
            for (var held : o.held.entrySet()) {
                Held h = held.getValue();
                if (h.at == null) continue;
                Vec3 f = h.from.lerp(h.at, pt);
                VoidShape.thread(f.x, f.y, f.z, hx, hy, hz, held.getKey(), age, beat, Mth.lerp(pt, h.before, h.hold), o.a, o.b, out);
            }
            buffers.endBatch(type);
        }
    }

    private static void flat(VertexConsumer vc, Matrix4f m, float x, float y, float z, float u, float v, int light) {
        vc.addVertex(m, x, y, z).setColor(-1).setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(0, 1, 0);
    }

    private static final int[][] FACES = {                          // corners as bits x, y, z, seen from outside; then the normal
            {1, 3, 7, 5, 1, 0, 0}, {4, 6, 2, 0, -1, 0, 0}, {2, 6, 7, 3, 0, 1, 0}, {4, 0, 1, 5, 0, -1, 0}, {5, 7, 6, 4, 0, 0, 1}, {0, 2, 3, 1, 0, 0, -1}};

    private static void cube(VertexConsumer vc, Matrix4f m, float x, float y, float z, float half, int argb, int light) {
        for (int[] f : FACES) for (int k = 0; k < 4; k++)
            vc.addVertex(m, x + ((f[k] & 1) == 0 ? -half : half), y + ((f[k] & 2) == 0 ? -half : half), z + ((f[k] & 4) == 0 ? -half : half))
                    .setColor(argb).setUv(0.5f, 0.5f).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(f[4], f[5], f[6]);
    }
}
