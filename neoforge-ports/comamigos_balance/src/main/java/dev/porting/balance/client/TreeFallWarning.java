package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Set;

/**
 * Shows, before the blow, what breaking a trunk will do.
 * Standing with the right tool on a real tree: every trunk block of that tree is outlined in amber (it all comes down).
 * Crouched on the same trunk: only the aimed block is outlined, in light blue (only it comes away).
 * Outlines only, no text on screen: the owner asked for the lines to be removed (2026-11-16).
 * The verdict and the block set come from the falling-trees mod's own code (asked by reflection), so the warning
 * cannot disagree with what will happen. If anything about that mod is missing or changes, it switches itself off.
 */
public final class TreeFallWarning {
    private TreeFallWarning() {}

    private static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
    private static final String PKG = "me.adda.enhanced_falling_trees.";
    private static final int MAX_OUTLINED = 320;
    private static boolean broken = false, ready = false;
    private static Method getTreeType, gather, allowed, allowedTool;
    private static Object requirements;
    private static boolean toolRequired = true;
    private static int minHeight = 2;

    /** What the next break does: nothing special, the whole tree falls, or (crouched) just the one block of a tree. */
    private enum Mode { NONE, FALL, SINGLE }

    private static Mode mode = Mode.NONE;
    private static List<BlockPos> outlined = List.of();
    private static BlockPos lastPos = null;
    private static boolean lastCrouch = false;
    private static ItemStack lastHeld = ItemStack.EMPTY;
    private static int age = 0;

    public static void register(IEventBus modBus, IEventBus gameBus) {
        gameBus.addListener(ClientTickEvent.Post.class, e -> tick());
        gameBus.addListener(RenderLevelStageEvent.class, TreeFallWarning::world);
    }

    private static void init() throws Exception {
        Class<?> type = Class.forName(PKG + "api.TreeType");
        Class<?> reqs = Class.forName(PKG + "config.common.LimitationsConfig$FallRequirements");
        getTreeType = Class.forName(PKG + "api.TreeRegistry").getMethod("getTreeType", BlockState.class);
        gather = type.getMethod("blockGatheringAlgorithm", BlockPos.class, LevelAccessor.class);
        allowed = type.getMethod("allowedToFall", Player.class, LevelAccessor.class, BlockPos.class, reqs);
        allowedTool = type.getMethod("allowedTool", ItemStack.class);
        Object common = Class.forName(PKG + "config.FallingTreesConfig").getMethod("getCommonConfig").invoke(null);
        Object limits = common.getClass().getField("limitations").get(common);
        requirements = limits.getClass().getField("treeFallRequirements").get(limits);
        toolRequired = reqs.getField("onlyRequiredTool").getBoolean(requirements);
        minHeight = reqs.getField("minTreeHeight").getInt(requirements);
        ready = true;
    }

    private static void set(Mode m, List<BlockPos> blocks) {
        mode = m;
        outlined = blocks;
    }

    private static void tick() {
        if (broken) return;
        Minecraft mc = Minecraft.getInstance();
        try {
            if (mc.player == null || mc.level == null || mc.screen != null || !(mc.hitResult instanceof BlockHitResult hit)
                    || hit.getType() != HitResult.Type.BLOCK || mc.player.isSpectator()) {
                set(Mode.NONE, List.of());
                lastPos = null;
                return;
            }
            BlockPos pos = hit.getBlockPos();
            boolean crouch = mc.player.isCrouching();
            ItemStack held = mc.player.getMainHandItem();
            boolean same = pos.equals(lastPos) && crouch == lastCrouch && ItemStack.isSameItem(held, lastHeld);
            if (same && ++age < 10) return;           // the tree is walked again only when the aim changes, or twice a second
            lastPos = pos.immutable(); lastCrouch = crouch; lastHeld = held.copy(); age = 0;
            BlockState state = mc.level.getBlockState(pos);
            if (!state.is(BlockTags.LOGS)) {
                set(Mode.NONE, List.of());
                return;
            }
            if (!ready) init();
            Optional<?> type = (Optional<?>) getTreeType.invoke(null, state);
            if (type.isEmpty()) {
                set(Mode.NONE, List.of());
                return;
            }
            boolean falls = (Boolean) allowed.invoke(type.get(), mc.player, mc.level, pos, requirements);
            if (!falls && !crouch) {                  // not a tree, wrong tool, too big: an ordinary block
                set(Mode.NONE, List.of());
                return;
            }
            List<BlockPos> trunks = new ArrayList<>();
            for (Object o : (Set<?>) gather.invoke(type.get(), pos, mc.level)) {
                BlockPos p = (BlockPos) o;
                if (mc.level.getBlockState(p).is(BlockTags.LOGS) && trunks.size() < MAX_OUTLINED) trunks.add(p.immutable());
            }
            if (falls) {
                set(Mode.FALL, trunks);
            } else if (trunks.size() >= minHeight && (!toolRequired || (Boolean) allowedTool.invoke(type.get(), held))) {
                set(Mode.SINGLE, List.of(pos.immutable()));      // crouched on a tree that would otherwise fall
            } else {
                set(Mode.NONE, List.of());
            }
        } catch (Throwable t) {
            broken = true;
            set(Mode.NONE, List.of());
            LOG.warn("Tree fall warning disabled: {}", t.toString());
        }
    }

    private static void world(RenderLevelStageEvent e) {
        if (broken || mode == Mode.NONE || e.getStage() != RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS) return;
        try {
            boolean fall = mode == Mode.FALL;
            float r = fall ? 1.0f : 0.55f, gr = fall ? 0.70f : 0.82f, b = fall ? 0.28f : 1.0f;
            Vec3 cam = e.getCamera().getPosition();
            PoseStack ps = e.getPoseStack();
            MultiBufferSource.BufferSource buffers = Minecraft.getInstance().renderBuffers().bufferSource();
            VertexConsumer lines = buffers.getBuffer(RenderType.lines());
            ps.pushPose();
            ps.translate(-cam.x, -cam.y, -cam.z);
            for (BlockPos p : outlined) {
                LevelRenderer.renderLineBox(ps, lines, new AABB(p).inflate(0.003), r, gr, b, 0.85f);
            }
            ps.popPose();
            buffers.endBatch(RenderType.lines());
        } catch (Throwable t) {
            broken = true;
            LOG.warn("Tree fall outline disabled: {}", t.toString());
        }
    }
}
