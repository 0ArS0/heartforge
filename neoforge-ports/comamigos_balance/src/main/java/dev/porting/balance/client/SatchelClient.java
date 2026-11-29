package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.porting.balance.tier.ModItems;
import dev.porting.balance.tier.SatchelItem;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.inventory.InventoryMenu;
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

/**
 * Bornal de Couro: a voxel-sculpted satchel drawn from five articulated pieces (body, the flap in two segments, the
 * buckled latch, the strap), so it can open and close smoothly and its strap can sway.
 * The pieces and their pivots come from the generator (satchel3d/vox.py -> models/item/satchel/*.obj, pivots.json).
 */
public final class SatchelClient {
    private SatchelClient() {}

    // pivots, in voxels (1/32 block) of model space: {y, z} of each hinge, and the top of the strap's loop {x, y, z}
    private static final float[] FLAP_A = {18f, 19f}, FLAP_B = {18f, 12f}, LATCH = {9f, 10f}, STRAP = {13f, 17f};
    private static final float[] APEX = {19.5f, 32f, 17f};

    /**
     * How the bag sits in a first-person arm drawn by an animation mod (Punchy draws the item on its own arm with the
     * third-person pose): offset from the hand (view space, blocks), turn and tilt (degrees), size factor, the point of
     * the bag that rests on the hand (voxels), and how far the strap leans back. Can be tuned while the game runs
     * through config/heartforge/bornal_mao.txt (key=value lines), read again whenever the file changes.
     */
    private static final String[] TUNE_KEYS = {"x", "y", "z", "giro", "inclina", "tamanho", "apoio_x", "apoio_y", "apoio_z", "alca", "abrir_inclina", "abrir_y"};
    private static final float[] TUNE = {-0.02f, 0f, 0f, 20f, 8f, 0.85f, 16f, 5f, 19.5f, 32f, 22f, 0.03f};
    private static long tuneStamp = -1;

    private static void loadTune() {
        try {
            java.nio.file.Path f = net.neoforged.fml.loading.FMLPaths.CONFIGDIR.get().resolve("heartforge/bornal_mao.txt");
            if (!java.nio.file.Files.exists(f)) return;
            long stamp = java.nio.file.Files.getLastModifiedTime(f).toMillis();
            if (stamp == tuneStamp) return;
            tuneStamp = stamp;
            for (String line : java.nio.file.Files.readAllLines(f)) {
                int eq = line.indexOf('=');
                if (eq < 0 || line.startsWith("#")) continue;
                String k = line.substring(0, eq).trim();
                for (int i = 0; i < TUNE_KEYS.length; i++) {
                    if (TUNE_KEYS[i].equals(k)) TUNE[i] = Float.parseFloat(line.substring(eq + 1).trim());
                }
            }
        } catch (Exception ignored) {
            // a half-written file: keep the last good values
        }
    }

    private static final String[] PARTS = {"body", "strap", "flap_a", "flap_b", "latch"};
    private static final ModelResourceLocation[] MODELS = new ModelResourceLocation[PARTS.length];

