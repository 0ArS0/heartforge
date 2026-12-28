package dev.porting.balance.client;

import com.google.gson.JsonDeserializationContext;
import com.google.gson.JsonObject;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.Lair;
import dev.porting.balance.tier.LairForm;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.function.Function;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;
import net.neoforged.neoforge.client.event.RenderHighlightEvent;
import net.neoforged.neoforge.client.model.IDynamicBakedModel;
import net.neoforged.neoforge.client.model.QuadTransformers;
import net.neoforged.neoforge.client.model.data.ModelData;
import net.neoforged.neoforge.client.model.geometry.IGeometryBakingContext;
import net.neoforged.neoforge.client.model.geometry.IGeometryLoader;
import net.neoforged.neoforge.client.model.geometry.IUnbakedGeometry;
import net.neoforged.neoforge.client.model.pipeline.QuadBakingVertexConsumer;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.TriState;

/**
 * The look of the great lairs and of their pieces: model files with "loader": "comamigos_balance:lair" and "form": the name of a sculpture
 * (assets/comamigos_balance/lair). Each block of a lair shows only its own share, built the first time it is seen and then part of the
 * landscape like any stone: nothing is drawn anew each frame. The painter's light comes as the tint of each face.
 */
public final class LairClient {
    private LairClient() {}

    /** The materials of each lineage, in the order of its sculptures (looks3d/covil_vol.py, altares.py): textures/block/lair[/lineage]. */
    private static final java.util.Map<String, String[]> MATS = java.util.Map.of(
            "draconic", new String[] {"", "stone", "scale", "bone", "gold", "coin", "skin", "crust", "lava", "red", "gemr", "gemg", "gemb", "brick"},
            "demon", new String[] {"", "stone", "brick", "lava", "horn", "bone", "gold", "iron", "ash", "crim", "wax", "soul"},
            "elf", new String[] {"", "stone", "brick", "lava", "silver", "bark", "leaf", "leafl", "night", "gold", "water"},
            "ent", new String[] {"", "stone", "brick", "lava", "wood", "woodd", "moss", "leaf", "leafl", "leafd", "bloom", "shroom", "hive"},
            "fallen", new String[] {"", "stone", "brick", "lava", "bone", "iron", "hide", "heart", "flesh", "wax", "skin"});
    private static final java.util.Set<String> SHINE = java.util.Set.of("lava", "soul");
    private static final Direction[] DIRS = {Direction.EAST, Direction.WEST, Direction.UP, Direction.DOWN, Direction.SOUTH, Direction.NORTH};

