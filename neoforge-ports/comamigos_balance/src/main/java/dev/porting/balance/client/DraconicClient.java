package dev.porting.balance.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.scores.PlayerTeam;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.data.ModelData;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Dracônico, volcanic lineage. The whole look is voxel sculpture (generator: drac3d/drac_vox.py), one set per
 * evolution stage and per bone, in three layers: "hug" = scales lying on the skin (hidden under armour on that part),
 * "out" = horns, spikes, fins, claws (always drawn), "glow" = the furnace showing between the scales. The tail is a
 * chain of segments that sways and lifts with the walk. The wings are in DragonWings. The server puts the player in team
 * hf_draconic_<brasa 0-3>.<stage 0-3> (tier.RaceTeams): the stage picks the models, the Brasa (gland fuel) only how
 * bright the glow is and how warm the scales look.
 */
public final class DraconicClient {
    private DraconicClient() {}

    private static final String[] BONES = {"head", "body", "arm_r", "arm_l", "leg_r", "leg_l"};
    /** glow strength and scale brightness per Brasa level: Cinzas, Brasa Fraca, Calor Estável, Fornalha Viva */
    static final float[] GLOW_K = {0.08f, 0.35f, 0.7f, 1.0f};
    static final float[] SCALE_K = {0.74f, 0.86f, 0.95f, 1.0f};
    private static final float HEAD_SCALE = 1.03f;      // clears the skin's hat layer

    private static final Set<String> NAMES = new HashSet<>();
    private static final int[] TAIL_N = new int[4];
    private static final float[] TAIL_LEN = new float[4];
    private static final float[] TAIL_BASE = {0f, -4.4f, 1.6f};
    private static final Map<String, List<BakedQuad>> QUADS = new HashMap<>();

    static {
        try (var in = DraconicClient.class.getResourceAsStream("/assets/comamigos_balance/drac_manifest.json")) {
            if (in != null) {
                JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                for (JsonElement e : o.getAsJsonArray("models")) NAMES.add(e.getAsString());
                JsonObject tail = o.getAsJsonObject("tail");
                for (int t = 0; t < 4; t++) {
                    JsonObject s = tail.getAsJsonObject(Integer.toString(t));
                    TAIL_N[t] = s.get("segments").getAsInt();
                    TAIL_LEN[t] = s.get("length").getAsFloat();
                }
                JsonArray b = o.getAsJsonArray("tail_base");
                for (int i = 0; i < 3; i++) TAIL_BASE[i] = b.get(i).getAsFloat();
            }
        } catch (Exception ignored) {
            NAMES.clear();
        }
    }

    private static ModelResourceLocation mrl(String name) {
        return ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/drac/" + name));
    }

    public static void register(IEventBus modBus) {
        modBus.addListener(ModelEvent.RegisterAdditional.class, e -> {
            for (String n : NAMES) e.register(mrl(n));
        });
        modBus.addListener(ModelEvent.BakingCompleted.class, e -> QUADS.clear());
        modBus.addListener(EntityRenderersEvent.AddLayers.class, e -> {
            for (PlayerSkin.Model skin : e.getSkins()) {
                if (e.getSkin(skin) instanceof LivingEntityRenderer<?, ?> r) add(r);
            }
        });
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void add(LivingEntityRenderer r) {
        r.addLayer(new Layer(r));
    }

    /** {brasa, stage} from the team hf_draconic_<b>.<t>, or null. */
    static int[] state(AbstractClientPlayer p) {
        PlayerTeam team = p.getTeam();
        if (team == null) return null;
        String n = team.getName();
        if (n.length() != 15 || !n.startsWith("hf_draconic_") || n.charAt(13) != '.') return null;
        int b = n.charAt(12) - '0', t = n.charAt(14) - '0';
        return b >= 0 && b <= 3 && t >= 0 && t <= 3 ? new int[]{b, t} : null;
    }

    /** The model's quads, read once (null when that piece doesn't exist for the stage). */
    private static List<BakedQuad> quads(String name) {
        if (!NAMES.contains(name)) return null;
        return QUADS.computeIfAbsent(name, n -> {
            BakedModel model = Minecraft.getInstance().getModelManager().getModel(mrl(n));
            RandomSource random = RandomSource.create(42);
            List<BakedQuad> out = new ArrayList<>(model.getQuads(null, null, random, ModelData.EMPTY, null));
            for (Direction d : Direction.values()) out.addAll(model.getQuads(null, d, random, ModelData.EMPTY, null));
            return out;
        });
    }

    private static boolean armoured(AbstractClientPlayer p, EquipmentSlot slot) {
        return p.getItemBySlot(slot).getItem() instanceof ArmorItem;
    }

    private static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float limbSwing,
                           float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            if (p.isInvisible() || p.isSpectator() || NAMES.isEmpty() || LineageGallery.on(p)) return;
            int[] st = state(p);
            if (st == null) return;
            int b = st[0], t = st[1];
            PlayerModel<AbstractClientPlayer> m = getParentModel();
            boolean slim = p.getSkin().model() == PlayerSkin.Model.SLIM;
            int overlay = LivingEntityRenderer.getOverlayCoords(p, 0f);
            ModelPart[] parts = {m.head, m.body, m.rightArm, m.leftArm, m.rightLeg, m.leftLeg};
            float[][] centre = {{0, -4, 0}, {0, 6, 0}, {slim ? -0.5f : -1f, 4, 0}, {slim ? 0.5f : 1f, 4, 0}, {0, 6, 0}, {0, 6, 0}};
            boolean chest = armoured(p, EquipmentSlot.CHEST);
            boolean legs = armoured(p, EquipmentSlot.LEGS) || armoured(p, EquipmentSlot.FEET);
            boolean[] bare = {!armoured(p, EquipmentSlot.HEAD), !chest, !chest, !chest, !legs, !legs};
            float k = SCALE_K[b];
            float draw = LivingEmbers.inhale(p);
            float rate = p.getHealth()<=8 ? .23f : p.isSleeping() ? .065f : .11f;
            float pulse = Mth.sin(ageInTicks * rate);
            float g = Mth.lerp(draw,GLOW_K[b]*(.86f+.14f*pulse),1f);       // the furnace breathes
            RenderType solidType = RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS);
            RenderType glowType = RenderType.eyes(InventoryMenu.BLOCK_ATLAS);

