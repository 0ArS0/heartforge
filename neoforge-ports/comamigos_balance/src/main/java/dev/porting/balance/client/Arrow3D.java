package dev.porting.balance.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.ArrowRenderer;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Client: 3D arrows. Every entity drawn by a plain {@link ArrowRenderer} (vanilla arrows, spectral arrows and the arrows
 * of other mods that reuse the vanilla arrow layout) is drawn instead as its side picture extruded one pixel thick, in
 * two crossed planes like the vanilla arrow. The picture comes from the arrow's own texture, so each mod arrow keeps
 * its colours. The Twin Shadows arrows get their own tint (light: glowing and pale; dark: violet).
 *
 * <p>Cost: the mesh of each texture is built once (merged edge strips, a few dozen quads) and cached; a frame only
 * sends those quads. Past {@link #NEAR} blocks only the flat faces are drawn (8 quads, like vanilla's 10).
 *
 * <p>The swap happens in {@code EntityRenderDispatcherArrowMixin}: the dispatcher hands out the wrapper in place of
 * the original renderer, so model-replacing resource packs (EMF "3D arrows") no longer touch these arrows.
 */
public final class Arrow3D extends EntityRenderer<AbstractArrow> {
    private static final double NEAR = 32;
    private static final float THICK = 0.5f;          // half thickness, in model units (1 unit = 1/16 of the vanilla arrow)

    private static EntityRendererProvider.Context context;
    private static final Map<EntityRenderer<?>, EntityRenderer<?>> WRAPPERS = new IdentityHashMap<>();
    private static final Map<ResourceLocation, Optional<Mesh>> MESHES = new HashMap<>();

    private final ArrowRenderer<AbstractArrow> original;

    private Arrow3D(EntityRendererProvider.Context ctx, ArrowRenderer<AbstractArrow> original) {
        super(ctx);
        this.original = original;
    }

    public static void register(IEventBus modBus) {
        // fired after every resource reload, once the dispatcher has its new renderers
        modBus.addListener(EntityRenderersEvent.AddLayers.class, e -> {
            context = e.getContext();
            WRAPPERS.clear();
            MESHES.clear();
        });
    }

    /** Called by the dispatcher mixin for every renderer it hands out. */
    @SuppressWarnings("unchecked")
    public static EntityRenderer<?> wrap(EntityRenderer<?> r) {
        if (!(r instanceof ArrowRenderer<?>) || context == null) return r;
        return WRAPPERS.computeIfAbsent(r, k -> drawsItsOwn(k.getClass()) ? k : new Arrow3D(context, (ArrowRenderer<AbstractArrow>) k));
    }

    /** A subclass with its own render() draws something extra (trails, glows, other shapes): leave it alone. */
    private static boolean drawsItsOwn(Class<?> c) {
        for (; c != null && c != ArrowRenderer.class; c = c.getSuperclass())
            for (java.lang.reflect.Method m : c.getDeclaredMethods())
                if (m.getName().equals("render") && m.getParameterCount() == 6) return true;
        return false;
    }

    @Override
    public ResourceLocation getTextureLocation(AbstractArrow arrow) {
        return original.getTextureLocation(arrow);
    }

    @Override
    public void render(AbstractArrow arrow, float yaw, float pt, PoseStack pose, MultiBufferSource buffers, int light) {
        ResourceLocation tex = original.getTextureLocation(arrow);
        Mesh mesh = MESHES.computeIfAbsent(tex, Arrow3D::build).orElse(null);
        if (mesh == null) { original.render(arrow, yaw, pt, pose, buffers, light); return; }

        float r = 1, g = 1, b = 1, hr = 1, hg = 1, hb = 1;
        String twin = twin(arrow.getCustomName());
        if ("light".equals(twin)) { r = 1f; g = 0.96f; b = 0.78f; hr = r; hg = g; hb = b; light = LightTexture.FULL_BRIGHT; }
        else if ("dark".equals(twin)) { r = 0.42f; g = 0.26f; b = 0.58f; hr = 0.55f; hg = 0.25f; hb = 0.80f; }
        else if (arrow instanceof Arrow a && a.getColor() != -1) {   // tipped arrow: the head takes the potion colour
            int c = a.getColor();
            hr = (c >> 16 & 255) / 255f; hg = (c >> 8 & 255) / 255f; hb = (c & 255) / 255f;
        }

        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(Mth.lerp(pt, arrow.yRotO, arrow.getYRot()) - 90.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(pt, arrow.xRotO, arrow.getXRot())));
        float shake = arrow.shakeTime - pt;
        if (shake > 0) pose.mulPose(Axis.ZP.rotationDegrees(-Mth.sin(shake * 3.0F) * shake));
        pose.mulPose(Axis.XP.rotationDegrees(45.0F));
        pose.scale(0.05625F, 0.05625F, 0.05625F);
        pose.translate(-4.0F, 0.0F, 0.0F);

        boolean near = entityRenderDispatcher.distanceToSqr(arrow) < NEAR * NEAR;
        VertexConsumer vc = buffers.getBuffer(RenderType.entityCutout(tex));
        for (int plane = 0; plane < 2; plane++) {
            if (plane == 1) pose.mulPose(Axis.XP.rotationDegrees(90.0F));
            mesh.draw(pose.last(), vc, near, light, r, g, b, hr, hg, hb);
        }
        pose.popPose();
        super.render(arrow, yaw, pt, pose, buffers, light);   // name tag, like vanilla
    }

    /** "light" / "dark" for the Too Many Bows Twin Shadows arrows (their only client-side mark is the name). */
    private static String twin(Component name) {
        if (name == null || !(name.getContents() instanceof TranslatableContents t)) return null;
        String k = t.getKey();
        if (k.endsWith("twin_shadows.light_arrow")) return "light";
        if (k.endsWith("twin_shadows.dark_arrow")) return "dark";
        return null;
    }

    // ------------------------------------------------------------------------------------------------- the mesh

    /**
     * The side picture of the arrow, extruded. In the vanilla layout (32x32) it is the strip u 0..16, v 0..5, drawn
     * over x -8..8, y -2..2; other sizes keep the same proportions. Quads are stored flat:
     * 4 x (x, y, z, u, v), the normal, and whether the quad belongs to the head (tinted for tipped arrows).
     */
    private static final class Mesh {
        final float[] near, far;     // 24 floats per quad: 4 * (x y z u v), nx ny nz, head(0/1)
        Mesh(float[] near, float[] far) { this.near = near; this.far = far; }

        void draw(PoseStack.Pose p, VertexConsumer vc, boolean isNear, int light,
                  float r, float g, float b, float hr, float hg, float hb) {
            float[] q = isNear ? near : far;
            for (int i = 0; i < q.length; i += 24) {
                boolean head = q[i + 23] > 0;
                float cr = head ? hr : r, cg = head ? hg : g, cb = head ? hb : b;
                for (int v = 0; v < 4; v++) {
                    int o = i + v * 5;
                    vc.addVertex(p, q[o], q[o + 1], q[o + 2]).setColor(cr, cg, cb, 1f).setUv(q[o + 3], q[o + 4])
                            .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(p, q[i + 20], q[i + 21], q[i + 22]);
                }
            }
        }
    }

    private static Optional<Mesh> build(ResourceLocation tex) {
        try (InputStream in = Minecraft.getInstance().getResourceManager().open(tex); NativeImage img = NativeImage.read(in)) {
            int w = img.getWidth(), h = img.getHeight();
            int pw = w / 2, ph = Math.max(1, Math.round(h * 5f / 32f));
            boolean[][] solid = new boolean[pw][ph];
            boolean any = false;
            for (int x = 0; x < pw; x++) for (int y = 0; y < ph; y++) {
                int a = img.getPixelRGBA(x, y) >>> 24;
                solid[x][y] = a > 25;
                any |= solid[x][y];
            }
            if (!any) return Optional.empty();

            float sx = 16f / pw, sy = 4f / ph;          // model units per pixel
            int headFrom = Math.round(pw * 12f / 16f);   // the last quarter is the head
            List<float[]> near = new ArrayList<>(), far = new ArrayList<>();

            // flat faces (front z+ and back z-), split at the head so it can be tinted
            for (int part = 0; part < 2; part++) {
                int x0 = part == 0 ? 0 : headFrom, x1 = part == 0 ? headFrom : pw;
                for (int side = 0; side < 2; side++) {
                    float z = side == 0 ? THICK : -THICK;
                    float[] q = rect(px(x0, sx), py(0, sy), z, px(x1, sx), py(ph, sy), z,
                            x0 / (float) w, 0, x1 / (float) w, ph / (float) h, 0, 0, side == 0 ? 1 : -1, part == 1, side == 1);
                    near.add(q); far.add(q);
                }
            }
            // edges: top/bottom faces merged along rows, left/right faces merged along columns
            for (int y = 0; y < ph; y++) for (int dir = -1; dir <= 1; dir += 2) {
                int x = 0;
                while (x < pw) {
                    if (!edge(solid, x, y, 0, dir, pw, ph)) { x++; continue; }
                    int start = x; boolean head = x >= headFrom;
                    while (x < pw && edge(solid, x, y, 0, dir, pw, ph) && (x >= headFrom) == head) x++;
                    float fy = py(dir < 0 ? y : y + 1, sy);
                    near.add(hface(px(start, sx), px(x, sx), fy, start / (float) w, x / (float) w,
                            y / (float) h, (y + 1) / (float) h, dir < 0 ? -1 : 1, head));
                }
            }
            for (int x = 0; x < pw; x++) for (int dir = -1; dir <= 1; dir += 2) {
                int y = 0; boolean head = x >= headFrom;
                while (y < ph) {
                    if (!edge(solid, x, y, dir, 0, pw, ph)) { y++; continue; }
                    int start = y;
                    while (y < ph && edge(solid, x, y, dir, 0, pw, ph)) y++;
                    float fx = px(dir < 0 ? x : x + 1, sx);
                    near.add(vface(fx, py(start, sy), py(y, sy), x / (float) w, (x + 1) / (float) w,
                            start / (float) h, y / (float) h, dir < 0 ? -1 : 1, head));
                }
            }
            return Optional.of(new Mesh(flat(near), flat(far)));
        } catch (Exception e) {
            return Optional.empty();
        }
    }

    private static boolean edge(boolean[][] s, int x, int y, int dx, int dy, int pw, int ph) {
        if (!s[x][y]) return false;
        int nx = x + dx, ny = y + dy;
        return nx < 0 || ny < 0 || nx >= pw || ny >= ph || !s[nx][ny];
    }

    private static float px(int x, float sx) { return -8f + x * sx; }
    private static float py(int y, float sy) { return -2f + y * sy; }

    /** A flat face at depth z (the picture, facing +z or -z). */
    private static float[] rect(float x0, float y0, float z, float x1, float y1, float z1, float u0, float v0,
                                float u1, float v1, float nx, float ny, float nz, boolean head, boolean flip) {
        float[][] p = {{x0, y0, z, u0, v0}, {x1, y0, z, u1, v0}, {x1, y1, z, u1, v1}, {x0, y1, z, u0, v1}};
        return quad(p, nx, ny, nz, head, flip);
    }

    /** Top or bottom edge of a run of pixels: spans x0..x1 at height y, through the thickness. */
    private static float[] hface(float x0, float x1, float y, float u0, float u1, float v0, float v1, int ny, boolean head) {
        float[][] p = {{x0, y, -THICK, u0, v0}, {x1, y, -THICK, u1, v0}, {x1, y, THICK, u1, v1}, {x0, y, THICK, u0, v1}};
        return quad(p, 0, ny, 0, head, ny > 0);
    }

    /** Left or right edge of a run of pixels: spans y0..y1 at x, through the thickness. */
    private static float[] vface(float x, float y0, float y1, float u0, float u1, float v0, float v1, int nx, boolean head) {
        float[][] p = {{x, y0, -THICK, u0, v0}, {x, y0, THICK, u1, v0}, {x, y1, THICK, u1, v1}, {x, y1, -THICK, u0, v1}};
        return quad(p, nx, 0, 0, head, nx < 0);
    }

    private static float[] quad(float[][] p, float nx, float ny, float nz, boolean head, boolean flip) {
        float[] q = new float[24];
        for (int i = 0; i < 4; i++) System.arraycopy(p[flip ? 3 - i : i], 0, q, i * 5, 5);
        q[20] = nx; q[21] = ny; q[22] = nz; q[23] = head ? 1 : 0;
        return q;
    }

    private static float[] flat(List<float[]> qs) {
        float[] out = new float[qs.size() * 24];
        for (int i = 0; i < qs.size(); i++) System.arraycopy(qs.get(i), 0, out, i * 24, 24);
        return out;
    }
}
