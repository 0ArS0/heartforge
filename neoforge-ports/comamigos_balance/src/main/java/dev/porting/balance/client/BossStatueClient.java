package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.blaze3d.vertex.VertexFormatElement;
import com.mojang.math.Axis;
import dev.porting.balance.statue.BossStatue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * Draws the statue: the portrayed creature's own model, standing still, scaled to fit about a block and a half above
 * the pedestal, with every surface repainted in stone (the creature's own texture is swapped for a stone one and its
 * glowing, shadow and aura layers are dropped). A creature that cannot be made or drawn leaves a bare pedestal.
 */
public final class BossStatueClient {
    private BossStatueClient() {}

    private static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
    private static final ResourceLocation STONE_TEX = ResourceLocation.withDefaultNamespace("textures/block/stone.png");
    private static final RenderType STONE = RenderType.entityCutoutNoCull(STONE_TEX);
    private static final RenderType GOLD = RenderType.entityCutoutNoCull(ResourceLocation.withDefaultNamespace("textures/block/gold_block.png"));
    private static final Object FAILED = new Object();
    private static final float TILE = 8f;
    private static final long SETTLE = 160;       // how many times the stone texture repeats across the creature's texture sheet

    private static final float MAX_REACH = 12f;   // life size up to here; only the true giants are brought down to it

