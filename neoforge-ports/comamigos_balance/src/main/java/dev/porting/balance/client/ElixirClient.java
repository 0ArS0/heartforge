package dev.porting.balance.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.porting.balance.tier.ElixirItem;
import dev.porting.balance.tier.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import net.neoforged.neoforge.client.model.data.ModelData;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Elixires Purificadores: a voxel flask of see-through glass (frame + glass pieces from gauntlet3d/elixir_vox.py) with
 * its liquid drawn here, voxel by voxel, every frame. The liquid always lies level with the world however the flask is
 * held (so it runs toward the mouth when the flask is tipped to drink), keeps its volume, and in the hands of the one
 * playing it sloshes: its surface is a damped spring pushed by the player's own starts, stops, jumps and turns. It
 * drains while being drunk.
 */
public final class ElixirClient {
    private ElixirClient() {}

    // the belly of the flask, in voxels (1/32 block): the same measures as in elixir_vox.py
    private static final int W = 16, H = 24, D = 16;
    private static final float CX = 7.5f, CZ = 7.5f, BY = 7.0f, BR = 5.6f, SQ = 1.06f, WALL = 1.0f, FILL = 0.72f;
    private static final float S = 1f / 32f, OX = 0.5f - W * S / 2, OY = 0.5f - H * S / 2, OZ = 0.5f - D * S / 2;
    /** deep, body, surface colour of each level's liquid */
    private static final int[][] LIQUID = {
            {0x449024, 0x5FB234, 0xB9EE86}, {0x1C5CCC, 0x2B82EA, 0x96CDFF}, {0xCF550A, 0xEE7614, 0xFFC266},
            {0xC81E58, 0xE83C78, 0xFFA0C0}, {0x6628BE, 0x8440E0, 0xC8A0FF}, {0xACD0E4, 0xC8E6F4, 0xF0FAFE},
            {0xFCD038, 0xFFE468, 0xFFF8CC}};
    private static final int[][] DIRS = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};
    private static final int[][][] QUAD = {
            {{1, 0, 0}, {1, 1, 0}, {1, 1, 1}, {1, 0, 1}}, {{0, 0, 1}, {0, 1, 1}, {0, 1, 0}, {0, 0, 0}},
            {{0, 1, 0}, {0, 1, 1}, {1, 1, 1}, {1, 1, 0}}, {{0, 0, 1}, {0, 0, 0}, {1, 0, 0}, {1, 0, 1}},
            {{1, 0, 1}, {1, 1, 1}, {0, 1, 1}, {0, 0, 1}}, {{0, 0, 0}, {0, 1, 0}, {1, 1, 0}, {1, 0, 0}}};
    private static final int[] CAVITY;                                   // packed x | y << 5 | z << 10

    static {
        java.util.List<Integer> c = new java.util.ArrayList<>();
        float r = BR - WALL;
        for (int x = 0; x < W; x++) {
            for (int y = 2; y < H; y++) {
                for (int z = 0; z < D; z++) {
                    float dx = x - CX, dz = z - CZ, dy = (y - BY) * SQ;
                    if (dx * dx + dz * dz + dy * dy <= r * r) c.add(x | y << 5 | z << 10);
                }
            }
        }
        CAVITY = c.stream().mapToInt(Integer::intValue).toArray();
    }

    private static final ModelResourceLocation[] FRAME = new ModelResourceLocation[7], GLASS = new ModelResourceLocation[7], GLINT = new ModelResourceLocation[7], CORK = new ModelResourceLocation[7];

    static {
        for (int i = 0; i < 7; i++) {
            FRAME[i] = ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/elixir/frame_" + (i + 1)));
            GLASS[i] = ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/elixir/glass_" + (i + 1)));
            CORK[i] = ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/elixir/cork_" + (i + 1)));
            GLINT[i] = ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/elixir/glint_" + (i + 1)));
        }
    }

    // ---- the liquid in the player's own hands: where its surface points (world space), as a damped spring
    private static final Vector3f up = new Vector3f(0, 1, 0), upPrev = new Vector3f(0, 1, 0), vel = new Vector3f();
    private static Vec3 lastMove = Vec3.ZERO;
    private static float lastYaw, lastPitch;
    /** The living thing being drawn right now (third person), if any. */
    private static LivingEntity drawing;
    private static Renderer renderer;

    /** 0..1 through the drinking of an elixir, 0 when not drinking one. */
    public static float drinking(LivingEntity e, float partial) {
        if (!e.isUsingItem() || !(e.getUseItem().getItem() instanceof ElixirItem)) return 0;
        return Mth.clamp((e.getTicksUsingItem() + partial) / (float) Math.max(1, e.getUseItem().getUseDuration(e)), 0.001f, 1);
    }

    static boolean otherHandFree(LivingEntity e, ItemStack flask) {
        return (e.getMainHandItem() == flask ? e.getOffhandItem() : e.getMainHandItem()).isEmpty();
    }

    /** Seen from outside: the cork sits in the other hand from the moment it leaves the neck until the last drop. */
    private static final class CorkLayer extends net.minecraft.client.renderer.entity.layers.RenderLayer<net.minecraft.client.player.AbstractClientPlayer,
            net.minecraft.client.model.PlayerModel<net.minecraft.client.player.AbstractClientPlayer>> {
        private final RandomSource random = RandomSource.create();

        CorkLayer(net.minecraft.client.renderer.entity.RenderLayerParent<net.minecraft.client.player.AbstractClientPlayer,
                net.minecraft.client.model.PlayerModel<net.minecraft.client.player.AbstractClientPlayer>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, net.minecraft.client.player.AbstractClientPlayer p, float limbSwing,
                           float limbSwingAmount, float partial, float age, float headYaw, float headPitch) {
            float d = drinking(p, partial);
            if (d < 0.2f || !(p.getUseItem().getItem() instanceof ElixirItem elixir) || !otherHandFree(p, p.getUseItem())) return;
            boolean flaskInMain = p.getUsedItemHand() == net.minecraft.world.InteractionHand.MAIN_HAND;
            net.minecraft.world.entity.HumanoidArm arm = flaskInMain ? p.getMainArm().getOpposite() : p.getMainArm();
            pose.pushPose();
            getParentModel().translateToHand(arm, pose);
            pose.translate((arm == net.minecraft.world.entity.HumanoidArm.LEFT ? 1 : -1) / 16f, 0.72f, -0.1f);   // in the closed fist
            pose.scale(0.85f, -0.85f, 0.85f);
            pose.translate(-0.5f, -(OY + 18.5f * S), -0.5f);
            VertexConsumer vc = buffers.getBuffer(RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS));
            BakedModel model = Minecraft.getInstance().getModelManager().getModel(CORK[Mth.clamp(elixir.tier(), 1, 7) - 1]);
            int overlay = net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY;
            random.setSeed(42);
            for (var q : model.getQuads(null, null, random, ModelData.EMPTY, null)) vc.putBulkData(pose.last(), q, 1f, 1f, 1f, 1f, light, overlay, false);
            pose.popPose();
        }
    }

    /**
     * Seen from outside: the free arm goes up to the neck of the flask as the cork comes out, then returns to the side
     * with it. Called at the end of the model's own posing (HumanoidModelCorkMixin).
     */
    public static void reach(net.minecraft.client.model.HumanoidModel<?> model, LivingEntity e) {
        Minecraft mc = Minecraft.getInstance();
        float d = drinking(e, mc.getTimer().getGameTimeDeltaPartialTick(true));
        if (d <= 0 || d > 0.42f || !otherHandFree(e, e.getUseItem())) return;
        float k = d < 0.2f ? d / 0.2f : 1f - (d - 0.2f) / 0.22f;
        k = k * k * (3 - 2 * k);
        boolean flaskInMain = e.getUsedItemHand() == net.minecraft.world.InteractionHand.MAIN_HAND;
        boolean left = (flaskInMain ? e.getMainArm().getOpposite() : e.getMainArm()) == net.minecraft.world.entity.HumanoidArm.LEFT;
        var arm = left ? model.leftArm : model.rightArm;
        arm.xRot = Mth.lerp(k, arm.xRot, -1.75f);
        arm.yRot = Mth.lerp(k, arm.yRot, left ? 0.75f : -0.75f);
        arm.zRot = Mth.lerp(k, arm.zRot, 0);
    }

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(net.neoforged.neoforge.client.event.EntityRenderersEvent.AddLayers.class, e -> {
            for (var skin : e.getSkins()) {
                if (e.getSkin(skin) instanceof net.minecraft.client.renderer.entity.player.PlayerRenderer pr) pr.addLayer(new CorkLayer(pr));
            }
        });
        modBus.addListener(ModelEvent.RegisterAdditional.class, e -> {
            for (int i = 0; i < 7; i++) {
                e.register(FRAME[i]);
                e.register(GLASS[i]);
                e.register(GLINT[i]);
                e.register(CORK[i]);
            }
        });
        modBus.addListener(RegisterClientExtensionsEvent.class, e -> e.registerItem(new IClientItemExtensions() {
            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer() {
                if (renderer == null) renderer = new Renderer();
                return renderer;
            }
        }, ModItems.ELIXIRS.stream().map(i -> (Item) i.get()).toArray(Item[]::new)));
        gameBus.addListener(RenderLivingEvent.Pre.class, e -> drawing = e.getEntity());
        gameBus.addListener(RenderLivingEvent.Post.class, e -> drawing = null);
        gameBus.addListener(ClientTickEvent.Post.class, e -> tick());
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.isPaused()) return;
        if (p.isUsingItem() && p.getUseItem().getItem() instanceof ElixirItem && p.getTicksUsingItem() == 6) {
            p.playSound(net.minecraft.sounds.SoundEvents.CHICKEN_EGG, 0.5f, 1.7f);      // the cork popping out
        }
        Vec3 move = p.getDeltaMovement();
        float dyaw = Mth.wrapDegrees(p.getYRot() - lastYaw), dpitch = p.getXRot() - lastPitch;
        // what the liquid feels: the push of every change of pace, and the sideways whip of a turning hand
        float yaw = p.getYRot() * Mth.DEG_TO_RAD;
        float rx = -Mth.cos(yaw), rz = -Mth.sin(yaw), fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        Vector3f push = new Vector3f((float) (move.x - lastMove.x), (float) (move.y - lastMove.y) * 0.5f, (float) (move.z - lastMove.z)).mul(5f);
        push.add(rx * dyaw * 0.012f, 0, rz * dyaw * 0.012f).add(fx * dpitch * 0.008f, 0, fz * dpitch * 0.008f);
        if (push.length() > 0.9f) push.normalize(0.9f);
        lastMove = move;
        lastYaw = p.getYRot();
        lastPitch = p.getXRot();
        Vector3f target = new Vector3f(0, 1, 0).add(push).normalize();
        upPrev.set(up);
        vel.add(target.sub(up).mul(0.30f)).mul(0.87f);
        up.add(vel);
        if (up.y < 0.25f) up.y = 0.25f;                                  // it tilts and rolls, but never turns over
        up.normalize();
    }

    private static final class Renderer extends BlockEntityWithoutLevelRenderer {
        private final RandomSource random = RandomSource.create();
        private final boolean[] filled = new boolean[32 * 32 * 16];
        private final float[] height = new float[CAVITY.length], sorted = new float[CAVITY.length];

        Renderer() {
            super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        }

        @Override
        public void renderByItem(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
            if (!(stack.getItem() instanceof ElixirItem elixir)) return;
            Minecraft mc = Minecraft.getInstance();
            LocalPlayer me = mc.player;
            int lv = Mth.clamp(elixir.tier(), 1, 7) - 1;
            float partial = mc.getTimer().getGameTimeDeltaPartialTick(true);
            boolean third = ctx == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND || ctx == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
            // in the hands of the one playing (their own first-person arm included, whoever draws it)
            boolean mine = me != null && (ctx.firstPerson() || (third && (drawing == me || (drawing == null && mc.options.getCameraType().isFirstPerson()))));
            // whoever holds it and is drinking: first the cork comes off, then the flask tips and empties
            LivingEntity holder = mine ? me : third ? drawing : null;
            float fill = FILL, drunk = 0;
            if (holder != null && holder.isUsingItem() && holder.getUseItem() == stack) {
                drunk = Mth.clamp((holder.getTicksUsingItem() + partial) / (float) Math.max(1, stack.getUseDuration(holder)), 0, 1);
                fill *= 1f - 0.92f * Mth.clamp((drunk - 0.25f) / 0.75f, 0, 1);
            }
            pose.pushPose();
            try {
                // a first-person arm drawn by an animation mod holds things with the third-person pose, which lays the flask
                // down along the arm: stand it up in the hand instead, and tip it toward the mouth while drinking
                int armSide = 0;
                if (third && drawing == null && me != null && mc.options.getCameraType().isFirstPerson()) {
                    armSide = ctx == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND ? 1 : -1;
                    standInHand(pose, armSide, Mth.clamp((drunk - 0.15f) * 4f, 0, 1));
                }
                // the cork ends in the other hand, when that hand is free; seen from outside, CorkLayer draws it there
                boolean taken = holder != null && drunk > 0 && otherHandFree(holder, stack);
                body(stack, ctx, pose, buffers, light, overlay, mc, lv, mine, fill, partial, drunk, taken ? (armSide != 0 ? armSide : 2) : 0);
            } finally {
                pose.popPose();
            }
        }

        /** Upright and facing the eyes, wherever the arm's animation has taken the hand. Works in view space. */
        private static void standInHand(PoseStack pose, int side, float tip) {
            Matrix4f mv = new Matrix4f(RenderSystem.getModelViewMatrix());
            Matrix4f view = new Matrix4f(mv).mul(pose.last().pose());
            Vector3f hand = view.transformPosition(new Vector3f(0.5f, OY + BY * S, 0.5f));
            if (hand.length() > 3f) return;                              // not the hand in front of the camera
            float s = view.getScale(new Vector3f()).x;
            if (!(s > 1.0e-4f)) return;
            Matrix4f d = new Matrix4f().translate(hand.x, hand.y - 0.05f, hand.z)
                    .rotateX((float) Math.toRadians(8f + 62f * tip)).rotateY((float) Math.toRadians(180f - side * 18f))
                    .scale(s).translate(-0.5f, -(OY + BY * S), -0.5f);
            Matrix4f p = mv.invert().mul(d);
            pose.last().pose().set(p);
            pose.last().normal().set(new Matrix3f(p).scale(1f / s));
        }

        private void body(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffers, int light, int overlay,
                          Minecraft mc, int lv, boolean mine, float fill, float partial, float drunk, int taker) {
            Vector3f level = new Vector3f(0, 1, 0);                      // which way is up, in the flask's own space
            if (ctx != ItemDisplayContext.GUI) {
                Vector3f world = mine ? new Vector3f(upPrev).lerp(up, partial) : new Vector3f(0, 1, 0);
                Quaternionf toView = new Quaternionf(mc.gameRenderer.getMainCamera().rotation()).conjugate();
                Matrix3f flask = new Matrix3f(new Matrix4f(RenderSystem.getModelViewMatrix()).mul(pose.last().pose()));
                Vector3f v = flask.transpose().transform(world.rotate(toView));
                if (v.lengthSquared() > 1.0e-8f && Float.isFinite(v.x + v.y + v.z)) level.set(v).normalize();
            }
            var models = mc.getModelManager();
            VertexConsumer solid = buffers.getBuffer(RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS));
            draw(pose, solid, models.getModel(FRAME[lv]), light, overlay);
            // the cork: twisted up and out of the neck. With the other hand free, that hand comes for it and carries it
            // away (taker: +1/-1 = which side holds the flask, in the first-person arm; 2 = seen from outside); with the
            // other hand busy it is tossed aside.
            float pull = Mth.clamp(drunk / 0.18f, 0, 1);
            pull = pull * pull * (3 - 2 * pull);
            float py = OY + 18.5f * S;
            if (taker == 1 || taker == -1) {
                float in = Mth.clamp((drunk - 0.03f) / 0.13f, 0, 1), out = Mth.clamp((drunk - 0.2f) / 0.16f, 0, 1);
                in = in * in * (3 - 2 * in);
                float away = (1 - in) + out * out;                        // the hand: 1 = out of sight, 0 = at the neck
                handAt.set(0.5f + taker * away * 20f * S, py + (pull * 5f - away * 26f) * S, 0.5f - away * 8f * S);
                if (out < 1f) {
                    pose.pushPose();
                    // until the fingers close on it the cork stays over the neck, only rising; then it goes with the hand
                    if (drunk < 0.2f) pose.translate(0.5f, py + pull * 5f * S, 0.5f);
                    else pose.translate(handAt.x, handAt.y, handAt.z);
                    pose.mulPose(com.mojang.math.Axis.YP.rotationDegrees(pull * 140f));
                    pose.translate(-0.5f, -py, -0.5f);
                    draw(pose, solid, models.getModel(CORK[lv]), light, overlay);
                    pose.popPose();
                }
            } else if (taker == 2) {
                if (drunk < 0.2f) {                                      // rises; from there on it is in the other hand
                    pose.pushPose();
                    pose.translate(0.5f, py + pull * 5f * S, 0.5f);
                    pose.mulPose(com.mojang.math.Axis.YP.rotationDegrees(pull * 140f));
                    pose.translate(-0.5f, -py, -0.5f);
                    draw(pose, solid, models.getModel(CORK[lv]), light, overlay);
                    pose.popPose();
                }
            } else {
                float toss = Mth.clamp((drunk - 0.18f) / 0.12f, 0, 1);
                if (toss < 1f) {
                    pose.pushPose();
                    pose.translate(0.5f + (pull * 1.5f + toss * 12f) * S, py + (pull * 6f + toss * 3f - toss * toss * 9f) * S, 0.5f);
                    pose.mulPose(com.mojang.math.Axis.YP.rotationDegrees(pull * 140f));
                    pose.mulPose(com.mojang.math.Axis.ZP.rotationDegrees(-(pull * 18f + toss * 150f)));
                    pose.scale(1f - toss * 0.6f, 1f - toss * 0.6f, 1f - toss * 0.6f);
                    pose.translate(-0.5f, -py, -0.5f);
                    draw(pose, solid, models.getModel(CORK[lv]), light, overlay);
                    pose.popPose();
                }
            }
            liquid(pose, solid, lv, level, fill, lv == 6 ? 0xF000F0 : light, overlay);
            if (ctx != ItemDisplayContext.GUI && shaders()) {
                // a shader pack draws held things without blending: the glass would come out as milk. Its glints, neck and
                // lip are enough to read it as glass, with the liquid in plain sight.
                draw(pose, solid, models.getModel(GLINT[lv]), light, overlay);
            } else {
                draw(pose, buffers.getBuffer(RenderType.entityTranslucentCull(InventoryMenu.BLOCK_ATLAS)), models.getModel(GLASS[lv]), light, overlay);
            }
            // the other arm, in the first-person view: it comes up from below, closes on the cork and takes it down
            if ((taker == 1 || taker == -1) && drunk > 0.03f && drunk < 0.36f && mc.player != null
                    && mc.getEntityRenderDispatcher().getRenderer(mc.player) instanceof net.minecraft.client.renderer.entity.player.PlayerRenderer pr) {
                // from the shoulder (below, to the other side, nearer the eyes) up to the neck of the flask
                Vector3f toHand = new Vector3f(-taker * 0.5f, 0.78f, 0.38f).normalize();
                pose.pushPose();
                pose.translate(handAt.x, handAt.y - 1.5f * S, handAt.z);
                pose.mulPose(new Quaternionf().rotationTo(0, 1, 0, toHand.x, toHand.y, toHand.z));
                pose.scale(1f / 0.85f, 1f / 0.85f, 1f / 0.85f);
                if (taker == 1) {
                    pose.translate(-6f / 16f, -12f / 16f, 0);
                    pr.renderLeftHand(pose, buffers, light, mc.player);
                } else {
                    pose.translate(6f / 16f, -12f / 16f, 0);
                    pr.renderRightHand(pose, buffers, light, mc.player);
                }
                pose.popPose();
            }
        }

        private final Vector3f handAt = new Vector3f();

        private static java.lang.reflect.Method irisInUse;
        private static Object iris;
        private static boolean irisLooked;

        private static boolean shaders() {
            try {
                if (!irisLooked) {
                    irisLooked = true;
                    Class<?> api = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                    iris = api.getMethod("getInstance").invoke(null);
                    irisInUse = api.getMethod("isShaderPackInUse");
                }
                return irisInUse != null && (Boolean) irisInUse.invoke(iris);
            } catch (ReflectiveOperationException | RuntimeException e) {
                irisInUse = null;
                return false;
            }
        }

        /** Fills the hollow of the belly up to a flat surface facing {@code level}, holding the same volume at any tilt. */
        private void liquid(PoseStack pose, VertexConsumer vc, int lv, Vector3f level, float fill, int light, int overlay) {
            int n = CAVITY.length, count = Math.round(n * fill);
            if (count <= 0) return;
            for (int i = 0; i < n; i++) {
                int c = CAVITY[i];
                height[i] = (c & 31) * level.x + (c >> 5 & 31) * level.y + (c >> 10) * level.z;
            }
            System.arraycopy(height, 0, sorted, 0, n);
            java.util.Arrays.sort(sorted);
            float top = sorted[Math.min(n, count) - 1];
            for (int i = 0; i < n; i++) filled[CAVITY[i]] = height[i] <= top;
            TextureAtlasSprite white = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS)
                    .apply(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/elixir/frame_1"));
            float u = white.getU(31.5f / 32f), v = white.getV(31.5f / 32f);
            PoseStack.Pose at = pose.last();
            for (int i = 0; i < n; i++) {
                if (height[i] > top) continue;
                int c = CAVITY[i], x = c & 31, y = c >> 5 & 31, z = c >> 10;
                float depth = top - height[i];
                int col = LIQUID[lv][depth < 0.9f ? 2 : depth > 4.5f ? 0 : 1];
                int r = col >> 16 & 255, g = col >> 8 & 255, b = col & 255;
                for (int d = 0; d < 6; d++) {
                    int[] dir = DIRS[d];
                    int nx = x + dir[0], ny = y + dir[1], nz = z + dir[2];
                    if (nx >= 0 && ny >= 0 && nz >= 0 && nx < 32 && ny < 32 && nz < 16 && filled[nx | ny << 5 | nz << 10]) continue;
                    for (int[] q : QUAD[d]) {
                        vc.addVertex(at, OX + (x + q[0]) * S, OY + (y + q[1]) * S, OZ + (z + q[2]) * S).setColor(r, g, b, 255)
                                .setUv(u, v).setOverlay(overlay).setLight(light).setNormal(at, dir[0], dir[1], dir[2]);
                    }
                }
            }
            for (int i = 0; i < n; i++) filled[CAVITY[i]] = false;
        }

        private void draw(PoseStack pose, VertexConsumer vc, BakedModel model, int light, int overlay) {
            random.setSeed(42);
            for (var q : model.getQuads(null, null, random, ModelData.EMPTY, null)) {
                vc.putBulkData(pose.last(), q, 1f, 1f, 1f, 1f, light, overlay, false);
            }
            for (Direction d : Direction.values()) {
                random.setSeed(42);
                for (var q : model.getQuads(null, d, random, ModelData.EMPTY, null)) {
                    vc.putBulkData(pose.last(), q, 1f, 1f, 1f, 1f, light, overlay, false);
                }
            }
        }
    }
}