    static {
        for (int i = 0; i < PARTS.length; i++) {
            MODELS[i] = ModelResourceLocation.standalone(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "item/satchel/" + PARTS[i]));
        }
    }

    // ---- the local player's bag: 0 closed, 1 opened (waiting for the screen), 2 screen open, 3 closing
    private static int phase;
    private static InteractionHand openHand = InteractionHand.MAIN_HAND;
    private static long openAt, closeAt;
    private static float closeFrom;
    private static int waited;
    /** Other players' bags: how open each one is drawn (eased toward the marker on the stack). */
    private static final java.util.Map<Integer, Remote> REMOTE = new java.util.HashMap<>();

    private static final class Remote {
        float open;
        long at;
    }
    // ---- the strap, as a damped spring (degrees): trails behind when the bag is drawn, jolts when it opens, follows jumps
    private static float sway, swayPrev, swayVel;
    private static boolean held;
    /** The living thing being drawn right now (third person), if any. */
    private static LivingEntity drawing;
    private static Renderer renderer;

    private static boolean isSatchel(ItemStack s) {
        return s.getItem() instanceof SatchelItem;
    }

    /** How open (0..1) the local player's bag in that hand is: opening after the click, open with its screen, then closing. */
    private static float localOpen(LocalPlayer p, InteractionHand hand, float partial) {
        if (phase == 0 || openHand != hand || !isSatchel(p.getItemInHand(hand))) return 0;
        if (phase == 3) return Mth.clamp(closeFrom - (Util.getMillis() - closeAt) / 420f, 0, 1);
        return Mth.clamp((Util.getMillis() - openAt) / (SatchelItem.OPEN_TICKS * 50f), 0, 1);
    }

    /** Somebody else's bag: follows the open marker of the stack, eased over half a second. */
    private static float remoteOpen(LivingEntity e, ItemStack stack) {
        long now = Util.getMillis();
        float target = SatchelItem.isOpen(stack) ? 1 : 0;
        if (REMOTE.size() > 64) REMOTE.clear();
        Remote r = REMOTE.get(e.getId());
        if (r == null) {
            r = new Remote();
            r.open = target;
            REMOTE.put(e.getId(), r);
        } else {
            float step = Math.min(1f, (now - r.at) / 500f);
            r.open = target > r.open ? Math.min(target, r.open + step) : Math.max(target, r.open - step * 1.2f);
        }
        r.at = now;
        return r.open;
    }

    private static float ease(float t) {
        t = Mth.clamp(t, 0, 1);
        return t * t * (3 - 2 * t);
    }

    private static float seg(float t, float from, float to) {
        return ease((t - from) / (to - from));
    }

    private static void startClosing(LocalPlayer p) {
        closeFrom = localOpen(p, openHand, 0);
        phase = 3;
        closeAt = Util.getMillis();
        swayVel -= 4f;
        p.playSound(SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.45f, 0.85f);
    }

    public static void register(IEventBus modBus, IEventBus gameBus) {
        SatchelItem.clientUse = (who, hand) -> {
            LocalPlayer p = Minecraft.getInstance().player;
            if (who == p && p != null && phase == 0) {
                phase = 1;
                openHand = hand;
                openAt = Util.getMillis();
                waited = 0;
                swayVel += 5f;                                           // the jolt of unbuckling
            }
        };
        modBus.addListener(ModelEvent.RegisterAdditional.class, e -> {
            for (ModelResourceLocation m : MODELS) e.register(m);
        });
        modBus.addListener(RegisterClientExtensionsEvent.class, e -> e.registerItem(new IClientItemExtensions() {
            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer() {
                if (renderer == null) renderer = new Renderer();
                return renderer;
            }

            /** While it opens (and stays open), the bag is brought up toward the middle and tipped to show its mouth. */
            @Override
            public boolean applyForgeHandTransform(PoseStack pose, LocalPlayer player, HumanoidArm arm, ItemStack stack,
                                                   float partialTick, float equipProcess, float swingProcess) {
                InteractionHand hand = arm == player.getMainArm() ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND;
                float k = ease(localOpen(player, hand, partialTick) * 1.5f);
                if (k <= 0) return false;
                int side = arm == HumanoidArm.RIGHT ? 1 : -1;
                pose.translate(side * Mth.lerp(k, 0.56f, 0.2f), Mth.lerp(k, -0.52f, -0.42f) + equipProcess * -0.6f, Mth.lerp(k, -0.72f, -0.62f));
                pose.mulPose(Axis.XP.rotationDegrees(22f * k));
                return true;
            }
        }, ModItems.SATCHEL.get()));
        gameBus.addListener(RenderLivingEvent.Pre.class, e -> drawing = e.getEntity());
        gameBus.addListener(RenderLivingEvent.Post.class, e -> drawing = null);
        gameBus.addListener(ClientTickEvent.Post.class, e -> tick());
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null) {
            phase = 0;
            return;
        }
        if (mc.isPaused()) return;
        if (p.tickCount % 20 == 0) loadTune();
        boolean h = isSatchel(p.getMainHandItem()) || isSatchel(p.getOffhandItem());
        if (h && !held) swayVel += 9f;                                   // just drawn: the strap trails, then settles
        held = h;
        Vec3 v = p.getDeltaMovement();
        float target = (p.onGround() ? 0 : Mth.clamp((float) (v.y * -45), -14, 22)) + Mth.clamp((float) v.horizontalDistance() * 55, 0, 14);
        swayVel += (target - sway) * 0.22f;
        swayVel *= 0.78f;
        swayPrev = sway;
        sway += swayVel;

        if (phase == 1) {
            if (mc.screen instanceof AbstractContainerScreen) phase = 2;
            else if (++waited > SatchelItem.OPEN_TICKS + 30) startClosing(p);   // the screen never came: close again
        } else if (phase == 2) {
            if (!(mc.screen instanceof AbstractContainerScreen)) startClosing(p);
        } else if (phase == 3 && Util.getMillis() - closeAt > 460) {
            phase = 0;
        }
        if (phase != 0 && !isSatchel(p.getItemInHand(openHand))) phase = 0;
    }

    private static final class Renderer extends BlockEntityWithoutLevelRenderer {
        private final RandomSource random = RandomSource.create();

        Renderer() {
            super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        }

        @Override
        public void renderByItem(ItemStack stack, ItemDisplayContext ctx, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
            Minecraft mc = Minecraft.getInstance();
            LocalPlayer me = mc.player;
            float partial = mc.getTimer().getGameTimeDeltaPartialTick(true);
            float open = 0, strapDeg = 0, pendulum = 0;
            int armSide = 0;                                             // != 0: in a first-person arm drawn by an animation mod
            boolean first = ctx.firstPerson();
            boolean third = ctx == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND || ctx == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
            if (first && me != null) {
                HumanoidArm arm = ctx == ItemDisplayContext.FIRST_PERSON_RIGHT_HAND ? HumanoidArm.RIGHT : HumanoidArm.LEFT;
                InteractionHand hand = arm == me.getMainArm() ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND;
                open = localOpen(me, hand, partial);
                float time = me.tickCount + partial;
                // held by its body, the strap leans back under its own weight, breathing a little
                strapDeg = 32f + Mth.sin(time * 0.07f) * 1.6f + Mth.lerp(partial, swayPrev, sway);
            } else if (third && drawing == null && me != null && mc.options.getCameraType().isFirstPerson()) {
                HumanoidArm arm = ctx == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND ? HumanoidArm.RIGHT : HumanoidArm.LEFT;
                InteractionHand hand = arm == me.getMainArm() ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND;
                if (isSatchel(me.getItemInHand(hand))) {
                    open = localOpen(me, hand, partial);
                    strapDeg = TUNE[9] + Mth.sin((me.tickCount + partial) * 0.07f) * 1.6f + Mth.lerp(partial, swayPrev, sway);
                    armSide = arm == HumanoidArm.RIGHT ? 1 : -1;
                }
            } else if (third && drawing != null) {
                LivingEntity e = drawing;
                HumanoidArm arm = ctx == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND ? HumanoidArm.RIGHT : HumanoidArm.LEFT;
                InteractionHand hand = arm == e.getMainArm() ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND;
                if (e == me) open = localOpen(me, hand, partial);
                else open = remoteOpen(e, stack);
                // hanging from the hand by its strap: it lags behind the swing of the arm, like a pendulum
                float pos = e.walkAnimation.position(partial), speed = Math.min(1f, e.walkAnimation.speed(partial));
                float armSwing = Mth.cos(pos * 0.6662f + (arm == HumanoidArm.RIGHT ? Mth.PI : 0) - 0.5f) * speed;
                float idle = Mth.sin((e.tickCount + partial) * 0.07f) * 1.5f;
                pendulum = (arm == HumanoidArm.RIGHT ? -1 : 1) * (float) Math.toDegrees(armSwing) * 0.7f + idle;
            }
            float latch = 35f * seg(open, 0f, 0.22f);
            float flapB = 95f * seg(open, 0.10f, 0.70f);
            float flapA = 100f * seg(open, 0.30f, 1f);
            strapDeg += 36f * seg(open, 0f, 0.5f);

            var models = mc.getModelManager();
            VertexConsumer vc = buffers.getBuffer(RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS));
            pose.pushPose();
            try {
                if (armSide != 0) {
                    restOnHand(pose, armSide, ease(open * 1.5f));
                } else if (pendulum != 0) {
                    pose.translate(APEX[0] / 32f, APEX[1] / 32f, APEX[2] / 32f);
                    pose.mulPose(Axis.ZP.rotationDegrees(pendulum));
                    pose.translate(-APEX[0] / 32f, -APEX[1] / 32f, -APEX[2] / 32f);
                }
                draw(pose, vc, models.getModel(MODELS[0]), light, overlay);
                pose.pushPose();
                hinge(pose, STRAP, strapDeg);
                draw(pose, vc, models.getModel(MODELS[1]), light, overlay);
                pose.popPose();
                pose.pushPose();
                hinge(pose, FLAP_A, flapA);
                draw(pose, vc, models.getModel(MODELS[2]), light, overlay);
                hinge(pose, FLAP_B, flapB);
                draw(pose, vc, models.getModel(MODELS[3]), light, overlay);
                hinge(pose, LATCH, latch);
                draw(pose, vc, models.getModel(MODELS[4]), light, overlay);
                pose.popPose();
            } finally {
                pose.popPose();
            }
        }

        /**
         * The bag in a first-person arm: upright and facing the eyes, resting on the hand, wherever the arm's animation
         * has taken it. Works in view space (model-view x pose), so it holds with and without shaders.
         */
        private static void restOnHand(PoseStack pose, int side, float k) {
            org.joml.Matrix4f mv = new org.joml.Matrix4f(com.mojang.blaze3d.systems.RenderSystem.getModelViewMatrix());
            org.joml.Matrix4f view = new org.joml.Matrix4f(mv).mul(pose.last().pose());
            org.joml.Vector3f hand = view.transformPosition(new org.joml.Vector3f(APEX[0] / 32f, APEX[1] / 32f, APEX[2] / 32f));
            if (hand.length() > 3f) return;                              // not the hand in front of the camera
            float s = view.getScale(new org.joml.Vector3f()).x * TUNE[5];
            if (!(s > 1.0e-4f)) return;
            org.joml.Matrix4f d = new org.joml.Matrix4f()
                    .translate(hand.x + side * TUNE[0], hand.y + TUNE[1] + TUNE[11] * k, hand.z + TUNE[2])
                    .rotateX((float) Math.toRadians(TUNE[4] + TUNE[10] * k))
                    .rotateY((float) Math.toRadians(180f - side * TUNE[3]))
                    .scale(s)
                    .translate(-TUNE[6] / 32f, -TUNE[7] / 32f, -TUNE[8] / 32f);
            org.joml.Matrix4f p = mv.invert().mul(d);
            pose.last().pose().set(p);
            pose.last().normal().set(new org.joml.Matrix3f(p).scale(1f / s));
        }

        /** Turns around the X axis that passes through {y, z} (voxels). */
        private static void hinge(PoseStack pose, float[] at, float degrees) {
            if (degrees == 0) return;
            pose.translate(0, at[0] / 32f, at[1] / 32f);
            pose.mulPose(Axis.XP.rotationDegrees(degrees));
            pose.translate(0, -at[0] / 32f, -at[1] / 32f);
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
