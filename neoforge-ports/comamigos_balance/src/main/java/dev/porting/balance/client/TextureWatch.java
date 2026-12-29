package dev.porting.balance.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.logging.LogUtils;
import java.io.DataInputStream;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.client.renderer.texture.SimpleTexture;
import net.minecraft.client.renderer.texture.TextureManager;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import org.lwjgl.opengl.GL11;
import org.slf4j.Logger;

/**
 * A creature painted with somebody else's picture (a dragon wearing a 16x16 gold item, 28/12/2026): the graphics card holds
 * another image under the number the creature's texture was given. Twice a second one creature in view has its texture
 * measured on the card against its own file; if the sizes differ, the right picture is loaded again under a new number, and
 * the log says which image had taken the place (small ones are also saved in debug/).
 */
public final class TextureWatch {
    private static final Logger LOG = LogUtils.getLogger();
    private static final long EVERY = 500, AGAIN = 5000;       // ms: between two checks, and for the same texture
    private static final int HEALS = 20;                       // of one texture in a session: beyond that something undoes it at once
    private static final int[] UNKNOWN = {0, 0};

    private static final Map<ResourceLocation, int[]> SIZES = new HashMap<>();
    private static final Map<ResourceLocation, Long> SEEN = new HashMap<>();
    private static final Map<ResourceLocation, Integer> HEALED = new HashMap<>();
    private static Field id, byPath;
    private static long next;
    private static boolean off;

    private TextureWatch() {}

    public static void register(IEventBus modBus, IEventBus bus) {
        try {
            id = AbstractTexture.class.getDeclaredField("id");
            id.setAccessible(true);
            byPath = TextureManager.class.getDeclaredField("byPath");
            byPath.setAccessible(true);
        } catch (ReflectiveOperationException | RuntimeException e) {
            LOG.warn("Texture watch is off: {}", e.toString());
            return;
        }
        modBus.addListener(RegisterClientReloadListenersEvent.class, e -> e.registerReloadListener(
                (net.minecraft.server.packs.resources.ResourceManagerReloadListener) m -> {
                    SIZES.clear();
                    SEEN.clear();
                }));
        bus.addListener(RenderLivingEvent.Pre.class, TextureWatch::look);
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void look(RenderLivingEvent.Pre e) {
        long now = Util.getMillis();
        if (off || now < next || !RenderSystem.isOnRenderThread()) return;
        try {
            ResourceLocation at = e.getRenderer().getTextureLocation(e.getEntity());
            if (at == null || now < SEEN.getOrDefault(at, 0L)) return;
            next = now + EVERY;
            SEEN.put(at, now + AGAIN);
            check(at);
        } catch (Throwable t) {                                // a guard never costs the game itself
            off = true;
            LOG.warn("Texture watch is off: {}", t.toString());
        }
    }

    private static void check(ResourceLocation at) throws Exception {
        Minecraft mc = Minecraft.getInstance();
        Map<ResourceLocation, AbstractTexture> all = all();
        AbstractTexture texture = all.get(at);
        if (texture == null || texture.getClass() != SimpleTexture.class) return;     // skins and moving pictures have sizes of their own
        int number = id.getInt(texture);
        int[] own = SIZES.computeIfAbsent(at, TextureWatch::sizeOfFile);
        if (number < 0 || own == UNKNOWN) return;
        int[] card = sizeOnCard(number);
        if (card[0] == own[0] && card[1] == own[1]) return;

        int times = HEALED.merge(at, 1, Integer::sum);
        if (times > HEALS) return;
        List<String> others = new ArrayList<>();
        all.forEach((k, v) -> {
            try {
                if (v != texture && id.getInt(v) == number) others.add(k + " (" + v.getClass().getSimpleName() + ")");
            } catch (IllegalAccessException ignored) { }
        });
        LOG.warn("Texture {} (number {}) is {}x{} on the card and {}x{} in its file; {}; loading it again (time {})", at, number, card[0], card[1],
                own[0], own[1], others.isEmpty() ? "no other known texture has this number" : "the number is also of " + others, times);
        if (times == 1) keep(mc, at, number, card);
        // the number is left alone, not freed: by now it may be somebody else's
        id.setInt(texture, AbstractTexture.NOT_ASSIGNED);
        texture.load(mc.getResourceManager());
    }

    @SuppressWarnings("unchecked")
    static Map<ResourceLocation, AbstractTexture> all() throws IllegalAccessException {
        return (Map<ResourceLocation, AbstractTexture>) byPath.get(Minecraft.getInstance().getTextureManager());
    }

    /** Width and height written at the start of the file, without reading the picture. */
    private static int[] sizeOfFile(ResourceLocation at) {
        try (DataInputStream in = new DataInputStream(Minecraft.getInstance().getResourceManager().open(at))) {
            if (in.readLong() != 0x89504E470D0A1A0AL) return UNKNOWN;
            in.readLong();
            return new int[] {in.readInt(), in.readInt()};
        } catch (Exception e) {
            return UNKNOWN;
        }
    }

    /** Asked of the card itself: the game's own notes on what is bound may be the very thing that is wrong. */
    private static int[] sizeOnCard(int number) {
        int before = GL11.glGetInteger(GL11.GL_TEXTURE_BINDING_2D);
        if (!GL11.glIsTexture(number)) return new int[] {0, 0};
        GL11.glBindTexture(GL11.GL_TEXTURE_2D, number);
        int[] size = {GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_WIDTH), GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_HEIGHT)};
        GL11.glBindTexture(GL11.GL_TEXTURE_2D, before);
        return size;
    }

    /** Saves the intruder, so that it can be recognised. */
    private static void keep(Minecraft mc, ResourceLocation at, int number, int[] size) {
        if (size[0] < 1 || size[1] < 1 || size[0] > 512 || size[1] > 512) return;
        int before = GL11.glGetInteger(GL11.GL_TEXTURE_BINDING_2D);
        try (NativeImage img = new NativeImage(size[0], size[1], false)) {
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, number);
            img.downloadTexture(0, false);
            Path into = mc.gameDirectory.toPath().resolve("debug");
            Files.createDirectories(into);
            img.writeToFile(into.resolve("heartforge-textura-" + at.toString().replaceAll("[^a-z0-9_.-]", "_")));
        } catch (Exception e) {
            LOG.warn("The image in place of {} was not saved: {}", at, e.toString());
        } finally {
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, before);
        }
    }

    /** For the test client: puts a small picture in the place of a texture, by its number being reused or by being written over. */
    static void spoil(ResourceLocation at, ResourceLocation with, boolean over) throws Exception {
        AbstractTexture victim = all().get(at);
        if (victim == null) throw new IllegalStateException(at + " is not loaded");
        int number = id.getInt(victim);
        if (!over) GL11.glDeleteTextures(number);
        try (NativeImage img = NativeImage.read(Minecraft.getInstance().getResourceManager().open(with))) {
            int fresh = over ? number : GL11.glGenTextures();
            com.mojang.blaze3d.platform.TextureUtil.prepareImage(fresh, img.getWidth(), img.getHeight());
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, fresh);
            img.upload(0, 0, 0, false);
            LOG.info("PHOTO spoil {}: number {} now holds {} ({})", at, number, with, fresh);
        }
        next = Util.getMillis() + 3000;                        // time for the picture of the damage
        SEEN.remove(at);
    }
}
