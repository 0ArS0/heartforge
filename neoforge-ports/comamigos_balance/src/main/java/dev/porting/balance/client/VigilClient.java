package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.porting.balance.guardian.Vigil;
import dev.porting.balance.guardian.Wake;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CandleBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import net.neoforged.neoforge.fluids.FluidStack;
import org.joml.Matrix4f;

/** What is seen of the wake of the unburied: the blood that runs out into signs on the ground, the five flames, the lamp, and the heart that rises over it. */
public final class VigilClient {
    private VigilClient() {}

    private static ResourceLocation id(String p) { return ResourceLocation.fromNamespaceAndPath("comamigos_balance", p); }

    /** Each of them bleeds his own colour (gen_blood.py). */
    private static ResourceLocation blood(String who, String how) { return id("block/sangue_" + (who != null && Wake.NAMES.contains(who) ? who : Wake.NAMES.getFirst()) + how); }

    public static void register(IEventBus modBus) {
        modBus.addListener(EntityRenderersEvent.RegisterRenderers.class, e -> e.registerEntityRenderer(Wake.VIGIL.get(), Scene::new));
        modBus.addListener(FMLClientSetupEvent.class, e -> e.enqueueWork(() -> ItemProperties.register(Wake.LAMP.get(), id("cheia"), (s, l, who, seed) -> Wake.full(s) ? 1 : 0)));
        modBus.addListener(FMLClientSetupEvent.class, e -> e.enqueueWork(() -> {
            for (Item it : List.of(Wake.FLASK.get(), Wake.BUCKET.get())) ItemProperties.register(it, id("de_quem"), (s, l, who, seed) -> Math.max(0, Wake.NAMES.indexOf(s.get(Wake.OF))) / 8f);
        }));
        modBus.addListener(RegisterClientExtensionsEvent.class, e -> e.registerFluidType(new IClientFluidTypeExtensions() {
            @Override public ResourceLocation getStillTexture() { return blood(null, ""); }
            @Override public ResourceLocation getFlowingTexture() { return blood(null, "_corrente"); }
            @Override public ResourceLocation getStillTexture(FluidStack f) { return blood(f.get(Wake.OF), ""); }
            @Override public ResourceLocation getFlowingTexture(FluidStack f) { return blood(f.get(Wake.OF), "_corrente"); }
        }, Wake.OIL_TYPE.get()));
    }

    private static final class Scene extends EntityRenderer<Vigil> {
        private static final ResourceLocation SIGN = id("textures/entity/vigilia.png");
        private static final int HALF = 7, WIDE = 2 * HALF + 1;
        private static final BlockState OUT = Blocks.RED_CANDLE.defaultBlockState().setValue(CandleBlock.CANDLES, 3), LIT = OUT.setValue(CandleBlock.LIT, true);

        /** Where the ground is under each part of the drawing, looked at again now and then. */
        private static final class Ground {
            final double[] y = new double[WIDE * WIDE];
            int at = -99;
        }

        Scene(EntityRendererProvider.Context c) { super(c); }

        @Override public ResourceLocation getTextureLocation(Vigil v) { return SIGN; }

        @Override public void render(Vigil v, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
            if (TakenClient.shadows()) return;
            float t = v.shownTime + partial, open = Mth.clamp(t / Vigil.OPENS, 0, 1), done = Mth.clamp((t - Vigil.OPENS) / Vigil.WATCH, 0, 1), end = Mth.clamp((t - Vigil.OPENS - Vigil.WATCH) / Vigil.CLOSES, 0, 1);
            Ground g = v.shown instanceof Ground q ? q : null;
            if (g == null) v.shown = g = new Ground();
            if (v.tickCount - g.at > 20 || g.at < 0) {
                g.at = v.tickCount;
                for (int i = 0; i < WIDE; i++) for (int k = 0; k < WIDE; k++) g.y[i * WIDE + k] = Vigil.floor(v.level(), v.blockPosition(), i - HALF, k - HALF) - v.getY();
            }
            sign(v, g, pose.last().pose(), buffers.getBuffer(RenderType.entityTranslucentEmissive(SIGN)), t, open, done, end);
            var blocks = Minecraft.getInstance().getBlockRenderer();
            for (int i = 0; i < Vigil.LIGHTS; i++) {
                float in = Mth.clamp((t - 14 - 6 * i) / 8, 0, 1);
                if (in <= 0) continue;
                boolean burns = v.burns(i), shivers = v.shivers(i);
                double x = Vigil.x(i), z = Vigil.z(i), y = at(g, x, z);
                pose.pushPose();
                pose.translate(x, y - 0.5 * (1 - in), z);
                pose.mulPose(Axis.YP.rotationDegrees(i * 72 + 20));
                pose.scale(1.5f, 1.5f, 1.5f);
                pose.translate(-0.5, 0, -0.5);
                blocks.renderSingleBlock(burns ? LIT : OUT, pose, buffers, burns ? LightTexture.FULL_BRIGHT : light, OverlayTexture.NO_OVERLAY, net.neoforged.neoforge.client.model.data.ModelData.EMPTY, null);
                pose.popPose();
                if (burns) flame(v, x, y, z, i, shivers, t, partial);
            }
            // the lamp stands in the middle; the heart comes up out of it, turning slowly, and beats faster and faster
            float beat = beats(t, done, end), rise = Mth.sin(open * Mth.HALF_PI), up = 1.25f + 0.35f * rise + 0.9f * done + 1.1f * end * end + 0.05f * Mth.sin(t * 0.06f);
            if (!v.failed()) {
                pose.pushPose();
                pose.mulPose(Axis.YP.rotationDegrees(180 - v.getYRot()));
                pose.translate(-0.5, 0, -0.5);
                if (end < 0.5f) TakenClient.sculpture("candeia_acesa", pose, buffers, lit(light), 0.7f + 0.3f * Mth.sin(t * 0.7f) * Mth.sin(t * 0.23f));
                pose.popPose();
                float k = (0.75f + 0.45f * done + 0.5f * end * end) * (1 + 0.09f * beat) * Mth.clamp(open * 2.5f - 0.6f, 0, 1) * Mth.clamp((1 - end) * 8, 0, 1);
                if (k > 0.01f) {
                    pose.pushPose();
                    pose.translate(0, up + 0.5f, 0);
                    pose.mulPose(Axis.YP.rotationDegrees(t * (1.2f + 3 * end)));
                    pose.scale(k, k, k);
                    pose.translate(-0.5, -0.45, -0.5);
                    TakenClient.sculpture(v.who(), pose, buffers, lit(light), 0.25f + 0.3f * done + 0.45f * beat);
                    pose.popPose();
                }
            }
            super.render(v, yaw, partial, pose, buffers, light);
        }