            for (int i = 0; i < parts.length; i++) {
                if (!parts[i].visible) continue;
                pose.pushPose();
                parts[i].translateAndRotate(pose);
                pose.translate(centre[i][0] / 16f, centre[i][1] / 16f, centre[i][2] / 16f);
                pose.mulPose(Axis.ZP.rotationDegrees(180));         // model space is y-up; the parts are y-down
                if (i == 1 && !chest) pose.scale(1f+.035f*draw,1f,1f+.018f*pulse+.09f*draw);
                if (i == 0) pose.scale(HEAD_SCALE, HEAD_SCALE, HEAD_SCALE);
                if (slim && (i == 2 || i == 3)) pose.scale(0.75f, 1f, 1f);
                String base = BONES[i] + "_" + t;
                VertexConsumer solid = buffers.getBuffer(solidType);
                if (bare[i]) draw(pose, solid, quads(base + "_hug"), k, light, overlay);
                draw(pose, solid, quads(base + "_out"), k, light, overlay);
                List<BakedQuad> glow = quads(base + "_glow");
                if (glow != null && bare[i]) draw(pose, buffers.getBuffer(glowType), glow, g, LightTexture.FULL_BRIGHT, overlay);
                pose.popPose();
            }

            if (!m.body.visible) return;
            // the tail: off the base of the spine, each segment turning a little on the one before
            int n = TAIL_N[t];
            float sp = Mth.clamp(limbSwingAmount * 1.4f, 0f, 1f);
            float tt = ageInTicks / 20f;
            boolean streaming = p.isFallFlying() || p.isVisuallySwimming() || DragonWings.flying(p);       // the body lies: the tail goes on from the legs
            pose.pushPose();
            m.body.translateAndRotate(pose);
            pose.translate(0f, 6f / 16f, 0f);
            pose.mulPose(Axis.ZP.rotationDegrees(180));
            pose.translate(TAIL_BASE[0] / 16f, TAIL_BASE[1] / 16f, TAIL_BASE[2] / 16f);
            for (int s = 0; s < n; s++) {
                float b0 = s == 0 ? (streaming ? -1.42f : -1.0f) : 0.10f + 0.012f * s;
                float l0 = s == 0 ? 0.55f : -0.04f;
                if (streaming && s > 0) b0 *= 0.25f;
                if (!streaming && p.isCrouching()) b0 += s==0 ? -.14f : .026f;
                if (!streaming && p.isSprinting() && s==0) b0 += .2f;
                float rx = -(b0 + sp * (streaming ? 0f : l0) + Mth.sin(tt * 2.1f - s * 0.5f) * 0.03f * (1 - sp)
                        + Mth.sin(limbSwing * 0.6662f - s * 0.4f) * 0.05f * sp);
                float ry = Mth.sin(tt * 1.3f - s * 0.55f) * (0.04f + 0.012f * s) * (1 - sp * 0.5f)
                        + Mth.sin(limbSwing * 0.6662f - s * 0.6f) * (0.06f + 0.02f * s) * sp;
                float rz = Mth.sin(tt * 1.3f - s * 0.55f) * 0.02f * s / n;
                pose.mulPose(Axis.XP.rotation(rx));
                pose.mulPose(Axis.YP.rotation(ry));
                pose.mulPose(Axis.ZP.rotation(rz));
                String name = "tail_" + t + "_" + s;
                draw(pose, buffers.getBuffer(solidType), quads(name), k, light, overlay);
                List<BakedQuad> glow = quads(name + "_glow");
                if (glow != null) draw(pose, buffers.getBuffer(glowType), glow, g, LightTexture.FULL_BRIGHT, overlay);
                pose.translate(0f, 0f, TAIL_LEN[t] / 16f);
            }
            pose.popPose();
        }

        private static void draw(PoseStack pose, VertexConsumer vc, List<BakedQuad> quads, float k, int light, int overlay) {
            if (quads == null) return;
            PoseStack.Pose last = pose.last();
            for (BakedQuad q : quads) vc.putBulkData(last, q, k, k, k, 1f, light, overlay, false);
        }
    }
}