    public static void register(IEventBus modBus) {
        modBus.addListener(EntityRenderersEvent.RegisterRenderers.class,
                e -> e.registerBlockEntityRenderer(BossStatue.TYPE.get(), ctx -> new Renderer()));
        modBus.addListener(net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent.class, e -> e.registerItem(
                new net.neoforged.neoforge.client.extensions.common.IClientItemExtensions() {
                    private ItemView view;

                    @Override
                    public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                        if (view == null) view = new ItemView();
                        return view;
                    }
                }, BossStatue.ITEM.get()));
    }

    /** How big the statue stands: life size, the giants capped. */
    private static float scaleOf(BossStatue.StatueEntity be) {
        float real = Math.max(0.4f, be.reach);
        return real <= MAX_REACH ? 1f : MAX_REACH / real;
    }

    /** Draws the creature of this statue on its pedestal (the pedestal itself is the model of the block). */
    private static void draw(BossStatue.StatueEntity be, boolean gold, PoseStack ps, MultiBufferSource buffers, int light) {
        if (be.getLevel() == null || be.entity.isEmpty()) return;
        if (be.shown == null || !be.entity.equals(be.shownFor)) {
            be.shownFor = be.entity;
            try {
                Entity made = EntityType.byString(be.entity).map(t -> t.create(be.getLevel())).orElse(null);
                if (made != null) {
                    made.setPos(be.getBlockPos().getX() + 0.5, be.getBlockPos().getY() + 0.4, be.getBlockPos().getZ() + 0.5);
                    made.tickCount = 400;      // long past any rising-from-the-ground moment
                    made.setYRot(0); made.yRotO = 0; made.setXRot(0); made.xRotO = 0;
                    if (made instanceof LivingEntity l) { l.yBodyRot = 0; l.yBodyRotO = 0; l.yHeadRot = 0; l.yHeadRotO = 0; }
                }
                be.shown = made == null ? FAILED : made;
                be.born = 0;
            } catch (Throwable t) {
                be.shown = FAILED;
                LOG.warn("Statue of {} cannot be shown: {}", be.entity, t.toString());
            }
        }
        if (!(be.shown instanceof Entity e)) return;
        // Many creatures open with a rising or summoning motion that starts from nothing. The statue runs eight
        // seconds of the creature's own time in about forty frames (so that motion plays out, unseen in practice),
        // then holds still for good and is measured once more in the pose it ended in.
        long age = Math.min(SETTLE, be.born * 4L);
        if (be.born * 4L <= SETTLE) {
            be.born++;
            if (be.born * 4L > SETTLE) be.reach = 0f;
        }
        e.tickCount = 400 + (int) age;
        // the hit box says little about how far a body really reaches (serpents, wings, tentacles), so the model is
        // drawn once into nothing and the farthest point from its feet is taken as its real size
        if (be.reach <= 0f) {
            float[] far = new float[1];
            try {
                drawWith(Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(e), e, 0f, new PoseStack(), new StoneSource(buffers, far, light, gold), light);
            } catch (Throwable t) {
                LOG.warn("Statue of {} cannot be measured: {}", be.entity, t.toString());
            }
            be.reach = far[0] > 0.01f ? (float) Math.sqrt(far[0]) : Math.max(e.getBbHeight(), e.getBbWidth());
        }
        float s = scaleOf(be);
        // a separate stack: if the creature's renderer fails midway, the world's own stack is left untouched
        PoseStack own = new PoseStack();
        own.last().pose().set(ps.last().pose());
        own.last().normal().set(ps.last().normal());
        own.translate(0.5, 0.375, 0.5);
        own.mulPose(Axis.YP.rotationDegrees(-be.getBlockState().getValue(BossStatue.StatueBlock.FACING).toYRot()));
        own.scale(s, s, s);
        try {
            // the creature's own renderer, called directly: no ground shadow, flames or hit box around a statue
            drawWith(Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(e), e, 0f, own, new StoneSource(buffers, null, light, gold), light);
        } catch (Throwable t) {
            be.shown = FAILED;
            LOG.warn("Statue of {} cannot be drawn: {}", be.entity, t.toString());
        }
    }

    private static final class Renderer implements BlockEntityRenderer<BossStatue.StatueEntity> {
        @Override
        public void render(BossStatue.StatueEntity be, float partial, PoseStack ps, MultiBufferSource buffers, int light, int overlay) {
            boolean gold = be.getBlockState().getValue(BossStatue.StatueBlock.GOLD);
            draw(be, gold, ps, buffers, light);
            // a wide pedestal is drawn here, stretched over the whole footprint (the block itself then shows nothing)
            int n = be.getBlockState().getValue(BossStatue.StatueBlock.WIDE) ? BossStatue.span(be.entity) : 1;
            if (n > 1) {
                ps.pushPose();
                ps.translate(0.5, 0, 0.5);
                ps.scale(n, 1f, n);
                ps.translate(-0.5, 0, -0.5);
                Minecraft.getInstance().getBlockRenderer().renderSingleBlock(
                        be.getBlockState().setValue(BossStatue.StatueBlock.WIDE, false), ps, buffers, light, overlay);
                ps.popPose();
            }
            // the name, engraved on the front of the foot of the pedestal
            net.minecraft.network.chat.Component who = BossStatue.who(be.entity);
            if (who == null) return;
            net.minecraft.client.gui.Font font = Minecraft.getInstance().font;
            float w = Math.max(1, font.width(who));
            float k = Math.min(0.78f / w, 0.135f / 9f);
            ps.pushPose();
            ps.translate(0.5, 0.0, 0.5);
            ps.mulPose(Axis.YP.rotationDegrees(-be.getBlockState().getValue(BossStatue.StatueBlock.FACING).toYRot()));
            ps.translate(0.0, 0.094 + 4.5f * k, 0.4375 * n + 0.004);
            ps.scale(k, -k, -k);      // depth turned round: the dark band behind the letters must fall towards the stone
            // bright letters on a dark band, lit fully so the name reads in shade and at night
            font.drawInBatch(who, -w / 2f, 0f, gold ? 0xFFFFE27A : 0xFFF4EAD0, false, ps.last().pose(), buffers,
                    net.minecraft.client.gui.Font.DisplayMode.POLYGON_OFFSET, 0xC0101012, 0xF000F0);
            ps.popPose();
        }

        @Override
        public AABB getRenderBoundingBox(BossStatue.StatueEntity be) {
            return new AABB(be.getBlockPos()).inflate(MAX_REACH + 1, 0, MAX_REACH + 1).expandTowards(0, MAX_REACH + 1, 0).expandTowards(0, -2, 0);
        }
    }

    /** The statue as an item: pedestal and creature together, brought down to fit a slot or a hand. */
    private static final class ItemView extends net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer {
        private final java.util.Map<String, BossStatue.StatueEntity> shown = new java.util.HashMap<>();
        private Object world;

        ItemView() {
            super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        }

        @Override
        public void renderByItem(net.minecraft.world.item.ItemStack stack, net.minecraft.world.item.ItemDisplayContext ctx, PoseStack ps,
                                 MultiBufferSource buffers, int light, int overlay) {
            Minecraft mc = Minecraft.getInstance();
            net.minecraft.nbt.CompoundTag tag = BossStatue.dataOf(stack);
            boolean gold = tag.getBoolean("gold");
            net.minecraft.world.level.block.state.BlockState state = BossStatue.BLOCK.get().defaultBlockState().setValue(BossStatue.StatueBlock.GOLD, gold);
            BossStatue.StatueEntity be = null;
            if (mc.level != null && !tag.getString("entity").isEmpty()) {
                if (world != mc.level) {
                    shown.clear();
                    world = mc.level;
                }
                be = shown.computeIfAbsent(tag.getString("entity") + gold, k -> {
                    BossStatue.StatueEntity made = new BossStatue.StatueEntity(net.minecraft.core.BlockPos.ZERO, state);
                    made.entity = tag.getString("entity");
                    made.setLevel(mc.level);
                    return made;
                });
            }
            ps.pushPose();
            if (be != null && be.reach > 0f) {
                float tall = 0.375f + be.reach * scaleOf(be);
                float fit = 1f / Math.max(1f, tall);
                ps.translate(0.5, 0, 0.5);
                ps.scale(fit, fit, fit);
                ps.translate(-0.5, 0, -0.5);
            }
            try {
                mc.getBlockRenderer().renderSingleBlock(state, ps, buffers, light, overlay);
            } catch (Throwable t) {
                LOG.debug("Statue pedestal not drawn as an item: {}", t.toString());
            }
            if (be != null) draw(be, gold, ps, buffers, light);
            ps.popPose();
        }
    }

    @SuppressWarnings("unchecked")
    private static <E extends Entity> void drawWith(net.minecraft.client.renderer.entity.EntityRenderer<E> r, Entity e, float partial, PoseStack ps,
                                                    MultiBufferSource buffers, int light) {
        r.render((E) e, 0f, partial, ps, buffers, light);
    }

    private static final java.util.Map<String, RenderType> CARVED = new java.util.HashMap<>();
    private static final java.util.regex.Pattern TEXTURE = java.util.regex.Pattern.compile("[\\[]([a-z0-9_.-]+:[a-z0-9_./-]+)[\\]]?[(]blur=");
    private static int told = 0;
    private static final java.util.Set<String> SEEN = new java.util.HashSet<>();

    /**
     * The creature's own texture turned to stone: every pixel keeps its light and dark (so faces, armour and scales stay
     * carved in), loses its colour, takes the grain of stone, and keeps its holes. Null when the picture cannot be read.
     */
    private static RenderType carved(ResourceLocation tex, boolean gold) {
        String key = tex + (gold ? "#gold" : "");
        if (CARVED.containsKey(key)) return CARVED.get(key);
        RenderType made = null;
        Minecraft mc = Minecraft.getInstance();
        try (java.io.InputStream in = mc.getResourceManager().open(tex);
             java.io.InputStream grainIn = mc.getResourceManager().open(STONE_TEX)) {
            com.mojang.blaze3d.platform.NativeImage img = com.mojang.blaze3d.platform.NativeImage.read(in);
            try (com.mojang.blaze3d.platform.NativeImage grain = com.mojang.blaze3d.platform.NativeImage.read(grainIn)) {
                for (int y = 0; y < img.getHeight(); y++) {
                    for (int x = 0; x < img.getWidth(); x++) {
                        int c = img.getPixelRGBA(x, y);
                        int a = c >>> 24;
                        if (a < 26) {       // ghostly creatures are faint all over: only the truly empty parts stay holes
                         img.setPixelRGBA(x, y, 0); continue; }
                        float lum = (0.299f * (c & 255) + 0.587f * (c >> 8 & 255) + 0.114f * (c >> 16 & 255)) / 255f;
                        float g = (grain.getPixelRGBA(x % grain.getWidth(), y % grain.getHeight()) >> 8 & 255) / 126f;   // stone's own grain, around 1
                        if (gold) {         // cast gold: the same carving, in a warm bright ramp with little grain
                            float q = (0.50f + 0.50f * lum) * (0.92f + 0.08f * g);
                            int r = Math.min(255, (int) (q * 1.08f * 255f)), gr = Math.min(255, (int) (q * 0.84f * 255f)), bl = Math.min(255, (int) (q * 0.26f * 255f));
                            img.setPixelRGBA(x, y, 0xFF000000 | bl << 16 | gr << 8 | r);
                            continue;
                        }
                        int v = Math.max(0, Math.min(255, (int) ((0.42f + 0.50f * lum) * (0.75f + 0.25f * g) * 255f)));
                        img.setPixelRGBA(x, y, 0xFF000000 | v << 16 | (int) (v * 0.985f) << 8 | (int) (v * 0.97f));
                    }
                }
            }
            ResourceLocation id = ResourceLocation.fromNamespaceAndPath("comamigos_balance", (gold ? "statue_gold/" : "statue/") + tex.getNamespace() + "/" + tex.getPath());
            mc.getTextureManager().register(id, new net.minecraft.client.renderer.texture.DynamicTexture(img));
            made = RenderType.entityCutoutNoCull(id);
        } catch (Throwable t) {
            LOG.info("Statue texture {} not carved ({}): plain stone instead", tex, t.toString());
        }
        CARVED.put(key, made);
        return made;
    }

    /** Hands out one stone buffer for every solid layer of the creature and swallows the layers a statue has no use for. */
    private record StoneSource(MultiBufferSource in, float[] far, int light, boolean gold) implements MultiBufferSource {
        @Override
        public VertexConsumer getBuffer(RenderType type) {
            // only the layer's own name is looked at: the full description lists every setting (one of them is called "outline")
            String n = type.toString();
            int cut = n.indexOf(':');
            n = (cut > 0 ? n.substring(0, cut) : n).toLowerCase(java.util.Locale.ROOT);
            // the format is checked by its parts, not by identity: shader loaders hand out an extended entity format
            VertexFormat f = type.format();
            if (type.mode() != VertexFormat.Mode.QUADS || !f.contains(VertexFormatElement.UV0) || !f.contains(VertexFormatElement.NORMAL)
                    || !f.contains(VertexFormatElement.UV2) || !f.contains(VertexFormatElement.COLOR)
                    || n.contains("shadow") || n.contains("eyes") || n.contains("energy_swirl") || n.contains("glint")
                    || n.contains("outline") || n.contains("lightning") || n.contains("beacon") || n.contains("emissive")) return new Nothing();
            java.util.regex.Matcher m = TEXTURE.matcher(type.toString());
            ResourceLocation tex = m.find() ? ResourceLocation.tryParse(m.group(1)) : null;
            // layers painted from the item and block sheet (held things, flat effects) have no shape of their own in stone
            if (tex != null && tex.getPath().contains("textures/atlas/")) return new Nothing();
            if (far != null) return new Reach(far);
            RenderType own = tex == null ? null : carved(tex, gold);
            return own == null ? new Stone(in.getBuffer(gold ? GOLD : STONE), TILE, light) : new Stone(in.getBuffer(own), 1f, light);
        }
    }

    private record Stone(VertexConsumer to, float tile, int light) implements VertexConsumer {
        @Override public VertexConsumer addVertex(float x, float y, float z) { to.addVertex(x, y, z); return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { to.setColor(255, 255, 255, 255); return this; }
        @Override public VertexConsumer setUv(float u, float v) { to.setUv(u * tile, v * tile); return this; }
        @Override public VertexConsumer setUv1(int u, int v) { to.setUv1(0, 10); return this; }   // never the red or white flash of a hurt or rising creature
        // lit like the block it stands on: creatures that glow by themselves would otherwise shine in torch colours
        @Override public VertexConsumer setUv2(int u, int v) { to.setUv2(light & 0xFFFF, light >> 16 & 0xFFFF); return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { to.setNormal(x, y, z); return this; }
    }

    /** Draws nothing: remembers how far from the feet (the origin) the farthest corner of the model lies, squared. */
    private record Reach(float[] far) implements VertexConsumer {
        @Override public VertexConsumer addVertex(float x, float y, float z) { far[0] = Math.max(far[0], x * x + y * y + z * z); return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { return this; }
        @Override public VertexConsumer setUv(float u, float v) { return this; }
        @Override public VertexConsumer setUv1(int u, int v) { return this; }
        @Override public VertexConsumer setUv2(int u, int v) { return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { return this; }
    }

    /** A fresh one each time: some renderers pair two buffers and refuse the same object twice. */
    private static final class Nothing implements VertexConsumer {
        @Override public VertexConsumer addVertex(float x, float y, float z) { return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { return this; }
        @Override public VertexConsumer setUv(float u, float v) { return this; }
        @Override public VertexConsumer setUv1(int u, int v) { return this; }
        @Override public VertexConsumer setUv2(int u, int v) { return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { return this; }
    }
}
