package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ElytraItem;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.scores.PlayerTeam;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Elf from the Ascended stage on (2 and 3, teams hf_elf[_two].2/.3): a cloak of night with the moon on it, hanging
 * from the shoulders and moving like cloth. It is five hinged strips, each a damped spring chasing the angle the
 * wearer's motion asks of it, the lower ones a little softer and dragged by the one above. So it hangs close when
 * standing and sways a little, trails behind when running (more at the hem), flaps with the stride, swings aside when
 * turning, and follows a jump: thrown up as the body springs off, open in the air, down at once on landing.
 * Its shape (narrow at the shoulders, leaves at the hem) is in the textures, painted by looks3d/elf_cloak.py: one per
 * phase of the moon, so the moon on the cloak is the one in the sky, dark at the new moon. At the height of the line
 * (3) moon, stars and leaf veins shine, more at night; on the Ascended they are only painted.
 * It takes the place of the wearer's own cape (mixin.ElfCloakCapeMixin, and ElfCloakWaveyMixin for WaveyCapes, which
 * draws capes with a layer of its own). Light: the springs run only for Elves within 64 blocks, ten quads a cloak (five
 * more for the shine), nothing on the server. None over an elytra or a robe that has a cape
 * of its own (Iron's Pyromancer and Electromancer), for the invisible, or for spectators. Over sculpted (GeckoLib)
 * armour, which stands further off the body than vanilla armour, it hangs a little further out.
 */
public final class ElfCloakClient {
    private ElfCloakClient() {}

    private static final int SEGMENTS = 5;
    private static final float WIDTH = 12f, LENGTH = 22f, THICK = 0.4f;   // model pixels
    private static final float TEX_W = 24f, TEX_H = 44f, LINING_U = 32f, ATLAS = 64f;   // texels (looks3d/elf_cloak.py)
    private static final ResourceLocation[] TEX = new ResourceLocation[8], GLOW = new ResourceLocation[8];

    static {
        for (int i = 0; i < 8; i++) {
            TEX[i] = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "textures/entity/elf_cloak_" + i + ".png");
            GLOW[i] = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "textures/entity/elf_cloak_glow_" + i + ".png");
        }
    }

    /** The cloth of one wearer: per strip its angle back from hanging straight (degrees), the speed of that angle,
     *  and last tick's angle (to draw between ticks); and the sideways swing of the whole cloak. */
    private static final class Cloth {
        final float[] ang = new float[SEGMENTS], vel = new float[SEGMENTS], prev = new float[SEGMENTS];
        float side, sideVel, prevSide;
        boolean wasGround = true;   // last tick: standing (or swimming, riding, flying), so not jumping or falling
        boolean fresh = true;
    }

    private static final Map<AbstractClientPlayer, Cloth> CLOTH = new WeakHashMap<>();

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(EntityRenderersEvent.AddLayers.class, e -> {
            for (PlayerSkin.Model skin : e.getSkins()) if (e.getSkin(skin) instanceof LivingEntityRenderer<?, ?> r) add(r);
        });
        gameBus.addListener(ClientTickEvent.Post.class, e -> tick());
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void add(LivingEntityRenderer r) {
        r.addLayer(new Layer(r));
    }

    /** Item classes by what they are, looked up by interface name so that neither mod is needed to compile. */
    private static final ClassValue<Boolean> OWN_CAPE = implementing("io.redspace.ironsspellbooks.item.armor.IArmorCapeProvider");
    private static final ClassValue<Boolean> SCULPTED = implementing("software.bernie.geckolib.animatable.GeoItem");

    private static ClassValue<Boolean> implementing(String name) {
        return new ClassValue<>() {
            @Override
            protected Boolean computeValue(Class<?> type) {
                for (Class<?> c = type; c != null; c = c.getSuperclass())
                    for (Class<?> i : c.getInterfaces()) if (has(i, name)) return true;
                return false;
            }

            private boolean has(Class<?> i, String n) {
                if (i.getName().equals(n)) return true;
                for (Class<?> j : i.getInterfaces()) if (has(j, n)) return true;
                return false;
            }
        };
    }

    /** The Elf's stage (2 or 3) if the cloak is drawn on this player (and so their own cape is not:
     *  mixin.ElfCloakCapeMixin), else 0. */
    public static int stage(AbstractClientPlayer p) {
        PlayerTeam t = p.getTeam();
        int preview = LineageGallery.cloak(p);
        if (t == null && preview < 0 || p.isInvisible() || p.isSpectator()) return 0;
        var chest = p.getItemBySlot(EquipmentSlot.CHEST).getItem();
        if (chest instanceof ElytraItem || OWN_CAPE.get(chest.getClass())) return 0;
        if (preview >= 0) return preview;
        return switch (t.getName()) {
            case "hf_elf.2", "hf_elf_two.2" -> 2;
            case "hf_elf.3", "hf_elf_two.3" -> 3;
            default -> 0;
        };
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            CLOTH.clear();
            return;
        }
        if (mc.isPaused()) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        for (AbstractClientPlayer p : mc.level.players()) {
            if (stage(p) == 0 || p.distanceToSqr(cam) > 64 * 64) {
                CLOTH.remove(p);
                continue;
            }
            step(p, CLOTH.computeIfAbsent(p, k -> new Cloth()));
        }
    }

    /** One tick of the cloth: where each strip wants to be, then the springs. */
    private static void step(AbstractClientPlayer p, Cloth c) {
        double vx = p.getX() - p.xo, vy = p.getY() - p.yo, vz = p.getZ() - p.zo;   // blocks this tick
        float yaw = p.yBodyRot * Mth.DEG_TO_RAD;
        float fwd = (float) (-vx * Mth.sin(yaw) + vz * Mth.cos(yaw));     // along the way the body faces
        float lat = (float) (vx * Mth.cos(yaw) + vz * Mth.sin(yaw));      // to its side
        float run = Mth.clamp(fwd / 0.28f, -0.5f, 2.2f);                  // 1: sprinting on foot, ~0.75 walking
        float turn = Mth.wrapDegrees(p.yBodyRot - p.yBodyRotO);           // degrees this tick
        float fall = (float) Math.max(-vy, 0.0);
        // jumping or falling; the ground is told by onGround, as the speed alone misses most landings
        boolean air = !p.onGround() && !p.isInWater() && !p.isPassenger() && !p.getAbilities().flying;
        boolean jumped = c.wasGround && air && vy > 0.05;                // pushed off the ground
        boolean landed = !c.wasGround && !air;                            // came down
        c.wasGround = !air;
        boolean crouch = p.isCrouching();
        float stride = Mth.sin(p.walkDist * 6f) * p.bob;                  // the step, as the vanilla cape feels it

        for (int s = 0; s < SEGMENTS; s++) {
            float k = s / (SEGMENTS - 1f);                                // 0 at the collar, 1 at the hem
            float rest = 3f + 2f * k                                      // hanging: a little out over the back
                    + Math.max(run, 0f) * (10f + 16f * k)                 // going forward it trails behind, the hem most
                    + stride * 40f * (0.3f + 0.7f * k)
                    + (crouch ? 22f * (1f - 0.4f * k) : 0f);
            // in the air it opens, more as a fall speeds up, but never up past the head (the hem at most ~80 deg)
            float lift = air ? (16f + Math.min(fall * 40f, 24f)) * (0.4f + 0.6f * k) : 0f;
            float target = Mth.clamp(rest + lift, 1f, 80f);               // never in through the legs
            if (c.fresh) {
                c.ang[s] = c.prev[s] = target;
                continue;
            }
            float stiff = (air ? 0.45f : 0.40f) - 0.12f * k;              // the hem answers a little later than the collar
            float v = c.vel[s] + (target - c.ang[s]) * stiff;
            if (s > 0) v += (c.ang[s - 1] - c.ang[s]) * 0.10f;            // the strip above drags this one along
            if (jumped) v += 10f * (0.5f + 0.5f * k);                     // the jump throws it up at once
            if (landed) v = Math.min(v, 0f) - Math.max(c.ang[s] - rest, 0f) * 0.55f;   // and the landing slaps it down
            v *= 0.62f;
            c.vel[s] = v;
            c.prev[s] = c.ang[s];
            c.ang[s] = Mth.clamp(c.ang[s] + v, 0f, 85f);
        }
        // stepping to one side, or turning, leaves the hem behind on the other (positive: towards the wearer's right)
        float sideTarget = Mth.clamp(lat * 60f + turn * 0.8f, -25f, 25f);
        c.prevSide = c.side;
        if (c.fresh) {
            c.side = c.prevSide = sideTarget;
        } else {
            c.sideVel = (c.sideVel + (sideTarget - c.side) * 0.2f) * 0.75f;
            c.side += c.sideVel;
        }
        c.fresh = false;
    }

    private static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float limbSwing,
                           float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            int stage = stage(p);
            if (stage == 0 || !getParentModel().body.visible) return;
            Cloth c = CLOTH.get(p);
            boolean crouch = p.isCrouching();
            var chestItem = p.getItemBySlot(EquipmentSlot.CHEST);
            boolean chest = !chestItem.isEmpty();
            float sculpted = chest && SCULPTED.get(chestItem.getItem().getClass()) ? 1.5f : 0f;   // px further out
            float side = c == null ? 0f : Mth.lerp(partialTick, c.prevSide, c.side);
            float run = c == null ? 0f : Mth.clamp((c.ang[SEGMENTS - 1] - 5f) / 26f, 0f, 1f);

            pose.pushPose();
            pose.translate(0f, 0f, 0.125f);
            // where the vanilla cloak sits (PlayerModel.setupAnim: lower when crouching, out over a chestplate), with z
            // mirrored: vanilla turns its cape round, this one is drawn facing back already. +1: the outside of the cloth.
            float oy = chest ? (crouch ? 0.8f : -0.85f) : (crouch ? 1.85f : 0f);
            float oz = chest ? (crouch ? -0.3f : 1.1f) : (crouch ? -1.4f : 0f);
            pose.translate(0f, oy / 16f, (oz + 1f + sculpted) / 16f);
            pose.mulPose(Axis.ZP.rotationDegrees(side * 0.5f));

            int phase = Math.floorMod(p.level().getMoonPhase(), 8);
            int overlay = LivingEntityRenderer.getOverlayCoords(p, 0f);
            float night = Mth.clamp((1f - p.clientLevel.getSkyDarken(partialTick)) / 0.8f, 0f, 1f);
            float glow = (0.3f + 0.7f * night) * (0.9f + 0.1f * Mth.sin(ageInTicks * 0.08f));
            VertexConsumer cloth = buffers.getBuffer(RenderType.entityCutoutNoCull(TEX[phase]));
            float seg = LENGTH / SEGMENTS, segV = TEX_H / SEGMENTS;
            PoseStack.Pose[] strips = stage == 3 ? new PoseStack.Pose[SEGMENTS] : null;   // kept for the shine pass only
            float before = 0f;
            for (int s = 0; s < SEGMENTS; s++) {
                float a = c == null ? 3f + 0.5f * s : Mth.lerp(partialTick, c.prev[s], c.ang[s]);
                // a slow ripple running down the cloth, a little stronger in motion
                a += Mth.sin(ageInTicks * (0.16f + 0.1f * run) - s * 1.1f) * (0.6f + 2.4f * run) * s / (SEGMENTS - 1f);
                pose.mulPose(Axis.XP.rotationDegrees(a - before));
                if (s > 0) pose.mulPose(Axis.ZP.rotationDegrees(side * 0.04f));
                before = a;
                PoseStack.Pose last = pose.last();
                if (strips != null) strips[s] = last.copy();
                float v0 = s * segV, v1 = v0 + segV;
                face(last, cloth, seg, 0f, 0f, v0, v1, 1f, 1f, light, overlay);                          // outside
                face(last, cloth, seg, -THICK / 16f, LINING_U, v0, v1, -1f, 1f, light, overlay);          // lining
                pose.translate(0f, seg / 16f, 0f);
            }
            if (stage == 3) {
                VertexConsumer shine = buffers.getBuffer(RenderType.eyes(GLOW[phase]));
                for (int s = 0; s < SEGMENTS; s++)
                    face(strips[s], shine, seg, 0f, 0f, s * segV, (s + 1) * segV, 1f, glow, LightTexture.FULL_BRIGHT, overlay);
            }
            pose.popPose();
        }

        /** One strip of cloth, seg pixels tall. Seen from behind the wearer the texture reads left to right: the
         *  wearer's right (model -x) is the viewer's right. Wound counter-clockwise as seen from the side it faces
         *  (nz): the outside from behind, the lining from the front. The cloth's own render type draws both sides
         *  anyway, but the shine's (eyes) culls, and wound the other way round it was never seen from behind. */
        private static void face(PoseStack.Pose last, VertexConsumer vc, float seg, float z, float u0, float v0, float v1,
                                 float nz, float k, int light, int overlay) {
            float x = WIDTH / 2f / 16f, y = seg / 16f;
            float ua = u0 / ATLAS, ub = (u0 + TEX_W) / ATLAS, va = v0 / ATLAS, vb = v1 / ATLAS;
            if (nz > 0f) {
                vertex(last, vc, x, 0f, z, ua, va, nz, k, light, overlay);
                vertex(last, vc, x, y, z, ua, vb, nz, k, light, overlay);
                vertex(last, vc, -x, y, z, ub, vb, nz, k, light, overlay);
                vertex(last, vc, -x, 0f, z, ub, va, nz, k, light, overlay);
            } else {
                vertex(last, vc, x, 0f, z, ua, va, nz, k, light, overlay);
                vertex(last, vc, -x, 0f, z, ub, va, nz, k, light, overlay);
                vertex(last, vc, -x, y, z, ub, vb, nz, k, light, overlay);
                vertex(last, vc, x, y, z, ua, vb, nz, k, light, overlay);
            }
        }

        private static void vertex(PoseStack.Pose last, VertexConsumer vc, float x, float y, float z, float u, float v,
                                   float nz, float k, int light, int overlay) {
            vc.addVertex(last, x, y, z).setColor(k, k, k, 1f).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(last, 0f, 0f, nz);
        }
    }
}
