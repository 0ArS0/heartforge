package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.commands.Commands;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.CalculateDetachedCameraDistanceEvent;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.zip.GZIPInputStream;

/**
 * Preview of the race forms on yourself, for looking at them in game: /linhagem <raça> <0-9>, subir, descer, encarnar,
 * jornada, animar, recarregar, tela (LineageScreen), sair. Seen only on this screen: no power, no progress, nothing goes to the server.
 * The shapes come from looks3d/export_beyond.py, one file per form with its skeleton, read when asked for; LineageAnim
 * moves the bones. The wearer's own limbs are bones too: pose() bends them, so armour and held things go along. Fire is
 * a loop of 16 shapes whose foot follows the bone while the flame stays upright. The incarnations replace the whole body.
 */
public final class LineageGallery {
    private LineageGallery() {}

    private static final String[] KEYS = {"draconico", "demon", "ent", "elfo", "fallen"};
    private static final int[] COLOURS = {0xff8a1e, 0xff4a14, 0x8ee04a, 0xcfe4ff, 0x7a45ff};
    private static final String FORMS = "/heartforge_gallery/formas/";
    private static final int LAST = 9, INCARNATE = 10;
    /** /linhagem is a workshop tool: it only exists in games started with -Dheartforge.previa=true. */
    private static final boolean PREVIEW = Boolean.getBoolean("heartforge.previa");
    private static final int FIRE = 1, LOOSE = 3;                                          // kind and extra, as in export_beyond.py
    private static final int HUG = 0, SOLID = 1, GLOW = 2, SKIN = 3;
    private static final int PARTS = 7;                                                    // bones 1-6 of the worn forms: body, head, arms, legs
    private static final float HEAD_SCALE = 1.03f, TILT = 0.07f;
    /** Where each part of the wearer stands at rest, in the sculptures' px, inverted. */
    private static final Matrix4f[] REST = {null, new Matrix4f().translate(0, 18, 0), new Matrix4f().translate(0, 28, 0).scale(HEAD_SCALE),
            new Matrix4f().translate(5, 22, 0).rotateZ(TILT).translate(1, -4, 0), new Matrix4f().translate(-5, 22, 0).rotateZ(-TILT).translate(-1, -4, 0),
            new Matrix4f().translate(2, 6, 0), new Matrix4f().translate(-2, 6, 0)};
    private static final int GATHER = 40, GATHER_INCARNATE = 60, STAY = 90;               // ticks
    static final RenderType SOLID_TYPE, GLOW_TYPE;

