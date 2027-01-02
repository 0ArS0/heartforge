package dev.porting.balance.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.porting.balance.tier.BossHeartItem;
import dev.porting.balance.tier.TakenHearts;
import dev.porting.balance.tier.TakenKinds;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Taken hearts of the Coração Caído, on the side of who sees: the sculpture that comes out of the hollow of his chest, beating, and the one
 * in the hand of whoever holds a boss heart. Shapes in TakenShape, made in the background the first time they are needed and forgotten
 * when nobody around has them any more.
 */
public final class TakenClient {
    private TakenClient() {}

    private static final String MOD = "comamigos_balance";
    private static final int KEPT = 24;                        // shapes kept at the same time; the one unseen for longest leaves
    private static final Map<Integer, Integer> BORN = new HashMap<>();     // who has just taken one, and how old he was
    private static final Map<String, Shape> SHAPES = new LinkedHashMap<>(16, 0.75f, true);
    private static int made;

    private static final class Shape {
        final CompletableFuture<TakenShape.Mesh> making;
        ResourceLocation id, glowId;
        RenderType solid, bright;
        TakenShape.Mesh mesh;

        Shape(CompletableFuture<TakenShape.Mesh> making) {
            this.making = making;
        }

        /** On the render thread: the picture goes to the card when the shape is ready. */
        boolean ready() {
            if (mesh != null) return true;
            if (!making.isDone() || making.isCompletedExceptionally()) return false;
            TakenShape.Mesh m = making.join();
            int n = made++;
            id = ResourceLocation.fromNamespaceAndPath(MOD, "taken_heart_" + n);
            glowId = ResourceLocation.fromNamespaceAndPath(MOD, "taken_heart_glow_" + n);
            upload(id, m.picture(), m.high());
            upload(glowId, m.glow(), m.glowHigh());
            solid = RenderType.entityCutout(id);
            bright = RenderType.eyes(glowId);
            mesh = m;
            return true;
        }

        void forget() {
            making.cancel(false);
            if (id == null) return;
            var textures = Minecraft.getInstance().getTextureManager();
            textures.release(id);
            textures.release(glowId);
        }