        /** What stands by five flames is never black. */
        private static int lit(int light) { return LightTexture.pack(Math.max(13, LightTexture.block(light)), LightTexture.sky(light)); }

        private static float beats(float t, float done, float end) {
            float every = end > 0 ? 9 : 40 - 18 * done, x = Mth.frac(t / every), a = (x - 0.1f) / 0.08f, b = (x - 0.32f) / 0.08f;
            return Math.min(1, (float) (Math.exp(-a * a) + 0.6 * Math.exp(-b * b)));
        }

        private static double at(Ground g, double x, double z) {
            double y = g.y[Mth.clamp(Mth.floor(x + 0.5) + HALF, 0, WIDE - 1) * WIDE + Mth.clamp(Mth.floor(z + 0.5) + HALF, 0, WIDE - 1)];
            return Double.isNaN(y) ? 0 : y;
        }

        /** Particles are thrown once a tick, whatever the number of frames. */
        private static void flame(Vigil v, double x, double y, double z, int i, boolean shivers, float t, float partial) {
            if (Minecraft.getInstance().isPaused() || v.tickCount == v.shownParticles) return;
            if (i == Vigil.LIGHTS - 1 || !others(v, i)) v.shownParticles = v.tickCount;
            Level l = v.level();
            var r = l.random;
            double px = v.getX() + x, py = v.getY() + y + 0.72, pz = v.getZ() + z;
            if (shivers) {                                                        // it lies down in the wind, and smokes
                double a = t * 0.9 + i;
                l.addParticle(ParticleTypes.SMALL_FLAME, px, py + 0.08, pz, 0.07 * Math.cos(a), 0.01, 0.07 * Math.sin(a));
                if (r.nextInt(2) == 0) l.addParticle(ParticleTypes.SMOKE, px, py + 0.2, pz, 0.05 * Math.cos(a), 0.03, 0.05 * Math.sin(a));
            } else if (r.nextInt(3) == 0) l.addParticle(ParticleTypes.FLAME, px + (r.nextDouble() - 0.5) * 0.12, py + 0.1, pz + (r.nextDouble() - 0.5) * 0.12, 0, 0.012, 0);
        }

        private static boolean others(Vigil v, int i) {
            for (int k = i + 1; k < Vigil.LIGHTS; k++) if (v.burns(k)) return true;
            return false;
        }

        /** One square for each block of ground, so that it lies over steps; it runs out from the middle, and what has been watched is gold. */
        private static void sign(Vigil v, Ground g, Matrix4f m, VertexConsumer out, float t, float open, float done, float end) {
            float reach = open * (HALF + 1.5f), gone = v.failed() ? 0.35f : 1, pulse = 0.82f + 0.18f * Mth.sin(t * 0.12f);
            int cut = 2;                                                          // each square in four, for the edge of what is gold
            float u = 1f / (WIDE * cut);
            for (int i = 0; i < WIDE * cut; i++) for (int k = 0; k < WIDE * cut; k++) {
                double h = g.y[i / cut * WIDE + k / cut];
                if (Double.isNaN(h)) continue;
                float x = (i + 0.5f) / cut - HALF - 0.5f, z = (k + 0.5f) / cut - HALF - 0.5f, d = Mth.sqrt(x * x + z * z);
                if (d > HALF + 0.6f) continue;
                float a = Mth.clamp(reach - d, 0, 1) * gone;
                if (a <= 0) continue;
                float turn = (float) (Mth.atan2(x, z) / Mth.TWO_PI);
                if (turn < 0) turn++;
                boolean gold = turn < done && !v.failed();
                float s = (gold ? 1 : 0.8f) * pulse * (1 + 0.6f * end);
                int red = (int) Math.min(255, (gold ? 255 : 176) * s), green = (int) Math.min(255, (gold ? 158 : 22) * s), blue = (int) Math.min(255, (gold ? 58 : 16) * s), c = (int) (235 * a) << 24 | red << 16 | green << 8 | blue;
                float x0 = x - 0.5f / cut, x1 = x + 0.5f / cut, z0 = z - 0.5f / cut, z1 = z + 0.5f / cut, y = (float) h + 0.02f, u0 = i * u, v0 = k * u;
                put(out, m, x0, y, z0, u0, v0, c);
                put(out, m, x0, y, z1, u0, v0 + u, c);
                put(out, m, x1, y, z1, u0 + u, v0 + u, c);
                put(out, m, x1, y, z0, u0 + u, v0, c);
            }
        }

        private static void put(VertexConsumer o, Matrix4f m, float x, float y, float z, float u, float v, int c) {
            o.addVertex(m, x, y, z).setColor(c).setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT).setNormal(0, 1, 0);
        }
    }
}
