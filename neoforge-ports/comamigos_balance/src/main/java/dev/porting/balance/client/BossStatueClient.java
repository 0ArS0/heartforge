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
import org.joml.Matrix4f;

/**
 * Draws the statue: the portrayed creature's own model, standing still, scaled to fit about a block and a half above
 * the pedestal, with every surface repainted in stone (the creature's own texture is swapped for a stone one and its
 * glowing, shadow and aura layers are dropped). The creature is only asked for its shape once: from then on the statue
 * is a still mesh in the world and in the hand, and a small picture in a slot. A creature that cannot be made or drawn
 * leaves a bare pedestal.
 */
public final class BossStatueClient {
    private BossStatueClient() {}

    private static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
    private static final ResourceLocation STONE_TEX = ResourceLocation.withDefaultNamespace("textures/block/stone.png");
    private static final RenderType STONE = RenderType.entityCutoutNoCull(STONE_TEX);
    private static final ResourceLocation GOLD_TEX = ResourceLocation.withDefaultNamespace("textures/block/gold_block.png");
    private static final RenderType GOLD = RenderType.entityCutoutNoCull(GOLD_TEX);
    private static final float TILE = 8f;       // how many times the stone texture repeats across the creature's texture sheet
    private static final int SETTLE = 160;

    private static final float MAX_REACH = 12f;   // life size up to here; only the true giants are brought down to it