        private static void upload(ResourceLocation id, int[] argb, int high) {
            NativeImage img = new NativeImage(TakenShape.Mesh.ACROSS, high, false);
            for (int i = 0; i < argb.length; i++) {            // the image keeps blue first
                int c = argb[i];
                img.setPixelRGBA(i % TakenShape.Mesh.ACROSS, i / TakenShape.Mesh.ACROSS, c & 0xFF00FF00 | c >> 16 & 255 | (c & 255) << 16);
            }
            Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(img));
        }
    }

    public static Player me() {
        return Minecraft.getInstance().player;
    }

    public static void changed(TakenHearts.Sync s) {
        var level = Minecraft.getInstance().level;
        if (!s.fresh() || level == null || !(level.getEntity(s.who()) instanceof Player p)) return;
        BORN.put(s.who(), p.tickCount);
        if (p == me()) HeartSign.tell();
    }

    public static void register(IEventBus modBus, IEventBus bus) {
        if (PALM) {
            bus.addListener(net.neoforged.bus.api.EventPriority.LOWEST, net.neoforged.neoforge.client.event.RenderLivingEvent.Pre.class, e -> body = true);
            bus.addListener(net.neoforged.neoforge.client.event.RenderLivingEvent.Post.class, e -> body = false);
            bus.addListener(net.neoforged.neoforge.client.event.RenderFrameEvent.Pre.class, e -> body = false);
        }
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> {
            TakenHearts.SEEN.clear();
            BORN.clear();
            for (Shape s : SHAPES.values()) s.forget();
            SHAPES.clear();
        });
        bus.addListener(ClientTickEvent.Pre.class, e -> {
            LocalPlayer p = Minecraft.getInstance().player;      // Obsidilith: he sinks (his own client moves him)
            if (p != null && p.isInWater() && !p.getAbilities().flying && TakenHearts.has(p, "obsidilith")) p.setDeltaMovement(p.getDeltaMovement().add(0, -0.03, 0));
        });
        modBus.addListener(RegisterClientExtensionsEvent.class, e -> e.registerItem(new IClientItemExtensions() {
            private InHand renderer;

            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer() {
                return renderer == null ? renderer = new InHand() : renderer;
            }
        }, java.util.stream.Stream.concat(java.util.stream.Stream.of(dev.porting.balance.guardian.Wake.LAMP.get()),
                TakenKinds.ALL.keySet().stream().map(h -> BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(MOD, h + "_heart")))).toArray(Item[]::new)));
    }

    // ---------------------------------------------------------------- shapes
    private static TakenShape.Vol read(String name) {
        try (InputStream in = TakenClient.class.getResourceAsStream("/heartforge_hearts/" + name + ".gz")) {
            if (in == null) throw new IOException("missing " + name);
            return TakenShape.read(in);
        } catch (IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
    }

    /** stage -1: whole, for the hand. Null until it is ready. */
    private static Shape shape(int stage, List<String> hearts) {
        String key = stage + ":" + String.join("+", hearts);
        Shape s = SHAPES.get(key);
        if (s == null) {
            List<String> names = List.copyOf(hearts);
            s = new Shape(CompletableFuture.supplyAsync(() -> {
                if (stage < 0) return TakenShape.mesh(read(names.get(0)), false);
                List<TakenShape.Vol> all = new ArrayList<>();
                for (String n : names) all.add(read(n));
                return TakenShape.mesh(TakenShape.inChest(all, read("nervos"), stage), true);
            }, Util.backgroundExecutor()));
            s.making.whenComplete((m, ex) -> {
                if (ex != null && !(ex instanceof java.util.concurrent.CancellationException)) org.slf4j.LoggerFactory.getLogger(MOD).warn("Taken heart {} has no shape: {}", key, ex.toString());
            });
            SHAPES.put(key, s);
            if (SHAPES.size() > KEPT) {
                var oldest = SHAPES.entrySet().iterator();
                oldest.next().getValue().forget();
                oldest.remove();
            }
        }
        return s.ready() ? s : null;
    }

    /** One of the sculptures, standing in the block whose corner the pose is at. */
    static void sculpture(String name, PoseStack pose, MultiBufferSource buffers, int light, float glow) {
        Shape s = shape(-1, List.of(name));
        if (s != null) draw(s, pose.last().pose(), pose.last().normal(), buffers, light, OverlayTexture.NO_OVERLAY, glow);
    }

    /** While a shader draws what throws shadow: the heart is inside a body that already throws one. */
    static boolean shadows() {
        return IRIS && Iris.shadows();
    }

    private static final boolean IRIS = net.neoforged.fml.ModList.get().isLoaded("iris");

    private static final class Iris {                          // only touched with the shader mod installed
        private static java.lang.invoke.MethodHandle asks;
        private static boolean lost;

        static boolean shadows() {
            if (lost) return false;
            try {
                if (asks == null) {
                    Class<?> api = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                    Object one = api.getMethod("getInstance").invoke(null);
                    asks = java.lang.invoke.MethodHandles.publicLookup().findVirtual(api, "isRenderingShadowPass", java.lang.invoke.MethodType.methodType(boolean.class)).bindTo(one);
                }
                return (boolean) asks.invoke();
            } catch (Throwable t) {
                lost = true;
                return false;
            }
        }
    }

    private static void draw(Shape s, Matrix4f at, org.joml.Matrix3f turn, MultiBufferSource buffers, int light, int overlay, float glow) {
        faces(buffers.getBuffer(s.solid), s.mesh.faces(), s.mesh.count(), at, turn, light, overlay, 0xFFFFFFFF);
        if (s.mesh.brightCount() == 0) return;
        int g = Mth.clamp((int) (glow * 255), 0, 255);
        faces(buffers.getBuffer(s.bright), s.mesh.bright(), s.mesh.brightCount(), at, turn, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, 0xFF000000 | g << 16 | g << 8 | g);
    }

    /** Only the faces turned to the eye, half of them: positions are relative to it, except on the flat drawings of a screen. */
    private static void faces(VertexConsumer vc, float[] f, int count, Matrix4f at, org.joml.Matrix3f turn, int light, int overlay, int colour) {
        Vector3f p = new Vector3f(), n = new Vector3f();
        boolean eye = com.mojang.blaze3d.systems.RenderSystem.getProjectionMatrix().m33() == 0;
        float nx = 9, ny = 9, nz = 9;
        for (int k = 0, o = 0; k < count; k++, o += TakenShape.Mesh.EACH) {
            if (f[o + 20] != nx || f[o + 21] != ny || f[o + 22] != nz)
                turn.transform(n.set(nx = f[o + 20], ny = f[o + 21], nz = f[o + 22])).normalize();
            at.transformPosition(p.set(f[o], f[o + 1], f[o + 2]));
            if (eye && n.dot(p) > 0) continue;
            vc.addVertex(p.x, p.y, p.z, colour, f[o + 3], f[o + 4], overlay, light, n.x, n.y, n.z);
            for (int c = 1, q = o + 5; c < 4; c++, q += 5) {
                at.transformPosition(p.set(f[q], f[q + 1], f[q + 2]));
                vc.addVertex(p.x, p.y, p.z, colour, f[q + 3], f[q + 4], overlay, light, n.x, n.y, n.z);
            }
        }
    }

    // ---------------------------------------------------------------- in the chest
    static boolean carries(AbstractClientPlayer p) {
        TakenHearts.Sync s = TakenHearts.SEEN.get(p.getId());
        return s != null && !s.hearts().isEmpty();
    }

    /** 0..1: two knocks, then a rest. The Wither knocks three times, the Construto catches and goes on. */
    private static float beat(List<String> hearts, float age) {
        String last = hearts.get(hearts.size() - 1);
        float x = Mth.frac(age / (last.equals("cogwork") ? 36f : 26f)), v = knock(x, 0.12f) + 0.6f * knock(x, 0.34f);
        if (last.equals("wither")) v += 0.45f * knock(x, 0.54f);
        if (last.equals("cogwork")) v += 0.5f * knock(x, 0.42f) + 0.4f * knock(x, 0.48f);
        return Math.min(1, v);
    }

    private static float knock(float x, float at) {
        float a = (x - at) / 0.065f;
        return (float) Math.exp(-a * a);
    }

    /** Pose: that of the pieces of the trunk (y up, in blocks, its middle at 0). */
    static void chest(AbstractClientPlayer p, int stage, PoseStack pose, MultiBufferSource buffers, int light, int overlay, boolean armoured, float age) {
        List<String> hearts = TakenHearts.held(p);
        if (hearts.isEmpty() || shadows()) return;
        Shape s = shape(Mth.clamp(stage, 0, 3), hearts);
        if (s == null) return;
        float beat = beat(hearts, age), in = 1;
        Integer born = BORN.get(p.getId());
        if (born != null) {
            float t = (age - born) / 16f;
            if (t >= 1 || t < 0) BORN.remove(p.getId());
            else in = 1 - (1 - t) * (1 - t) * (1 - t) + 0.22f * Mth.sin(t * Mth.PI);        // it comes in, a little too far, and settles
        }
        float wide = (0.35f + 0.65f * in) * (1 + 0.018f * beat), deep = in * (1 + 0.07f * beat);
        pose.pushPose();
        pose.scale(1 / 16f, 1 / 16f, 1 / 16f);
        pose.translate(0f, 1.9f, armoured ? -3.12f : -2.5f);   // it grows from the bottom of the hollow
        pose.scale(wide, wide, deep);
        pose.translate(0f, -1.9f, 2.5f);
        draw(s, pose.last().pose(), pose.last().normal(), buffers, light, overlay, 0.35f + 0.5f * beat);
        pose.popPose();
    }

    // ---------------------------------------------------------------- in the hand
    /** Punchy lays flat on the palm what is held, and draws one's own hand as if it were seen from outside. */
    private static final boolean PALM = net.neoforged.fml.ModList.get().isLoaded("punchy");

    private static boolean body;                               // a living body is being drawn, with whatever it holds

    /** One's own hand, wherever its swing takes it: held as if seen from outside, but by no body. (Far away = a body drawn on a screen.) */
    private static boolean mine(ItemDisplayContext ctx, Matrix4f at) {
        if (body || ctx != ItemDisplayContext.THIRD_PERSON_RIGHT_HAND && ctx != ItemDisplayContext.THIRD_PERSON_LEFT_HAND) return false;
        return Minecraft.getInstance().options.getCameraType().isFirstPerson() && at.m30() * at.m30() + at.m31() * at.m31() + at.m32() * at.m32() < 36 && !shadows();
    }

    /** Keeps where the hand is and how big things are there, and stands the heart up for who looks. */
    private static void stand(PoseStack.Pose at, float turn) {
        Matrix4f m = at.pose();
        float size = (float) Math.cbrt(Math.abs(m.determinant3x3()));
        org.joml.Vector3f where = m.getTranslation(new org.joml.Vector3f());
        org.joml.Quaternionf eye = com.mojang.blaze3d.systems.RenderSystem.getModelViewMatrix().getNormalizedRotation(new org.joml.Quaternionf()).conjugate();
        where.add(eye.transform(new org.joml.Vector3f(0, 0.28f * size, 0)));
        eye.rotateY(turn * Mth.DEG_TO_RAD);
        m.translation(where).rotate(eye).scale(size);
        at.normal().rotation(eye);
    }

    private static final class InHand extends BlockEntityWithoutLevelRenderer {
        private static final float BIGGER = 1.18f;             // than what the model of the hand asks for

        InHand() {
            super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        }

        @Override
        public void renderByItem(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
            boolean lamp = stack.getItem() instanceof dev.porting.balance.guardian.WakeLamp;
            if (!(stack.getItem() instanceof BossHeartItem) && !lamp) return;
            String path = BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath(), heart = lamp ? dev.porting.balance.guardian.Wake.full(stack) ? "candeia_acesa" : "candeia" : path.substring(0, path.length() - "_heart".length());
            Shape s = shape(-1, List.of(heart));
            if (s == null) return;
            float beat = beat(List.of(heart), (Util.getMillis() % 3600000) / 50f), k = lamp ? BIGGER : BIGGER * (1 + 0.04f * beat);
            pose.pushPose();
            pose.translate(0.5f, 0.45f, 0.5f);
            if (PALM && mine(ctx, pose.last().pose())) stand(pose.last(), ctx == ItemDisplayContext.THIRD_PERSON_LEFT_HAND ? -14 : 14);
            pose.scale(k, k, k);
            pose.translate(-0.5f, -0.45f, -0.5f);
            draw(s, pose.last().pose(), pose.last().normal(), buffers, light, overlay, 0.35f + 0.5f * beat);
            pose.popPose();
        }
    }
}
