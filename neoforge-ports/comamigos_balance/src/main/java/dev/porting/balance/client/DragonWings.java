package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.util.Mth;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Matrix4f;

/**
 * The Dracônico's own wings, on every player of that race and at every stage: stubs of bone, a small unfinished pair,
 * the pair that glides, the pair that beats (sculpted by looks3d/drac_wings.py, exported by looks3d/export_beyond.py
 * into /heartforge_wings). The flight itself, its rules and the way the body lies stay with Fantastic Wings; its wing
 * model is not drawn on him (mixin.LayerWingsMixin), so there is only ever one pair. The movements are those of the
 * race forms (LineageAnim): at rest, walking, gliding, beating, a blow.
 */
public final class DragonWings {
    private DragonWings() {}

    private static final int BODY = 1;                                       // its bone in the skeleton of the worn forms
    private static final LineageGallery.Form[] FORMS = new LineageGallery.Form[4];
    private static final boolean[] READ = new boolean[4];
    private static final Map<UUID, Worn> WORN = new HashMap<>();

    private record Worn(int stage, LineageAnim anim) {}

    public static void register(IEventBus modBus, IEventBus bus) {
        modBus.addListener(EntityRenderersEvent.AddLayers.class, e -> {
            for (PlayerSkin.Model skin : e.getSkins()) if (e.getSkin(skin) instanceof LivingEntityRenderer<?, ?> r) add(r);
        });
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> WORN.clear());
        bus.addListener(ClientTickEvent.Post.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null || mc.isPaused()) return;
            for (AbstractClientPlayer p : mc.level.players()) {
                Worn w = worn(p);
                if (w != null) w.anim.tick(p);
            }
            if (mc.level.getGameTime() % 200 == 0) WORN.keySet().removeIf(id -> mc.level.getPlayerByUUID(id) == null);
        });
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void add(LivingEntityRenderer r) {
        r.addLayer(new Layer(r));
    }

    private static LineageGallery.Form form(int stage) {
        if (!READ[stage]) {
            READ[stage] = true;
            FORMS[stage] = LineageGallery.read("/heartforge_wings/draconico_" + stage + ".gz", "draconico" + stage);
        }
        return FORMS[stage];
    }

    /** The wings this player has on now; null for the other races, or if they could not be read. */
    private static Worn worn(AbstractClientPlayer p) {
        int[] st = DraconicClient.state(p);
        if (st == null) return null;
        Worn w = WORN.get(p.getUUID());
        if (w != null && w.stage == st[1]) return w;
        LineageGallery.Form f = form(st[1]);
        if (f == null) return null;
        w = new Worn(st[1], new LineageAnim(f.id(), f.kind(), f.anim().bones, true).alone());
        WORN.put(p.getUUID(), w);
        return w;
    }

    /** Are his wings ours to draw, or is he trying a form on (/linhagem)? Then Fantastic Wings does not draw its own. */
    public static boolean on(AbstractClientPlayer p) {
        if (LineageGallery.on(p)) return true;
        int[] st = DraconicClient.state(p);
        return st != null && form(st[1]) != null;
    }

    /** Is he in the air on them, laid down by Fantastic Wings? */
    static boolean flying(AbstractClientPlayer p) {
        Worn w = WORN.get(p.getUUID());
        return w != null && w.anim.carried();
    }

    private static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float limbSwing,
                           float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            PlayerModel<AbstractClientPlayer> m = getParentModel();
            if (p.isInvisible() || p.isSpectator() || !m.body.visible || LineageGallery.on(p)) return;
            Worn w = worn(p);
            if (w == null) return;
            LineageGallery.Form f = form(w.stage);
            Matrix4f[] joints = w.anim.joints(ageInTicks, 1f), at = new Matrix4f[joints.length];
            pose.pushPose();
            m.body.translateAndRotate(pose);
            pose.translate(0f, 6f / 16f, 0f);
            at[BODY] = LineageGallery.sculpted(pose).translate(0, -18, 0);    // the sculptures have their feet at 0
            pose.popPose();
            for (int b = BODY + 1; b < at.length; b++) {                      // from the trunk outwards; the rest of the skeleton is not needed
                int from = w.anim.bones.get(b).parent();
                if (from > 0 && at[from] != null) at[b] = new Matrix4f(at[from]).mul(joints[b]);
            }
            int brasa = DraconicClient.state(p)[0], overlay = LivingEntityRenderer.getOverlayCoords(p, 0f);
            float shade = DraconicClient.SCALE_K[brasa], draw = LivingEmbers.inhale(p);
            float heat = Mth.lerp(draw, DraconicClient.GLOW_K[brasa] * (0.88f + 0.12f * Mth.sin(ageInTicks * 0.11f)), 1f);
            for (int pass = 0; pass < 2; pass++) {
                boolean glow = pass == 1;
                VertexConsumer vc = null;
                for (LineageGallery.Mesh mesh : f.meshes()) {
                    if (mesh.glows() != glow || at[mesh.on()] == null) continue;
                    if (vc == null) vc = buffers.getBuffer(glow ? LineageGallery.GLOW_TYPE : LineageGallery.SOLID_TYPE);
                    LineageGallery.draw(vc, new Matrix4f(at[mesh.on()]).mul(mesh.local()), mesh.frames()[0], glow ? heat : shade, 0f, 0,
                            glow ? LightTexture.FULL_BRIGHT : light, overlay, false);
                }
            }
        }
    }
}
