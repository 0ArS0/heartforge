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
 * Race looks sculpted in voxels (generators in looks3d/): Fiend, Ent and Elf (ears, eyes and tattoos by stage; at the height of the
 * line a tiara and a cloak). Same idea as client.DraconicClient: per
 * evolution stage and per bone, "hug" pieces lie on the skin (hidden under armour on that part), "out" pieces always
 * show, "glow" pieces shine, and some pieces are painted with the wearer's own skin (the Elf's ears). A look may have
 * a tail (chain of segments), palette variants (the Ent's leaves follow his water) and extras (the Ent's forest mask).
 * Which look, stage and variant comes from the race team the server keeps (tier.RaceTeams):
 * hf_fiend_<infusão 0-3>.<stage>, hf_ent_<leaf 0-3>[m].<stage>, hf_elf[_two].<stage>, hf_fallen_heart.<stage> (his own
 * reconstruction, not the race evolution).
 */
public final class RaceLookClient {
    private RaceLookClient() {}

    private static final String[] BONES = {"head", "body", "arm_r", "arm_l", "leg_r", "leg_l"};
    private static final float[] GLOW_K = {0.1f, 0.35f, 0.7f, 1.0f};
    private static final float[] ELF_K = {0f, 0.75f, 0.9f, 1.0f};
    private static final float HEAD_SCALE = 1.03f;

    private record Tail(int n, float len, float[] base, float aBase, float curl, float curlK, float lift, float sway) {}

    private static final class Look {
        final String name;
        final Set<String> names = new HashSet<>();
        final List<String> variants = new ArrayList<>();
        final Map<String, Tail> tails = new HashMap<>();
        final Map<String, float[][]> skin = new HashMap<>();

        Look(String name) {
            this.name = name;
            try (var in = RaceLookClient.class.getResourceAsStream("/assets/comamigos_balance/look_" + name + ".json")) {
                if (in == null) return;
                JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                for (JsonElement e : o.getAsJsonArray("models")) names.add(e.getAsString());
                for (JsonElement e : o.getAsJsonArray("variants")) variants.add(e.getAsString());
                for (var e : o.getAsJsonObject("tail").entrySet()) {
                    JsonObject t = e.getValue().getAsJsonObject(), a = t.getAsJsonObject("anim");
                    JsonArray b = t.getAsJsonArray("base");
                    tails.put(e.getKey(), new Tail(t.get("segments").getAsInt(), t.get("length").getAsFloat(),
                            new float[]{b.get(0).getAsFloat(), b.get(1).getAsFloat(), b.get(2).getAsFloat()},
                            a.get("base").getAsFloat(), a.get("curl").getAsFloat(), a.get("curl_k").getAsFloat(),
                            a.get("lift").getAsFloat(), a.get("sway").getAsFloat()));
                }
                for (var e : o.getAsJsonObject("skin").entrySet()) {
                    JsonArray qs = e.getValue().getAsJsonArray();
                    float[][] out = new float[qs.size()][];
                    for (int i = 0; i < out.length; i++) {
                        JsonArray q = qs.get(i).getAsJsonArray();
                        out[i] = new float[q.size()];
                        for (int j = 0; j < out[i].length; j++) out[i][j] = q.get(j).getAsFloat();
                    }
                    skin.put(e.getKey(), out);
                }
            } catch (Exception ignored) {
                names.clear();
            }
        }

        ModelResourceLocation mrl(String part) {
            return ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/look/" + name + "/" + part));
        }
    }

    private static final Look FIEND = new Look("fiend"), ENT = new Look("ent"), ELF = new Look("elf"), FALLEN = new Look("fallen");
    private static final Look[] LOOKS = {FIEND, ENT, ELF, FALLEN};
    private static final Map<String, List<BakedQuad>> QUADS = new HashMap<>();