    static {
        ResourceLocation white = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "textures/gallery_white.png");
        SOLID_TYPE = RenderType.entityCutout(white);
        GLOW_TYPE = RenderType.eyes(white);
        for (int i = 1; i < PARTS; i++) REST[i].invert();
    }

    /** Quads of one piece: 12 coordinates each (px), the face they look to (0-5: +x -x +y -y +z -z), the colour. */
    record Quads(float[] pos, byte[] face, int[] colour) {}

    /** on: bone. frames: one, or the loop of a flame. */
    record Mesh(int kind, int on, int extra, int layer, Matrix4f local, char axis, float speed, float swing, Vector3f foot, Quads[] frames) {
        boolean glows() { return layer == GLOW; }
    }

    record Form(String name, int skin, String id, String kind, LineageAnim anim, List<Mesh> meshes) {}

    private static int race = -1, stage, next, before, clock, changeAt, changedAt = -1000;
    private static boolean journey, plain;
    private static Form form;
    private static CompletableFuture<Form> coming;
    private static boolean drawing;                                                        // the wearer is being drawn in third person, not just the hand
    private static Matrix4f[] joints;

    public static void register(IEventBus modBus, IEventBus bus) {
        if (PREVIEW) bus.addListener(RegisterClientCommandsEvent.class, event -> {
            var root = Commands.literal("linhagem");
            for (String word : new String[]{"subir", "descer", "encarnar", "sair"})
                root.then(Commands.literal(word).executes(c -> show(word)));
            for (String name : KEYS) {
                root.then(Commands.literal(name).executes(c -> show(name + " 0"))
                        .then(Commands.literal("jornada").executes(c -> show(name + " jornada")))
                        .then(Commands.argument("etapa", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0, LAST))
                                .executes(c -> show(name + " " + com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(c, "etapa")))));
            }
            root.then(Commands.literal("tela").executes(c -> show("tela"))
                    .then(Commands.literal("exemplo").executes(c -> show("tela exemplo"))));
            root.then(Commands.literal("recarregar").executes(c -> show("recarregar")));
            root.then(Commands.literal("animar").then(Commands.argument("movimento", com.mojang.brigadier.arguments.StringArgumentType.word())
                    .suggests((c, b) -> net.minecraft.commands.SharedSuggestionProvider.suggest(form == null ? List.<String>of() : form.anim.names(), b))
                    .executes(c -> show("animar " + com.mojang.brigadier.arguments.StringArgumentType.getString(c, "movimento")))));
            event.getDispatcher().register(root);
        });
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> clear());
        bus.addListener(ClientTickEvent.Post.class, e -> tick());
        bus.addListener(net.neoforged.bus.api.EventPriority.LOWEST, RenderPlayerEvent.Pre.class, LineageGallery::before);
        bus.addListener(RenderPlayerEvent.Post.class, LineageGallery::after);
        bus.addListener(CalculateDetachedCameraDistanceEvent.class, e -> {              // room to see the wings and the great forms
            if (form != null) e.setDistance(e.getDistance() * (form.skin == 0 ? 1.8f : stage >= 6 ? 1.15f : 1f));
        });
        modBus.addListener(EntityRenderersEvent.AddLayers.class, e -> {
            for (PlayerSkin.Model skin : e.getSkins()) if (e.getSkin(skin) instanceof LivingEntityRenderer<?, ?> r) add(r);
        });
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void add(LivingEntityRenderer r) {
        r.addLayer(new Layer(r));
    }

    /** Is the preview what this player wears now? The usual race look steps aside. */
    static boolean on(Player p) {
        return form != null && p == Minecraft.getInstance().player;
    }

    /** The Elf's cloth cloak goes along with the preview: 2 or 3 as in ElfCloakClient.stage, 0 none, -1 no preview. */
    static int cloak(Player p) {
        return !on(p) ? -1 : race != 3 || stage < 2 || stage >= LAST ? 0 : Math.min(stage, 3);
    }

    private static void clear() {
        race = -1;
        form = null;
        coming = null;
        journey = false;
    }

    /** "<raça> <0-9>", "<raça> jornada", "subir", "descer", "encarnar" or "sair"; with "ja " before, no transition. 1 if done. */
    static int show(String words) {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p == null) return 0;
        boolean now = words.startsWith("ja ");
        String[] w = (now ? words.substring(3) : words).split(" ");
        journey = false;
        int to;
        switch (w[0]) {
            case "sair" -> { clear(); return 1; }
            case "tela" -> {                                                // once the chat has closed itself
                String rest = words.substring(words.indexOf("tela") + 4);
                Minecraft.getInstance().tell(() -> LineageScreen.open(rest));
                return 1;
            }
            case "animar" -> {                                              // a movement by name; with a number after it, stopped there
                if (form == null) return say(p, "Escolha primeiro uma linhagem.");
                String label = w.length > 2 ? form.anim.hold(w[1], Float.parseFloat(w[2])) : form.anim.play(w[1]);
                say(p, label == null ? "Esta forma não conhece esse movimento." : label);
                return label == null ? 0 : 1;
            }
            case "recarregar" -> {
                if (form == null) return say(p, "Escolha primeiro uma linhagem.");
                form = new Form(form.name, form.skin, form.id, form.kind, new LineageAnim(form.id, form.kind, form.anim.bones, form.skin != 0), form.meshes);
                say(p, LineageAnim.hasOwn() ? "Movimentos relidos, com os seus ajustes." : "Movimentos relidos. Nenhum ajuste seu foi encontrado.");
                return 1;
            }
            case "subir", "descer", "encarnar" -> {
                if (race < 0) return say(p, "Escolha primeiro uma linhagem.");
                if (coming != null) return say(p, "A mudança já começou.");
                if (w[0].equals("encarnar")) to = stage == INCARNATE ? before : INCARNATE;
                else if (stage == INCARNATE) to = before;
                else to = stage + (w[0].equals("subir") ? 1 : -1);
                if (to < 0) return say(p, "Não há nada antes desta forma.");
            }
            default -> {
                int r = List.of(KEYS).indexOf(w[0]);
                if (r < 0) return 0;
                journey = w.length > 1 && w[1].equals("jornada");
                to = w.length < 2 || journey ? 0 : w[1].equals("m") ? INCARNATE : Integer.parseInt(w[1]);
                if (r != race || journey) now = true;                       // another race: nothing to grow out of
                race = r;
            }
        }
        if (Minecraft.getInstance().options.getCameraType() == CameraType.FIRST_PERSON)
            Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_BACK);
        go(p, to, now);
        return 1;
    }

    private static int say(LocalPlayer p, String text) {
        p.displayClientMessage(Component.literal(text), true);
        return 0;
    }

    private static void go(LocalPlayer p, int to, boolean now) {
        if (to == INCARNATE && stage != INCARNATE) before = now ? LAST : stage;
        next = to;
        plain = now;
        String file = KEYS[race] + "_" + (to == INCARNATE ? "m" : String.valueOf(to)), id = KEYS[race] + to;
        coming = CompletableFuture.supplyAsync(() -> read(FORMS + file + ".gz", id));
        boolean up = form != null && to > stage;
        changeAt = clock + (now ? 0 : !up ? 12 : to == INCARNATE ? GATHER_INCARNATE : GATHER);
        if (!now && up) sound(p, SoundEvents.BEACON_POWER_SELECT, 0.7f, to == INCARNATE ? 0.5f : 0.8f);
    }

    private static void sound(LocalPlayer p, SoundEvent s, float volume, float pitch) {
        p.clientLevel.playLocalSound(p.getX(), p.getY(), p.getZ(), s, SoundSource.PLAYERS, volume, pitch, false);
    }

    // ---- one form apart from the worn one, for LineageScreen
    static final class Portrait {
        private final int race, stage;
        private final CompletableFuture<Form> read;
        private int since = -1;
        private float[] box;

        private Portrait(int race, int stage) {
            this.race = race;
            this.stage = stage;
            String file = KEYS[race] + "_" + (stage == INCARNATE ? "m" : String.valueOf(stage));
            read = CompletableFuture.supplyAsync(() -> LineageGallery.read(FORMS + file + ".gz", KEYS[race] + stage));
        }

        boolean ready() { return read.isDone() && read.join() != null; }

        void tick() {
            LocalPlayer p = Minecraft.getInstance().player;
            if (!ready() || p == null) return;
            if (since < 0) {
                since = clock;
                read.join().anim.play("parado");
            }
            read.join().anim.tick(p);
        }

        /** Half the width and the height of the form, in blocks. */
        private float[] size(Form f) {
            if (box == null) {
                float wide = 0, tall = 0;
                for (Mesh m : f.meshes) if (m.kind != FIRE) for (int i = 0; i < m.frames[0].pos.length; i += 3) {
                    Vector3f v = m.local.transformPosition(new Vector3f(m.frames[0].pos[i], m.frames[0].pos[i + 1], m.frames[0].pos[i + 2]));
                    wide = Math.max(wide, Math.abs(v.x));
                    tall = Math.max(tall, v.y);
                }
                box = new float[]{wide / 16f, tall / 16f};
            }
            return box;
        }

        /** Feet at x, y; no wider nor taller than asked; yaw in degrees, 0 facing out of the screen. alive: his own body as it is now, not the form of the book. */
        void draw(net.minecraft.client.gui.GuiGraphics g, int x, int y, int wide, int tall, float yaw, boolean undressed, boolean alive) {
            LocalPlayer p = Minecraft.getInstance().player;
            if (since < 0 || p == null) return;
            Form f = read.join();
            float[] b = size(f);                                         // wings may brush the edges, crowns may not
            float scale = Math.min(tall / Math.max(f.skin == 0 ? 0f : 2.3f, b[1] * (f.skin == 0 ? 1.05f : 1.2f)), wide / 2f / Math.max(0.9f, b[0] * 0.8f));
            body(g, x, y, scale, yaw, undressed, race, stage, since, alive ? null : f);
        }
    }

    /** This player's own body with a form over it, or as it is (form null), still and turned by yaw. */
    static void body(net.minecraft.client.gui.GuiGraphics g, int x, int y, float scale, float yaw, boolean undressed, int race, int stage, int since, Form f) {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p == null) return;
        var bodies = Minecraft.getInstance().getEntityRenderDispatcher();
        if (bodies.camera == null) bodies.prepare(p.level(), Minecraft.getInstance().gameRenderer.getMainCamera(), p);   // a screen over the very first frame of a world
        int r0 = LineageGallery.race, s0 = LineageGallery.stage, at0 = changedAt;
        Form f0 = form;
        CompletableFuture<Form> c0 = coming;
        Matrix4f[] j0 = joints;
        boolean d0 = drawing;
        float body = p.yBodyRot, bodyO = p.yBodyRotO, yr = p.getYRot(), xr = p.getXRot(), xo = p.xRotO, head = p.yHeadRot, headO = p.yHeadRotO;
        Inventory bag = p.getInventory();
        List<ItemStack> worn = List.copyOf(bag.armor);
        ItemStack held = bag.getSelected(), off = bag.offhand.get(0);
        try {
            bare = undressed;
            if (undressed) {                                         // only for this drawing, and only in this copy of the player
                java.util.Collections.fill(bag.armor, ItemStack.EMPTY);
                bag.offhand.set(0, ItemStack.EMPTY);
                if (Inventory.isHotbarSlot(bag.selected)) bag.items.set(bag.selected, ItemStack.EMPTY);
            }
            LineageGallery.race = race;
            LineageGallery.stage = stage;
            changedAt = since;
            form = f;
            coming = null;
            p.yBodyRot = p.yBodyRotO = p.yHeadRot = p.yHeadRotO = 180f + yaw;
            p.setYRot(180f + yaw);
            p.setXRot(0f);
            p.xRotO = 0f;
            net.minecraft.client.gui.screens.inventory.InventoryScreen.renderEntityInInventory(g, x, y, scale, new Vector3f(),
                    new Quaternionf().rotateZ((float) Math.PI).rotateX(-0.12f), null, p);
        } finally {
            bare = false;
            if (undressed) {
                for (int i = 0; i < worn.size(); i++) bag.armor.set(i, worn.get(i));
                bag.offhand.set(0, off);
                if (Inventory.isHotbarSlot(bag.selected)) bag.items.set(bag.selected, held);
            }
            LineageGallery.race = r0;
            LineageGallery.stage = s0;
            changedAt = at0;
            form = f0;
            coming = c0;
            joints = j0;
            drawing = d0;
            p.yBodyRot = body;
            p.yBodyRotO = bodyO;
            p.setYRot(yr);
            p.setXRot(xr);
            p.xRotO = xo;
            p.yHeadRot = head;
            p.yHeadRotO = headO;
        }
    }

    private static boolean bare;

    /** Things worn outside the armour slots (backpack, belt, cloak), left out of the body drawn without its things. */
    public static boolean leavesOut(Object layer) {
        if (!bare) return false;
        String name = layer.getClass().getName();
        return name.startsWith("top.theillusivec4.curios.") || name.startsWith("net.p3pp3rf1y.sophisticatedbackpacks.");
    }

    static Portrait portrait(int race, int stage) { return new Portrait(race, stage); }

    // ---- the change from one form to the next
    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.isPaused()) return;
        clock++;
        if (form != null) form.anim.tick(p);
        if (coming != null) {
            if (clock < changeAt) {
                if (next > stage) gather(p);
                return;
            }
            Form f = coming.join();
            coming = null;
            if (f == null) { say(p, "Essa forma não pôde ser lida."); return; }
            boolean up = form != null && next > stage && !plain;
            form = f;
            stage = next;
            changedAt = plain ? clock - 100 : clock;
            say(p, f.name);
            if (up) burst(p);
        } else if (journey && clock - changedAt > STAY) {
            if (stage == INCARNATE) journey = false;
            else go(p, stage + 1, false);
        }
        if (race == 4 && form != null && form.skin == 0 && clock % 40 == 0) sound(p, SoundEvents.WARDEN_HEARTBEAT, 0.8f, 0.7f);
    }

    private static ParticleOptions dust(float size) {
        int c = COLOURS[race];
        return new DustParticleOptions(new Vector3f((c >> 16 & 255) / 255f, (c >> 8 & 255) / 255f, (c & 255) / 255f), size);
    }

    private static ParticleOptions spark() {
        return switch (race) {
            case 0, 1 -> ParticleTypes.FLAME;
            case 2 -> ParticleTypes.HAPPY_VILLAGER;
            case 3 -> ParticleTypes.END_ROD;
            default -> ParticleTypes.REVERSE_PORTAL;
        };
    }

    /** What the race is made of closes in on the body, faster and faster. */
    private static void gather(LocalPlayer p) {
        boolean great = next == INCARNATE;
        int all = great ? GATHER_INCARNATE : GATHER;
        float k = Mth.clamp(1f - (changeAt - clock) / (float) all, 0f, 1f);
        float r = (great ? 4f : 2.2f) * (1f - k * k) + 0.45f, tall = great ? 3.6f : 2.1f;
        for (int i = 0; i < (great ? 10 : 6); i++) {
            double a = clock * (0.18 + 0.3 * k) + i * Math.PI * (great ? 0.2 : 1 / 3.0) * 2;
            double y = p.getY() + Mth.frac(clock * 0.035f + i * 0.37f) * tall;
            p.clientLevel.addParticle(i % 2 == 0 || race == 3 && clock % 3 != 0 ? dust(1.3f) : spark(), p.getX() + Math.cos(a) * r, y, p.getZ() + Math.sin(a) * r, 0, 0.02 + 0.05 * k, 0);
        }
        if (clock % Math.max(3, Math.round(12 - 9 * k)) == 0) sound(p, SoundEvents.WARDEN_HEARTBEAT, 0.9f, 0.7f + 0.6f * k);
    }

    private static void burst(LocalPlayer p) {
        boolean great = stage == INCARNATE;
        var r = p.getRandom();
        for (int i = 0; i < (great ? 160 : 70) / (race == 3 ? 3 : 1); i++) {
            double a = r.nextDouble() * Math.PI * 2, s = (0.12 + 0.2 * r.nextDouble()) * (great ? 1.8 : 1);
            p.clientLevel.addParticle(i % 3 == 0 ? dust(1.8f) : spark(), p.getX(), p.getY() + 0.3 + r.nextDouble() * (great ? 3 : 1.6), p.getZ(),
                    Math.cos(a) * s, (r.nextDouble() - 0.3) * 0.2, Math.sin(a) * s);
        }
        p.clientLevel.addParticle(ParticleTypes.FLASH, p.getX(), p.getY() + (great ? 2 : 1), p.getZ(), 0, 0, 0);
        SoundEvent s = switch (race) {
            case 0 -> SoundEvents.ENDER_DRAGON_GROWL;
            case 1 -> SoundEvents.BLAZE_SHOOT;
            case 2 -> SoundEvents.ROOTED_DIRT_BREAK;
            case 3 -> SoundEvents.AMETHYST_BLOCK_RESONATE;
            default -> SoundEvents.RESPAWN_ANCHOR_CHARGE;
        };
        sound(p, s, great ? 1f : 0.7f, great ? 0.6f : 1f);
        sound(p, SoundEvents.BEACON_ACTIVATE, 0.8f, great ? 0.6f : 1.1f);
    }

    /** 0 to 1 and a little past it before settling. */
    private static float open(float age, float ticks) {
        float x = Mth.clamp((age - changedAt) / ticks, 0f, 1f) - 1f;
        return 1f + 2.4f * x * x * x + 1.4f * x * x;
    }

    /** How much of the race's own light covers the body around the change. */
    private static float flare(float age) {
        float in = coming != null && next > stage ? Mth.clamp(1f - (changeAt - age) / (next == INCARNATE ? GATHER_INCARNATE : GATHER), 0f, 1f) : 0f;
        return Math.max(in * in * 0.9f, Mth.clamp(0.9f - (age - changedAt) / 16f, 0f, 0.9f));
    }

    // ---- reading a form
    private static String text(ByteBuffer b) {
        byte[] s = new byte[b.get() & 255];
        b.get(s);
        return new String(s, StandardCharsets.UTF_8);
    }

    /** The form in a resource written by export_beyond.py, or null. */
    static Form read(String file, String id) {
        try (var in = LineageGallery.class.getResourceAsStream(file)) {
            if (in == null) return null;
            ByteBuffer b = ByteBuffer.wrap(new GZIPInputStream(in).readAllBytes());
            int skin = b.get();
            String name = text(b), kind = text(b);
            int n = b.get();
            List<LineageAnim.Bone> bones = new ArrayList<>(n);
            for (int i = 0; i < n; i++) {
                String bone = text(b);
                int parent = b.get();
                float x = b.getFloat(), y = b.getFloat(), z = b.getFloat();
                String group = text(b);
                org.joml.Matrix3f axes = null;
                if (b.get() != 0) {                                         // written by rows
                    float[] a = new float[9];
                    for (int k = 0; k < 9; k++) a[k] = b.getFloat();
                    axes = new Matrix3f(a[0], a[3], a[6], a[1], a[4], a[7], a[2], a[5], a[8]);
                }
                bones.add(new LineageAnim.Bone(bone, parent, x, y, z, group, axes));
            }
            int count = b.getShort() & 0xffff;
            List<Mesh> out = new ArrayList<>(count);
            for (int i = 0; i < count; i++) {
                int type = b.get(), on = b.get() & 255, extra = b.get(), layer = b.get();
                Matrix4f local = null;
                char axis = 'y';
                float speed = 0, swing = 0;
                Vector3f foot = null;
                if (type != FIRE) {
                    float[] m = new float[12];
                    for (int k = 0; k < 12; k++) m[k] = b.getFloat();
                    local = new Matrix4f(m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, m[3], m[7], m[11], 1);
                    axis = (char) b.get();
                    speed = b.getFloat();
                    swing = b.getFloat();
                } else foot = new Vector3f(b.getFloat(), b.getFloat(), b.getFloat());
                Quads[] frames = new Quads[type == FIRE ? extra : 1];
                for (int f = 0; f < frames.length; f++) frames[f] = quads(b);
                out.add(new Mesh(type, on, extra, layer, local, axis, speed, swing, foot, frames));
            }
            return new Form(name, skin, id, kind, new LineageAnim(id, kind, bones, skin != 0), out);
        } catch (Exception ex) {
            com.mojang.logging.LogUtils.getLogger().warn("Lineage preview {}", file, ex);
            return null;
        }
    }

    private static Quads quads(ByteBuffer b) {
        int n = b.getInt();
        float[] pos = new float[n * 12];
        byte[] face = new byte[n];
        int[] colour = new int[n];
        for (int q = 0; q < n; q++) {
            for (int k = 0; k < 12; k++) pos[q * 12 + k] = b.getShort() / 128f;
            face[q] = b.get();
            colour[q] = (b.get() & 255) << 16 | (b.get() & 255) << 8 | b.get() & 255;
        }
        return new Quads(pos, face, colour);
    }

    // ---- drawing
    /** The incarnations stand in for the whole body; the forms without legs only lose them. */
    private static void before(RenderPlayerEvent.Pre event) {
        Player p = event.getEntity();
        if (!on(p) || p.isInvisible() || p.isSpectator() || p.isSleeping()) return;
        if (form.skin == 2) {
            PlayerModel<AbstractClientPlayer> m = event.getRenderer().getModel();
            m.leftLeg.visible = m.rightLeg.visible = m.leftPants.visible = m.rightPants.visible = false;
        }
        drawing = form.skin != 0 && !event.isCanceled();
        if (form.skin != 0 || event.isCanceled()) return;
        event.setCanceled(true);
        float pt = event.getPartialTick(), age = clock + pt;
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180f - Mth.rotLerp(pt, p.yBodyRotO, p.yBodyRot)));
        float size = open(age, 22f) / 16f;
        pose.scale(size, size, size);
        Matrix4f world = new Matrix4f(pose.last().pose());
        pose.popPose();
        joints = form.anim.joints(age, 1f);
        paint(event.getMultiBufferSource(), chain(new Matrix4f[joints.length], world), world, p, age, event.getPackedLight(),
                LivingEntityRenderer.getOverlayCoords(p, 0f), null, new boolean[PARTS]);
    }

    /** Hands the model back as it was: the game does not undo every number by itself. */
    private static void after(RenderPlayerEvent.Post event) {
        if (!drawing) return;
        drawing = false;
        PlayerModel<AbstractClientPlayer> m = event.getRenderer().getModel();
        for (ModelPart part : new ModelPart[]{m.head, m.hat, m.body, m.jacket, m.rightArm, m.rightSleeve, m.leftArm, m.leftSleeve, m.rightLeg, m.rightPants,
                m.leftLeg, m.leftPants}) part.resetPose();
    }

    /** The bones one after the other; those already known (the wearer's limbs) stay as they are. */
    private static Matrix4f[] chain(Matrix4f[] at, Matrix4f world) {
        List<LineageAnim.Bone> bones = form.anim.bones;
        for (int b = 0; b < at.length; b++) {
            if (at[b] != null || form.skin != 0 && b > 0 && b < PARTS) continue;
            Matrix4f from = bones.get(b).parent() < 0 ? world : at[bones.get(b).parent()];
            if (from != null) at[b] = new Matrix4f(from).mul(joints[b]);
        }
        return at;
    }

    // ---- the wearer's own limbs
    /** Called when the game has just posed the body (mixin.LineagePoseMixin). */
    public static void pose(PlayerModel<?> m, net.minecraft.world.entity.LivingEntity entity) {
        if (!drawing || !(entity instanceof Player p) || !on(p) || form.skin == 0) return;
        float age = clock + Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(true);
        LineageAnim a = form.anim;
        joints = a.joints(age, Math.max(0.02f, open(age, 14f)));
        Matrix4f root = joints[0], body = new Matrix4f(root).mul(joints[1]);
        Quaternionf look = turn(m.head);
        bend(m.head, new Matrix4f(body).mul(joints[2]), look, a.upper);
        bend(m.body, body, new Quaternionf(), a.upper);
        arm(m.rightArm, body, joints[3], TILT, a, !p.getItemInHand(p.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT
                ? net.minecraft.world.InteractionHand.MAIN_HAND : net.minecraft.world.InteractionHand.OFF_HAND).isEmpty());
        arm(m.leftArm, body, joints[4], -TILT, a, !p.getItemInHand(p.getMainArm() == net.minecraft.world.entity.HumanoidArm.LEFT
                ? net.minecraft.world.InteractionHand.MAIN_HAND : net.minecraft.world.InteractionHand.OFF_HAND).isEmpty());
        bend(m.rightLeg, new Matrix4f(root).mul(joints[5]), new Quaternionf(), a.legs);
        bend(m.leftLeg, new Matrix4f(root).mul(joints[6]), new Quaternionf(), a.legs);
        m.hat.copyFrom(m.head);
        m.jacket.copyFrom(m.body);
        m.rightSleeve.copyFrom(m.rightArm);
        m.leftSleeve.copyFrom(m.leftArm);
        m.rightPants.copyFrom(m.rightLeg);
        m.leftPants.copyFrom(m.leftLeg);
    }

    private static Quaternionf turn(ModelPart part) {
        return new Quaternionf().rotationZYX(part.zRot, part.yRot, part.xRot);
    }

    /** The sculptures have x and y the other way round from the game's models: half a turn about z. */
    private static Quaternionf across(Matrix4f m) {
        Quaternionf q = m.getNormalizedRotation(new Quaternionf());
        return q.set(-q.x, -q.y, q.z, q.w);
    }

    private static void arm(ModelPart part, Matrix4f body, Matrix4f joint, float tilt, LineageAnim a, boolean holding) {
        Quaternionf own = across(joint).rotateZ(tilt);
        if (holding) own.rotateX(-0.22f);                                    // what is carried is held a little forward
        Quaternionf turned = turn(part).slerp(own, a.arms);
        bend(part, body, turned, a.upper);
    }

    /** Puts a limb where the bone takes it; weight 0 leaves it as the game had it. */
    private static void bend(ModelPart part, Matrix4f bone, Quaternionf local, float weight) {
        if (weight <= 0f) return;
        var rest = part.getInitialPose();
        Vector3f at = bone.transformPosition(new Vector3f(-rest.x, 24f - rest.y, rest.z));
        Quaternionf to = turn(part).slerp(across(bone).mul(local), weight);
        Vector3f angles = new Matrix3f().set(to).getEulerAnglesZYX(new Vector3f());
        part.x = Mth.lerp(weight, part.x, -at.x);
        part.y = Mth.lerp(weight, part.y, 24f - at.y);
        part.z = Mth.lerp(weight, part.z, at.z);
        part.xRot = angles.x;
        part.yRot = angles.y;
        part.zRot = angles.z;
    }

    private record Placed(Mesh mesh, Matrix4f at) {}

    private static void paint(MultiBufferSource buffers, Matrix4f[] bones, Matrix4f world, Player p, float age,
                              int light, int overlay, ResourceLocation skin, boolean[] armoured) {
        List<Placed> all = new ArrayList<>(form.meshes.size());
        float grown = form.skin == 0 ? 1f : Math.max(0.02f, open(age, 14f));
        float pace = (float) Math.min(1.0, p.getDeltaMovement().horizontalDistance() * 3.5);
        for (Mesh m : form.meshes) {
            Matrix4f at = bones[m.on];
            if (at == null || Math.abs(at.determinant3x3()) < 1e-12f) continue;    // hidden, or shrunk to nothing
            if (m.kind == FIRE) {                                       // the foot follows the bone, the flame climbs
                Vector3f foot = at.transformPosition(new Vector3f(m.foot));
                Matrix4f up = new Matrix4f(world);
                float lean = 0.55f * pace;                               // and trails behind when running
                up.m10(up.m10() + lean * up.m20()).m11(up.m11() + lean * up.m21()).m12(up.m12() + lean * up.m22());
                at = up.setTranslation(foot).scale(grown);
            } else {
                if (form.skin != 0 && m.on > 0 && m.on < PARTS && m.extra != LOOSE
                        && (m.extra == 2 ? !armoured[m.on] : m.extra == 0 && armoured[m.on] && m.layer != SOLID && m.layer != SKIN)) continue;
                at = moved(at, m, age, m.extra == LOOSE && (m.on == 1 || m.on == 2) ? grown : 1f);
            }
            all.add(new Placed(m, at));
        }
        float flare = flare(age);
        int tint = COLOURS[race];
        int lit = flare > 0.35f ? LightTexture.FULL_BRIGHT : light;
        VertexConsumer solid = buffers.getBuffer(SOLID_TYPE);
        for (Placed d : all) {
            Mesh m = d.mesh;
            if (m.kind == FIRE) draw(solid, d.at, frame(m, age), 1f, 0f, 0, LightTexture.FULL_BRIGHT, overlay, false);
            else if (m.layer == HUG || m.layer == SOLID) draw(solid, d.at, m.frames[0], 1f, flare, tint, lit, overlay, false);
        }
        if (skin != null) {
            VertexConsumer cheek = buffers.getBuffer(RenderType.entityCutoutNoCull(skin));
            for (Placed d : all) if (d.mesh.kind != FIRE && d.mesh.layer == SKIN) draw(cheek, d.at, d.mesh.frames[0], 1f, 0f, 0, light, overlay, true);
        }
        VertexConsumer glow = buffers.getBuffer(GLOW_TYPE);
        float beat = 0.88f + 0.12f * Mth.sin(age * 0.11f);
        if (race == 3 && p instanceof AbstractClientPlayer c)                                // the Elf shines more at night, as in RaceLookClient
            beat *= 0.5f + 0.5f * Mth.clamp((1f - c.clientLevel.getSkyDarken(0f)) / 0.8f, 0f, 1f);
        for (Placed d : all) {
            if (d.mesh.kind == FIRE) draw(glow, d.at, frame(d.mesh, age), 0.3f, 0f, 0, LightTexture.FULL_BRIGHT, overlay, false);
            else if (d.mesh.layer == GLOW) draw(glow, d.at, d.mesh.frames[0], beat, flare * 0.5f, tint, LightTexture.FULL_BRIGHT, overlay, false);
        }
    }

    private static Quads frame(Mesh m, float age) {
        return m.frames[(int) (age * 0.6f) % m.frames.length];                // 12 a second, as fire.FPS
    }

    /** A piece that turns, sways or beats about its own centre. */
    private static Matrix4f moved(Matrix4f at, Mesh m, float age, float grown) {
        Matrix4f out = new Matrix4f(at);
        float x = m.local.m30(), y = m.local.m31(), z = m.local.m32();
        out.translate(x, y, z);
        if (m.axis == 'b') {
            float t = Mth.frac(age * m.speed), a = (t - 0.12f) / 0.05f, b = (t - 0.34f) / 0.06f;
            float k = 1f + m.swing * (float) (Math.exp(-a * a) + 0.6 * Math.exp(-b * b));
            out.scale(k, k, 1f);
        } else if (m.speed != 0f) {
            float a = m.swing == 0f ? age * m.speed : m.swing * Mth.sin(age * Math.abs(m.speed)) * Math.signum(m.speed);
            if (m.axis == 'z') out.rotateZ(a); else out.rotateY(a);
        }
        if (grown != 1f) out.scale(grown);
        return out.translate(-x, -y, -z).mul(m.local);
    }

    static void draw(VertexConsumer vc, Matrix4f m, Quads q, float k, float flare, int tint, int light, int overlay, boolean skin) {
        Matrix3f turn = new Matrix3f(m);
        float[] n = new float[18];
        for (int f = 0; f < 6; f++) {
            float s = (f & 1) == 0 ? 1f : -1f;
            Vector3f v = turn.transform(new Vector3f(f < 2 ? s : 0, f / 2 == 1 ? s : 0, f > 3 ? s : 0)).normalize();
            n[f * 3] = v.x; n[f * 3 + 1] = v.y; n[f * 3 + 2] = v.z;
        }
        float a = m.m00(), b = m.m10(), c = m.m20(), d = m.m30(), e = m.m01(), f = m.m11(), g = m.m21(), h = m.m31(),
                i = m.m02(), j = m.m12(), l = m.m22(), o = m.m32();
        float tr = (tint >> 16 & 255) * flare, tg = (tint >> 8 & 255) * flare, tb = (tint & 255) * flare, keep = k * (1f - flare);
        for (int t = 0, at = 0; t < q.face.length; t++) {
            int col = q.colour[t], w = q.face[t] * 3;
            int argb = 0xff000000 | (int) ((col >> 16 & 255) * keep + tr) << 16 | (int) ((col >> 8 & 255) * keep + tg) << 8 | (int) ((col & 255) * keep + tb);
            float u = 0.5f, v = 0.5f;
            if (skin) {                                                  // one texel of the wearer's cheek, as in RaceLookClient
                float cx = q.pos[at] + q.pos[at + 3] + q.pos[at + 6] + q.pos[at + 9];
                u = ((cx > 0 ? 2 : 18) + t % 3 + 0.5f) / 64f;
                v = (12 + t / 3 % 2 + 0.5f) / 64f;
            }
            for (int s = 0; s < 4; s++, at += 3) {
                float x = q.pos[at], y = q.pos[at + 1], z = q.pos[at + 2];
                vc.addVertex(a * x + b * y + c * z + d, e * x + f * y + g * z + h, i * x + j * y + l * z + o, argb, u, v, overlay, light,
                        n[w], n[w + 1], n[w + 2]);
            }
        }
    }

    /** From the model's blocks, y down, to the sculptures' pixels, y up. */
    static Matrix4f sculpted(PoseStack pose) {
        return new Matrix4f(pose.last().pose()).rotateZ(Mth.PI).scale(1 / 16f);
    }

    private static boolean armoured(Player p, EquipmentSlot slot) {
        return p.getItemBySlot(slot).getItem() instanceof ArmorItem;
    }

    private static final class Layer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
        Layer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer p, float limbSwing,
                           float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            if (!on(p) || !drawing || joints == null || form.skin == 0 || p.isInvisible() || p.isSpectator()) return;
            float age = clock + partialTick;
            PlayerModel<AbstractClientPlayer> m = getParentModel();
            boolean slim = p.getSkin().model() == PlayerSkin.Model.SLIM;
            ModelPart[] parts = {null, m.body, m.head, m.rightArm, m.leftArm, m.rightLeg, m.leftLeg};
            float[][] centre = {null, {0, 6, 0}, {0, -4, 0}, {slim ? -0.5f : -1f, 4, 0}, {slim ? 0.5f : 1f, 4, 0}, {0, 6, 0}, {0, 6, 0}};
            Matrix4f[] at = new Matrix4f[joints.length];
            for (int i = 1; i < PARTS; i++) {
                if (!parts[i].visible) continue;
                pose.pushPose();
                parts[i].translateAndRotate(pose);
                pose.translate(centre[i][0] / 16f, centre[i][1] / 16f, centre[i][2] / 16f);
                at[i] = sculpted(pose);
                if (i == 2) at[i].scale(HEAD_SCALE);
                if (slim && (i == 3 || i == 4)) at[i].scale(0.75f, 1f, 1f);
                at[i].mul(REST[i]);
                pose.popPose();
            }
            pose.pushPose();
            pose.translate(0f, 1.5f, 0f);                                 // the feet
            Matrix4f world = sculpted(pose);
            pose.popPose();
            if (form.anim.legs < 0.5f) at[0] = world;                     // the game has the body: what floats around it goes along
            boolean chest = armoured(p, EquipmentSlot.CHEST), legs = armoured(p, EquipmentSlot.LEGS) || armoured(p, EquipmentSlot.FEET);
            paint(buffers, chain(at, world), world, p, age, light, LivingEntityRenderer.getOverlayCoords(p, 0f), p.getSkin().texture(),
                    new boolean[]{false, chest, armoured(p, EquipmentSlot.HEAD), chest, chest, legs, legs});
        }

    }
}