    public static void register(IEventBus modBus) {
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(net.neoforged.neoforge.client.event.RenderFrameEvent.Pre.class, e -> {
            frame++;
            left = PER_FRAME;
        });
        modBus.addListener(net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent.class, e -> e.registerReloadListener(
                (net.minecraft.server.packs.resources.ResourceManagerReloadListener) m -> forget()));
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
    private static float scaleOf(Carving c) {
        float real = Math.max(0.4f, c.reach);
        return real <= MAX_REACH ? 1f : MAX_REACH / real;
    }

    // ---------------------------------------------------------------- carving, once for each creature
    private static final long PER_FRAME = 4_000_000;           // nanoseconds of carving in one frame: a full tab fills up little by little
    private static long left = PER_FRAME, frame;
    private static final java.util.Map<String, Carving> CARVINGS = new java.util.HashMap<>();

    private record Layer(ResourceLocation tex, float[] faces) {}

    private static final class Carving {
        final String entity;
        Entity model;
        int age;
        long settled = -1;
        boolean failed;
        float reach;
        java.util.List<Layer> layers;                          // null until carved
        final Picture[] pictures = new Picture[2];             // in stone, in gold

        Carving(String entity) {
            this.entity = entity;
        }
    }

    /** The statue of this creature as far as it is carved: a little more of it is done each time it is asked for. */
    private static Carving carving(String entity) {
        Carving c = CARVINGS.computeIfAbsent(entity, Carving::new);
        Minecraft mc = Minecraft.getInstance();
        if (c.layers != null || c.failed || left <= 0 || mc.level == null || mc.isPaused()) return c;     // a paused game holds every pose
        long since = System.nanoTime();
        try {
            carve(c, mc);
        } catch (Throwable t) {
            c.failed = true;
            LOG.warn("Statue of {} cannot be shown: {}", entity, t.toString());
        }
        if (c.failed || c.layers != null) c.model = null;
        left -= System.nanoTime() - since;
        return c;
    }

    private static void carve(Carving c, Minecraft mc) {
        if (c.model == null || c.model.level() != mc.level) {
            Entity made = EntityType.byString(c.entity).map(t -> t.create(mc.level)).orElse(null);
            if (made == null) {
                c.failed = true;
                return;
            }
            if (mc.player != null) made.setPos(mc.player.position());
            made.setYRot(0); made.yRotO = 0; made.setXRot(0); made.xRotO = 0;
            if (made instanceof LivingEntity l) { l.yBodyRot = 0; l.yBodyRotO = 0; l.yHeadRot = 0; l.yHeadRotO = 0; }
            c.model = made;
            c.age = 0;
        }
        // Many creatures open with a rising or summoning motion that starts from nothing. The creature runs eight seconds of
        // its own time unseen (tickCount long past any rising-from-the-ground moment), and only then its shape is written down.
        long from = System.nanoTime();
        while (c.age < SETTLE) {
            if (System.nanoTime() - from > left) return;
            c.age += 4;
            c.model.tickCount = 400 + c.age;
            pose(c.model, type -> new Nothing());
            c.settled = frame;
        }
        if (c.settled == frame) return;                        // the pose itself in a frame of its own: some models move once a frame
        c.model.tickCount = 404 + c.age;
        java.util.Map<java.util.Optional<ResourceLocation>, java.util.List<StatueShape.Pen>> pens = new java.util.LinkedHashMap<>();
        pose(c.model, type -> {
            if (!solid(type)) return new Nothing();
            java.util.regex.Matcher m = TEXTURE.matcher(type.toString());
            ResourceLocation tex = m.find() ? ResourceLocation.tryParse(m.group(1)) : null;
            // layers painted from the item and block sheet (held things, flat effects) have no shape of their own in stone
            if (tex != null && tex.getPath().contains("textures/atlas/")) return new Nothing();
            StatueShape.Pen pen = new StatueShape.Pen();       // a fresh one each time: some renderers pair two and refuse the same twice
            pens.computeIfAbsent(java.util.Optional.ofNullable(tex), k -> new java.util.ArrayList<>()).add(pen);
            return pen;
        });
        java.util.List<Layer> layers = new java.util.ArrayList<>();
        float reach = 0;
        int corners = 0;
        for (var e : pens.entrySet()) for (StatueShape.Pen pen : e.getValue()) {
            float[] faces = pen.faces();
            if (faces.length == 0) continue;
            layers.add(new Layer(e.getKey().orElse(null), faces));
            // the hit box says little about how far a body really reaches (serpents, wings, tentacles): the shape itself does
            reach = Math.max(reach, StatueShape.reach(faces));
            corners += faces.length / StatueShape.EACH;
        }
        c.reach = reach > 0.1f ? reach : Math.max(c.model.getBbHeight(), c.model.getBbWidth());
        c.layers = layers;
        LOG.debug("Statue of {} carved: {} faces in {} layers", c.entity, corners / 4, layers.size());
    }

    /** The creature's own renderer, called directly: no ground shadow, flames or hit box around a statue. */
    private static void pose(Entity e, MultiBufferSource into) {
        drawWith(Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(e), e, 0f, new PoseStack(), into, 0xF000F0);
    }

    /** Other pictures may be in use now: everything is carved again when it is next seen. */
    private static void forget() {
        var textures = Minecraft.getInstance().getTextureManager();
        for (Carving c : CARVINGS.values()) for (Picture p : c.pictures) if (p != null && p.id != null) textures.release(p.id);
        CARVINGS.clear();
        CARVED.clear();
    }

    /** Draws the creature of this statue on its pedestal (the pedestal itself is the model of the block). */
    private static void draw(Carving c, net.minecraft.world.level.block.state.BlockState state, PoseStack ps, MultiBufferSource buffers, int light) {
        if (c.layers == null) return;
        boolean gold = state.getValue(BossStatue.StatueBlock.GOLD);
        ps.pushPose();
        stand(ps, c, state);
        for (Layer l : c.layers) {
            RenderType own = l.tex == null ? null : carved(l.tex, gold);
            StatueShape.draw(l.faces, own == null ? TILE : 1f, ps.last().pose(), ps.last().normal(), buffers.getBuffer(own != null ? own : gold ? GOLD : STONE), light);
        }
        ps.popPose();
    }

    private static void stand(PoseStack ps, Carving c, net.minecraft.world.level.block.state.BlockState state) {
        float s = scaleOf(c);
        ps.translate(0.5, 0.375, 0.5);
        ps.mulPose(Axis.YP.rotationDegrees(-state.getValue(BossStatue.StatueBlock.FACING).toYRot()));
        ps.scale(s, s, s);
    }

    // ---------------------------------------------------------------- the picture shown in a slot
    private static final class Picture {
        java.util.concurrent.CompletableFuture<int[]> painting;
        ResourceLocation id;                                   // null until it is ready
        RenderType type;
        Matrix4f back;                                         // from the slot to where the item is being drawn
    }

    /** The picture of a carved statue, painted away from the drawing thread; null while it is not ready. */
    private static Picture picture(Carving c, net.minecraft.world.level.block.state.BlockState state, net.minecraft.world.item.ItemStack stack) {
        boolean gold = state.getValue(BossStatue.StatueBlock.GOLD);
        Picture p = c.pictures[gold ? 1 : 0];
        Minecraft mc = Minecraft.getInstance();
        if (p == null) {
            p = c.pictures[gold ? 1 : 0] = new Picture();
            PoseStack ps = new PoseStack();
            mc.getItemRenderer().getModel(stack, null, null, 0).getTransforms().gui.apply(false, ps);
            ps.translate(-0.5f, -0.5f, -0.5f);
            p.back = new Matrix4f(ps.last().pose()).invert();
            fit(ps, c);
            Matrix4f floor = new Matrix4f(ps.last().pose());
            stand(ps, c, state);
            Matrix4f body = new Matrix4f(ps.last().pose());
            java.util.Map<ResourceLocation, StatueShape.Pen> foot = new java.util.LinkedHashMap<>();
            var model = mc.getBlockRenderer().getBlockModel(state);
            for (int d = 0; d <= 6; d++) {
                var side = d == 6 ? null : net.minecraft.core.Direction.values()[d];
                for (var quad : model.getQuads(state, side, net.minecraft.util.RandomSource.create(0), net.neoforged.neoforge.client.model.data.ModelData.EMPTY, null))
                    copy(quad, foot.computeIfAbsent(quad.getSprite().contents().name().withPath(q -> "textures/" + q + ".png"), k -> new StatueShape.Pen()));
            }
            p.painting = java.util.concurrent.CompletableFuture.supplyAsync(() -> {
                java.util.List<StatueShape.Piece> pieces = new java.util.ArrayList<>();
                foot.forEach((tex, pen) -> {
                    StatueShape.Skin skin = skin(tex);
                    if (skin != null) pieces.add(new StatueShape.Piece(pen.faces(), floor, skin, 1f));
                });
                java.util.Map<ResourceLocation, StatueShape.Skin> stone = new java.util.HashMap<>();
                for (Layer l : c.layers) {
                    StatueShape.Skin own = l.tex == null ? null : stone.computeIfAbsent(l.tex, t -> stone(t, gold));
                    StatueShape.Skin skin = own != null ? own : skin(gold ? GOLD_TEX : STONE_TEX);
                    if (skin != null) pieces.add(new StatueShape.Piece(l.faces, body, skin, own == null ? TILE : 1f));
                }
                return StatueShape.paint(pieces);
            }, net.minecraft.Util.backgroundExecutor());
        }
        if (p.id == null && p.painting != null && p.painting.isDone()) {
            var done = p.painting;
            p.painting = null;                                 // whatever comes of it, it is not tried again
            try {
                int[] px = done.join();
                var img = new com.mojang.blaze3d.platform.NativeImage(StatueShape.PICTURE, StatueShape.PICTURE, false);
                for (int i = 0; i < px.length; i++) img.setPixelRGBA(i % StatueShape.PICTURE, i / StatueShape.PICTURE, px[i]);
                var texture = new net.minecraft.client.renderer.texture.DynamicTexture(img);
                texture.setFilter(true, false);
                ResourceLocation id = ResourceLocation.fromNamespaceAndPath("comamigos_balance", (gold ? "statue_picture_gold/" : "statue_picture/") + c.entity.replace(':', '/'));
                mc.getTextureManager().register(id, texture);
                p.type = RenderType.text(id);
                p.id = id;
            } catch (Throwable t) {
                LOG.warn("Statue of {} has no picture: {}", c.entity, t.toString());
            }
        }
        return p.id == null ? null : p;
    }

    /** A face of a block's model, its corners counted on its own texture instead of the shared sheet. */
    private static void copy(net.minecraft.client.renderer.block.model.BakedQuad quad, StatueShape.Pen pen) {
        int[] v = quad.getVertices();
        var sprite = quad.getSprite();
        var to = quad.getDirection();
        for (int i = 0, each = v.length / 4; i < v.length; i += each) {
            float u = (Float.intBitsToFloat(v[i + 4]) - sprite.getU0()) / (sprite.getU1() - sprite.getU0());
            float w = (Float.intBitsToFloat(v[i + 5]) - sprite.getV0()) / (sprite.getV1() - sprite.getV0());
            pen.addVertex(Float.intBitsToFloat(v[i]), Float.intBitsToFloat(v[i + 1]), Float.intBitsToFloat(v[i + 2]))
                    .setUv(Math.clamp(u, 0f, 0.9999f), Math.clamp(w, 0f, 0.9999f)).setNormal(to.getStepX(), to.getStepY(), to.getStepZ());
        }
    }

    /** Brings pedestal and creature down to the size of a block. */
    private static void fit(PoseStack ps, Carving c) {
        float fit = 1f / Math.max(1f, 0.375f + c.reach * scaleOf(c));
        ps.translate(0.5, 0, 0.5);
        ps.scale(fit, fit, fit);
        ps.translate(-0.5, 0, -0.5);
    }

    private static final class Renderer implements BlockEntityRenderer<BossStatue.StatueEntity> {
        @Override
        public void render(BossStatue.StatueEntity be, float partial, PoseStack ps, MultiBufferSource buffers, int light, int overlay) {
            boolean gold = be.getBlockState().getValue(BossStatue.StatueBlock.GOLD);
            if (!be.entity.isEmpty()) draw(carving(be.entity), be.getBlockState(), ps, buffers, light);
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
        ItemView() {
            super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        }

        @Override
        public void renderByItem(net.minecraft.world.item.ItemStack stack, net.minecraft.world.item.ItemDisplayContext ctx, PoseStack ps,
                                 MultiBufferSource buffers, int light, int overlay) {
            Minecraft mc = Minecraft.getInstance();
            net.minecraft.nbt.CompoundTag tag = BossStatue.dataOf(stack);
            net.minecraft.world.level.block.state.BlockState state = BossStatue.BLOCK.get().defaultBlockState().setValue(BossStatue.StatueBlock.GOLD, tag.getBoolean("gold"));
            Carving c = tag.getString("entity").isEmpty() ? null : carving(tag.getString("entity"));
            if (c != null && c.layers == null) c = null;       // only the pedestal while it is being carved
            if (c != null && ctx == net.minecraft.world.item.ItemDisplayContext.GUI) {
                Picture p = picture(c, state, stack);
                if (p != null) {
                    Matrix4f at = new Matrix4f(ps.last().pose()).mul(p.back);
                    VertexConsumer to = buffers.getBuffer(p.type);
                    to.addVertex(at, -1, 1, 0).setColor(-1).setUv(0, 0).setLight(0xF000F0);
                    to.addVertex(at, -1, -1, 0).setColor(-1).setUv(0, 1).setLight(0xF000F0);
                    to.addVertex(at, 1, -1, 0).setColor(-1).setUv(1, 1).setLight(0xF000F0);
                    to.addVertex(at, 1, 1, 0).setColor(-1).setUv(1, 0).setLight(0xF000F0);
                    return;
                }
                c = null;
            }
            ps.pushPose();
            if (c != null) fit(ps, c);
            try {
                mc.getBlockRenderer().renderSingleBlock(state, ps, buffers, light, overlay);
            } catch (Throwable t) {
                LOG.debug("Statue pedestal not drawn as an item: {}", t.toString());
            }
            if (c != null) draw(c, state, ps, buffers, light);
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

    /** The creature's own texture turned to stone, ready for drawing. Null when the picture cannot be read. */
    private static RenderType carved(ResourceLocation tex, boolean gold) {
        String key = tex + (gold ? "#gold" : "");
        if (CARVED.containsKey(key)) return CARVED.get(key);
        RenderType made = null;
        StatueShape.Skin skin = stone(tex, gold);
        if (skin == null) LOG.info("Statue texture {} not carved: plain stone instead", tex);
        else {
            var img = new com.mojang.blaze3d.platform.NativeImage(skin.wide(), skin.high(), false);
            for (int i = 0; i < skin.px().length; i++) img.setPixelRGBA(i % skin.wide(), i / skin.wide(), skin.px()[i]);
            ResourceLocation id = ResourceLocation.fromNamespaceAndPath("comamigos_balance", (gold ? "statue_gold/" : "statue/") + tex.getNamespace() + "/" + tex.getPath());
            Minecraft.getInstance().getTextureManager().register(id, new net.minecraft.client.renderer.texture.DynamicTexture(img));
            made = RenderType.entityCutoutNoCull(id);
        }
        CARVED.put(key, made);
        return made;
    }

    private static StatueShape.Skin skin(ResourceLocation tex) {
        try (java.io.InputStream in = Minecraft.getInstance().getResourceManager().open(tex);
             com.mojang.blaze3d.platform.NativeImage img = com.mojang.blaze3d.platform.NativeImage.read(in)) {
            return new StatueShape.Skin(img.getWidth(), img.getHeight(), img.getPixelsRGBA());
        } catch (Throwable t) {
            return null;
        }
    }

    /**
     * Every pixel keeps its light and dark (so faces, armour and scales stay carved in), loses its colour, takes the grain
     * of stone, and keeps its holes.
     */
    private static StatueShape.Skin stone(ResourceLocation tex, boolean gold) {
        StatueShape.Skin from = skin(tex), grain = skin(STONE_TEX);
        if (from == null || grain == null) return null;
        int[] px = from.px();
        for (int i = 0; i < px.length; i++) {
            int c = px[i];
            if (c >>> 24 < 26) {                               // ghostly creatures are faint all over: only the truly empty parts stay holes
                px[i] = 0;
                continue;
            }
            float lum = (0.299f * (c & 255) + 0.587f * (c >> 8 & 255) + 0.114f * (c >> 16 & 255)) / 255f;
            float g = (grain.px()[i / from.wide() % grain.high() * grain.wide() + i % from.wide() % grain.wide()] >> 8 & 255) / 126f;   // stone's own grain, around 1
            if (gold) {                                        // cast gold: the same carving, in a warm bright ramp with little grain
                float q = (0.50f + 0.50f * lum) * (0.92f + 0.08f * g);
                int r = Math.min(255, (int) (q * 1.08f * 255f)), gr = Math.min(255, (int) (q * 0.84f * 255f)), bl = Math.min(255, (int) (q * 0.26f * 255f));
                px[i] = 0xFF000000 | bl << 16 | gr << 8 | r;
                continue;
            }
            int v = Math.max(0, Math.min(255, (int) ((0.42f + 0.50f * lum) * (0.75f + 0.25f * g) * 255f)));
            px[i] = 0xFF000000 | v << 16 | (int) (v * 0.985f) << 8 | (int) (v * 0.97f);
        }
        return from;
    }

    /** Whether a layer of the creature belongs in stone: glows, shadows, auras and glints do not. */
    private static boolean solid(RenderType type) {
        // only the layer's own name is looked at: the full description lists every setting (one of them is called "outline")
        String n = type.toString();
        int cut = n.indexOf(':');
        n = (cut > 0 ? n.substring(0, cut) : n).toLowerCase(java.util.Locale.ROOT);
        // the format is checked by its parts, not by identity: shader loaders hand out an extended entity format
        VertexFormat f = type.format();
        return type.mode() == VertexFormat.Mode.QUADS && f.contains(VertexFormatElement.UV0) && f.contains(VertexFormatElement.NORMAL)
                && f.contains(VertexFormatElement.UV2) && f.contains(VertexFormatElement.COLOR)
                && !n.contains("shadow") && !n.contains("eyes") && !n.contains("energy_swirl") && !n.contains("glint")
                && !n.contains("outline") && !n.contains("lightning") && !n.contains("beacon") && !n.contains("emissive");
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