    public static void register(IEventBus modBus) {
        modBus.addListener(ModelEvent.RegisterAdditional.class, e -> {
            for (Look l : LOOKS) {
                for (String n : l.names) {
                    if (n.endsWith("_glow")) e.register(l.mrl(n));
                    else for (String v : l.variants) e.register(l.mrl(n + v));
                }
            }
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

    private record State(Look look, String key, String variant, float glow, String extra) {}

    private static State state(AbstractClientPlayer p, float partialTick) {
        PlayerTeam team = p.getTeam();
        if (team == null) return null;
        String n = team.getName();
        int dot = n.lastIndexOf('.');
        if (!n.startsWith("hf_") || dot < 4 || dot != n.length() - 2) return null;
        char st = n.charAt(dot + 1);
        if (st < '0' || st > '3') return null;
        String key = String.valueOf(st), body = n.substring(3, dot);
        if (body.startsWith("fiend_") && body.length() == 7) {
            int i = body.charAt(6) - '0';
            return i >= 0 && i <= 3 ? new State(FIEND, key, "", GLOW_K[i], null) : null;
        }
        if (body.startsWith("ent_") && body.length() >= 5) {
            int h = body.charAt(4) - '0';
            return h >= 0 && h <= 3 ? new State(ENT, key, "_l" + h, 0.9f, body.endsWith("m") ? "mask" : null) : null;
        }
        if (body.equals("elf") || body.equals("elf_two")) {
            // eyes and tattoos: brighter with the stage, and more at night (the Elf's moon); the extra "sempre" (the ear
            // tips and their shine) is drawn even over a helmet - the ears stick out of it anyway. Under a helmet the eyes
            // move out to its face (the part "elmo", drawn only over armour).
            float night = Mth.clamp((1f - p.clientLevel.getSkyDarken(partialTick)) / 0.8f, 0f, 1f);
            return new State(ELF, key, "", ELF_K[st - '0'] * (0.65f + 0.35f * night), "sempre");
        }
        if (body.equals("fallen_heart")) return new State(FALLEN, key, "", beat(st - '0', p.tickCount + partialTick), null);
        return null;
    }

    /** The heart: nothing beats in the Oco, a stumbling beat in the Fragmentado, a steady double one from the Devorador on. */
    private static float beat(int stage, float age) {
        if (stage == 0) return 0.6f;
        float x = Mth.frac(age / 28f + (stage == 1 ? 0.45f * Mth.sin(age * 0.045f) : 0f));
        float a = (x - 0.12f) / 0.07f, b = (x - 0.36f) / 0.08f;
        return 0.62f + 0.38f * Math.min(1f, (float) (Math.exp(-a * a) + 0.65 * Math.exp(-b * b)));
    }

    private static List<BakedQuad> quads(Look look, String part) {
        String base = part.endsWith("_glow") ? part : part.substring(0, part.length());
        return QUADS.computeIfAbsent(look.name + "/" + base, k -> {
            BakedModel model = Minecraft.getInstance().getModelManager().getModel(look.mrl(part));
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
            if (p.isInvisible() || p.isSpectator() || LineageGallery.on(p)) return;
            State st = state(p, partialTick);
            if (st == null || (st.look.names.isEmpty() && st.look.skin.isEmpty())) return;
            Look look = st.look;
            PlayerModel<AbstractClientPlayer> m = getParentModel();
            boolean slim = p.getSkin().model() == PlayerSkin.Model.SLIM;
            int overlay = LivingEntityRenderer.getOverlayCoords(p, 0f);
            ModelPart[] parts = {m.head, m.body, m.rightArm, m.leftArm, m.rightLeg, m.leftLeg};
            float[][] centre = {{0, -4, 0}, {0, 6, 0}, {slim ? -0.5f : -1f, 4, 0}, {slim ? 0.5f : 1f, 4, 0}, {0, 6, 0}, {0, 6, 0}};
            boolean chest = armoured(p, EquipmentSlot.CHEST);
            boolean legs = armoured(p, EquipmentSlot.LEGS) || armoured(p, EquipmentSlot.FEET);
            boolean[] bare = {!armoured(p, EquipmentSlot.HEAD), !chest, !chest, !chest, !legs, !legs};
            float g = st.glow * (0.88f + 0.12f * Mth.sin(ageInTicks * 0.11f));
            RenderType solidType = RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS);
            RenderType glowType = RenderType.eyes(InventoryMenu.BLOCK_ATLAS);
            RenderType skinType = RenderType.entityCutoutNoCull(p.getSkin().texture());

            for (int i = 0; i < parts.length; i++) {
                if (!parts[i].visible) continue;
                pose.pushPose();
                parts[i].translateAndRotate(pose);
                pose.translate(centre[i][0] / 16f, centre[i][1] / 16f, centre[i][2] / 16f);
                pose.mulPose(Axis.ZP.rotationDegrees(180));         // model space is y-up; the parts are y-down
                if (i == 0) pose.scale(HEAD_SCALE, HEAD_SCALE, HEAD_SCALE);
                if (slim && (i == 2 || i == 3)) pose.scale(0.75f, 1f, 1f);
                boolean taken = i == 1 && look == FALLEN && TakenClient.carries(p);       // a taken heart beats there: his own makes room
                piece(pose, buffers, look, (taken && !st.key.equals("0") ? "body-tomado" : BONES[i]) + "_" + st.key, st.variant, bare[i], 1f, g, light, overlay, solidType, glowType);
                if (st.extra != null)
                    piece(pose, buffers, look, BONES[i] + "-" + st.extra + "_" + st.key, st.variant, true, 1f, g, light, overlay, solidType, glowType);
                if (taken) {
                    if (!bare[i]) {
                        pose.pushPose();
                        pose.translate(0f, 0f, -0.09f / 16f);
                        piece(pose, buffers, look, "body-moldura_" + st.key, st.variant, true, 1f, g, light, overlay, solidType, glowType);
                        pose.popPose();
                    }
                    TakenClient.chest(p, st.key.charAt(0) - '0', pose, buffers, light, overlay, !bare[i], ageInTicks);
                } else if (!bare[i])   // what shows on the armour itself (the Elf's eyes on the face of the helmet)
                    piece(pose, buffers, look, BONES[i] + "-elmo_" + st.key, st.variant, true, 1f, g, light, overlay, solidType, glowType);
                float[][] sk = look.skin.get(BONES[i] + "_" + st.key);
                if (sk != null) skin(pose, buffers.getBuffer(skinType), sk, light, overlay);
                pose.popPose();
            }

            Tail tail = look.tails.get(st.key);
            if (tail == null || !m.body.visible) return;
            float sp = Mth.clamp(limbSwingAmount * 1.4f, 0f, 1f);
            float tt = ageInTicks / 20f;
            boolean streaming = p.isFallFlying() || p.isVisuallySwimming();
            pose.pushPose();
            m.body.translateAndRotate(pose);
            pose.translate(0f, 6f / 16f, 0f);
            pose.mulPose(Axis.ZP.rotationDegrees(180));
            pose.translate(tail.base[0] / 16f, tail.base[1] / 16f, tail.base[2] / 16f);
            for (int s = 0; s < tail.n; s++) {
                float b0 = s == 0 ? (streaming ? Math.max(tail.aBase, -0.2f) : tail.aBase) : tail.curl + tail.curlK * s;
                float l0 = s == 0 ? tail.lift : -0.04f;
                if (streaming && s > 0) b0 *= 0.25f;
                float rx = -(b0 + sp * (streaming ? 0f : l0) + Mth.sin(tt * 2.1f - s * 0.5f) * 0.03f * (1 - sp)
                        + Mth.sin(limbSwing * 0.6662f - s * 0.4f) * 0.05f * sp);
                float ry = (Mth.sin(tt * 1.3f - s * 0.55f) * (0.04f + 0.012f * s) * (1 - sp * 0.5f)
                        + Mth.sin(limbSwing * 0.6662f - s * 0.6f) * (0.06f + 0.02f * s) * sp) * tail.sway;
                float rz = Mth.sin(tt * 1.3f - s * 0.55f) * 0.02f * s / tail.n;
                pose.mulPose(Axis.XP.rotation(rx));
                pose.mulPose(Axis.YP.rotation(ry));
                pose.mulPose(Axis.ZP.rotation(rz));
                String name = "tail_" + st.key + "_" + s;
                if (look.names.contains(name)) draw(pose, buffers.getBuffer(solidType), quads(look, name + st.variant), 1f, light, overlay);
                if (look.names.contains(name + "_glow"))
                    draw(pose, buffers.getBuffer(glowType), quads(look, name + "_glow"), g, LightTexture.FULL_BRIGHT, overlay);
                pose.translate(0f, 0f, tail.len / 16f);
            }
            pose.popPose();
        }

        private static void piece(PoseStack pose, MultiBufferSource buffers, Look look, String base, String variant, boolean bare,
                                  float k, float g, int light, int overlay, RenderType solidType, RenderType glowType) {
            if (bare && look.names.contains(base + "_hug")) draw(pose, buffers.getBuffer(solidType), quads(look, base + "_hug" + variant), k, light, overlay);
            if (look.names.contains(base + "_out")) draw(pose, buffers.getBuffer(solidType), quads(look, base + "_out" + variant), k, light, overlay);
            if (bare && look.names.contains(base + "_glow"))
                draw(pose, buffers.getBuffer(glowType), quads(look, base + "_glow"), g, LightTexture.FULL_BRIGHT, overlay);
        }

        private static void draw(PoseStack pose, VertexConsumer vc, List<BakedQuad> quads, float k, int light, int overlay) {
            PoseStack.Pose last = pose.last();
            for (BakedQuad q : quads) vc.putBulkData(last, q, k, k, k, 1f, light, overlay, false);
        }

        /** Pieces painted with the wearer's own skin: each quad takes one texel from the cheek on its side of the head. */
        private static void skin(PoseStack pose, VertexConsumer vc, float[][] quads, int light, int overlay) {
            PoseStack.Pose last = pose.last();
            for (int i = 0; i < quads.length; i++) {
                float[] q = quads[i];
                float cx = (q[0] + q[3] + q[6] + q[9]) / 4f;
                float u = ((cx > 0 ? 2 : 18) + (i % 3) + 0.5f) / 64f, v = (12 + ((i / 3) % 2) + 0.5f) / 64f;
                float s = q[15];
                for (int c = 0; c < 4; c++) {
                    vc.addVertex(last, q[c * 3], q[c * 3 + 1], q[c * 3 + 2]).setColor(s, s, s, 1f).setUv(u, v).setOverlay(overlay)
                            .setLight(light).setNormal(last, q[12], q[13], q[14]);
                }
            }
        }
    }
}