    public static void register(IEventBus modBus) {
        modBus.addListener(ModelEvent.RegisterGeometryLoaders.class, e -> e.register(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "lair"), new Loader()));
        modBus.addListener(RegisterColorHandlersEvent.Block.class, e -> e.register((s, l, p, i) -> grey(i), Lair.blocks()));
        modBus.addListener(RegisterColorHandlersEvent.Item.class, e -> Lair.GOODS.forEach(q -> e.register((s, i) -> grey(i), q.get())));
        // the outline of so jagged a thing is only noise
        NeoForge.EVENT_BUS.addListener(RenderHighlightEvent.Block.class, e -> {
            if (e.getCamera().getEntity().level().getBlockState(e.getTarget().getBlockPos()).getBlock() instanceof LairForm.PartBlock) e.setCanceled(true);
        });
    }

    private static int grey(int shade) {
        if (shade < 0) return -1;
        int v = shade * 17;
        return 0xFF000000 | v << 16 | v << 8 | v;
    }

    private static final class Loader implements IGeometryLoader<Geometry> {
        @Override
        public Geometry read(JsonObject json, JsonDeserializationContext c) { 
            return new Geometry(json.get("form").getAsString(), json.has("kin") ? json.get("kin").getAsString() : "draconic", json.has("cold"));
        }
    }

    private record Geometry(String form, String kin, boolean cold) implements IUnbakedGeometry<Geometry> {
        @Override
        public BakedModel bake(IGeometryBakingContext c, ModelBaker b, Function<Material, TextureAtlasSprite> sprites, ModelState state, ItemOverrides o) {
            String[] mats = MATS.get(kin);
            TextureAtlasSprite[] s = new TextureAtlasSprite[mats.length];
            int lit = 0;
            for (int i = 1; i < s.length; i++) {
                boolean shines = SHINE.contains(mats[i]);
                if (shines && !cold) lit |= 1 << i;
                s[i] = sprites.apply(new Material(TextureAtlas.LOCATION_BLOCKS, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID,
                        "block/lair/" + (kin.equals("draconic") ? "" : kin + "/") + (shines && cold ? "stone" : mats[i]))));
            }
            return new Model(form, s, lit, c.getTransforms());
        }
    }

    private static final class Model implements IDynamicBakedModel {
        private final String form;
        private final TextureAtlasSprite[] sprites;
        private final int lit;                                                       // which materials shine, one bit each
        private final ItemTransforms transforms;
        private volatile LairForm.Quad[][] faces;                                    // read when first needed: most worlds never see a throne
        private volatile AtomicReferenceArray<List<BakedQuad>> baked;
        private volatile List<BakedQuad> item;

        Model(String form, TextureAtlasSprite[] sprites, int lit, ItemTransforms transforms) {
            this.lit = lit;
            this.form = form;
            this.sprites = sprites;
            this.transforms = transforms;
        }

        private synchronized void read() {
            if (baked != null) return;
            faces = LairForm.quads(form);
            baked = new AtomicReferenceArray<>(faces.length * 4);
        }

        @Override
        public List<BakedQuad> getQuads(BlockState s, Direction side, RandomSource r, ModelData d, RenderType t) {
            if (side != null) return List.of();
            if (baked == null) read();
            if (s == null) return item();
            int cell, turns;
            if (s.getBlock() instanceof LairForm.PartBlock b) {
                if (!form.equals(b.kin.file(b.form))) return List.of();
                cell = b.cell(s);
                turns = LairForm.turns(s.getValue(LairForm.PartBlock.FACING));
            } else if (s.getBlock() instanceof Lair.HeartBlock b) {
                LairForm f = LairForm.of(b.kin, Math.max(1, s.getValue(Lair.HeartBlock.LEVEL)));
                cell = f.index(f.wide / 2, 0, f.wide / 2);
                turns = LairForm.turns(s.getValue(Lair.HeartBlock.FACING));
            } else return List.of();
            int at = cell * 4 + turns;
            List<BakedQuad> out = baked.get(at);
            if (out == null) {
                out = new ArrayList<>();
                if (faces[cell] != null) for (LairForm.Quad q : faces[cell]) out.add(bake(q, turns, 0, 0, 0, 1));
                baked.set(at, out = List.copyOf(out));
            }
            return out;
        }

        /** A piece in the hand: two blocks a side, shrunk to one; a core is one block as it is. */
        private List<BakedQuad> item() {
            if (item != null) return item;
            List<BakedQuad> out = new ArrayList<>();
            if (faces.length == 1 && faces[0] != null) for (LairForm.Quad q : faces[0]) out.add(bake(q, 0, 0, 0, 0, 1));
            for (int i = 0; i < faces.length && faces.length == 8; i++)
                if (faces[i] != null) for (LairForm.Quad q : faces[i]) out.add(bake(q, 0, (i >> 2) * 16, (i >> 1 & 1) * 16, (i & 1) * 16, 0.5f));
            return item = List.copyOf(out);
        }

        private BakedQuad bake(LairForm.Quad q, int turns, int ox, int oy, int oz, float scale) {
            float x0 = q.x0(), x1 = q.x1(), z0 = q.z0(), z1 = q.z1(), y0 = q.y0(), y1 = q.y1();
            Direction d = DIRS[q.dir()];
            for (int t = 0; t < turns; t++) {
                float a = x0, b = x1;
                x0 = 16 - z1;
                x1 = 16 - z0;
                z0 = a;
                z1 = b;
                if (d.getAxis().isHorizontal()) d = d.getClockWise();
            }
            float[][] v = switch (d) {                                               // the order of the corners is the game's own: its soft light counts on it
                case UP -> new float[][] {{x0, y1, z0}, {x0, y1, z1}, {x1, y1, z1}, {x1, y1, z0}};
                case DOWN -> new float[][] {{x0, y0, z1}, {x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}};
                case NORTH -> new float[][] {{x1, y1, z0}, {x1, y0, z0}, {x0, y0, z0}, {x0, y1, z0}};
                case SOUTH -> new float[][] {{x0, y1, z1}, {x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}};
                case WEST -> new float[][] {{x0, y1, z0}, {x0, y0, z0}, {x0, y0, z1}, {x0, y1, z1}};
                case EAST -> new float[][] {{x1, y1, z1}, {x1, y0, z1}, {x1, y0, z0}, {x1, y1, z0}};
            };
            boolean lit = (this.lit >> q.mat() & 1) != 0;
            TextureAtlasSprite s = sprites[q.mat()];
            QuadBakingVertexConsumer out = new QuadBakingVertexConsumer();
            out.setDirection(d);
            out.setSprite(s);
            out.setTintIndex(lit ? -1 : q.shade());
            out.setShade(!lit);
            out.setHasAmbientOcclusion(!lit);
            for (float[] p : v) {
                float x = p[0], z = p[2];
                for (int t = 0; t < (4 - turns) % 4; t++) { float a = x; x = 16 - z; z = a; }              // the paint turns with the stone
                float u = q.dir() < 2 ? z : x, w = q.dir() == 2 || q.dir() == 3 ? z : 16 - p[1];
                out.addVertex((p[0] + ox) / 16 * scale, (p[1] + oy) / 16 * scale, (p[2] + oz) / 16 * scale).setColor(-1).setUv(s.getU(u / 16), s.getV(w / 16)).setUv2(0, 0)
                        .setNormal(d.getStepX(), d.getStepY(), d.getStepZ());
            }
            BakedQuad done = out.bakeQuad();
            if (lit) QuadTransformers.settingEmissivity(15).processInPlace(done);
            return done;
        }

        @Override
        public boolean useAmbientOcclusion() { return true; }

        /** Soft light even where it burns: otherwise the glowing blocks would show their edges. */
        @Override
        public TriState useAmbientOcclusion(BlockState s, ModelData d, RenderType t) { return TriState.TRUE; }

        @Override
        public boolean isGui3d() { return true; }

        @Override
        public boolean usesBlockLight() { return true; }

        @Override
        public boolean isCustomRenderer() { return false; }

        @Override
        public TextureAtlasSprite getParticleIcon() { return sprites[1]; }

        @Override
        public ItemTransforms getTransforms() { return transforms; }

        @Override
        public ItemOverrides getOverrides() { return ItemOverrides.EMPTY; }
    }
}
