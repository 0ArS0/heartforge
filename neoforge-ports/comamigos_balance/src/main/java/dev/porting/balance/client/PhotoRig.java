package dev.porting.balance.client;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * Test tool, asleep in normal play: it only wakes when the game is started with -Dheartforge.photo=<script file>.
 * Then, from the title screen, it makes a fresh flat creative world, runs the script and closes the game, so that
 * looks can be checked from the saved pictures without anyone at the keyboard. Script lines:
 *   cmd <command without slash>   wait <ticks>   shot <name>   hud on|off   use   break   quit
 */
public final class PhotoRig {
    /** -Dheartforge.photo.land=true: a real world, with its structures, instead of the flat one. */
    private static final boolean LAND = Boolean.getBoolean("heartforge.photo.land");

    private PhotoRig() {}

    private static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
    private static final List<String> STEPS = new ArrayList<>();
    private static String burstLabel;
    private static int burst = 0, burstAll = 0;
    private static int state = 0, wait = 0, next = 0, idle = 0, fpsLeft = 0;
    private static long fpsSum = 0;
    private static int dig;
    private static net.minecraft.client.KeyMapping heldKey;   // step "holdkey": clicks every tick, as a key kept down does
    private static String fpsLabel = "";

    public static void register(IEventBus gameBus, String script) {
        try {
            for (String l : Files.readAllLines(Path.of(script))) if (!l.isBlank() && !l.startsWith("#")) STEPS.add(l.trim());
        } catch (Exception e) {
            LOG.warn("PHOTO script unreadable: {}", e.toString());
            return;
        }
        LOG.info("PHOTO rig awake, {} steps", STEPS.size());
        gameBus.addListener(ClientTickEvent.Post.class, e -> tick());
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        try {
            mc.options.pauseOnLostFocus = false;
            if (state == 0 && mc.player != null) state = 1;      // opened straight into a server (--quickPlayMultiplayer)
            if (state == 0) {
                if (mc.screen instanceof TitleScreen && mc.getOverlay() == null) {
                    if (++idle < 60) return;
                    state = 1; idle = 0;
                    String existing = System.getProperty("heartforge.photo.world");
                    if (existing != null) {         // measure in a copy of a real save instead of the flat test world
                        LOG.info("PHOTO opening the save {}", existing);
                        mc.createWorldOpenFlows().openWorld(existing, () -> mc.setScreen(new TitleScreen()));
                        return;
                    }
                    LOG.info("PHOTO making the world");
                    LevelSettings settings = new LevelSettings("hf_photo", GameType.CREATIVE, false, Difficulty.PEACEFUL, true,
                            new GameRules(), WorldDataConfiguration.DEFAULT);
                    mc.createWorldOpenFlows().createFreshLevel("hf_photo", settings, new WorldOptions(Long.getLong("heartforge.photo.seed", 1234L), LAND, false),
                            ra -> ra.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(LAND ? WorldPresets.NORMAL : WorldPresets.FLAT).value().createWorldDimensions(),
                            mc.screen);
                } else if (mc.screen != null && !(mc.screen instanceof TitleScreen) && mc.getOverlay() == null && ++idle > 200) {
                    LOG.info("PHOTO closing a screen in the way: {}", mc.screen.getClass().getName());
                    mc.setScreen(new TitleScreen());
                    idle = 0;
                }
                return;
            }
            if (state == 1) {
                if (mc.player == null || mc.level == null) return;
                if (mc.screen != null && ++idle > 100) {
                    LOG.info("PHOTO closing an in-world screen: {}", mc.screen.getClass().getName());
                    mc.setScreen(null);
                    idle = 0;
                }
                if (mc.screen == null && ++wait > 100) {
                    state = 2; wait = 0;
                    LOG.info("PHOTO in the world");
                }
                return;
            }
            if (state != 2 || mc.player == null) return;
            if (dig > 0) {            // survival digging: the game itself only does it with the mouse caught by the window
                dig--;
                if (mc.gameMode != null && mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit && hit.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK) mc.gameMode.continueDestroyBlock(hit.getBlockPos(), hit.getDirection());
            }
            if (heldKey != null) { heldKey.setDown(true); net.minecraft.client.KeyMapping.click(heldKey.getKey()); }
            // a minimised window has no picture to save: bring it back before going on
            if (mc.getWindow().getWidth() < 320 || org.lwjgl.glfw.GLFW.glfwGetWindowAttrib(mc.getWindow().getWindow(), org.lwjgl.glfw.GLFW.GLFW_ICONIFIED) != 0) {
                org.lwjgl.glfw.GLFW.glfwRestoreWindow(mc.getWindow().getWindow());
                wait = Math.max(wait, 20);
            }
            if (fpsLeft > 0) {        // frames per second, read once a tick over five seconds
                fpsSum += mc.getFps();
                if (--fpsLeft == 0) LOG.info("PHOTO fps {} = {}", fpsLabel, fpsSum / 100);
                return;
            }
            if (burst > 0) {          // one picture a tick, for what passes too fast
                String as = burstLabel + "_" + String.format(java.util.Locale.ROOT, "%02d", burstAll - burst--);
                Screenshot.grab(mc.gameDirectory, as + ".png", mc.getMainRenderTarget(), c -> LOG.info("PHOTO saved {}", as));
                return;
            }
            if (wait > 0) { wait--; return; }
            if (next >= STEPS.size()) { state = 3; mc.stop(); return; }
            String line = STEPS.get(next++);
            String[] p = line.split(" ", 2);
            String arg = p.length > 1 ? p[1] : "";
            LOG.info("PHOTO step: {}", line);
            switch (p[0]) {
                case "cmd" -> { mc.player.connection.sendCommand(arg); wait = 2; }
                case "mate" -> {                                                 // "mate name angle blocks harm life", "mate off"
                    var server = mc.getSingleplayerServer();
                    var by = mc.player.position();
                    server.execute(() -> { if (arg.equals("off")) PhotoMate.leave(server.overworld()); else PhotoMate.join(server.overworld(), by, arg); });
                    wait = 2;
                }
                case "wait" -> wait = Integer.parseInt(arg);
                case "hud" -> mc.options.hideGui = arg.equals("off");
                case "shot" -> { mc.setScreen(null); Screenshot.grab(mc.gameDirectory, arg + ".png", mc.getMainRenderTarget(), c -> LOG.info("PHOTO saved {}", arg)); wait = 5; }
                case "inv" -> { mc.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player)); wait = 5; }   // opens the inventory
                case "shotgui" -> { Screenshot.grab(mc.gameDirectory, arg + ".png", mc.getMainRenderTarget(), c -> LOG.info("PHOTO saved {}", arg)); wait = 5; }   // picture with whatever screen is open
                case "lineage" -> LOG.info("PHOTO lineage {} result {}",arg,LineageGallery.show(arg));
                case "view" -> mc.options.setCameraType(net.minecraft.client.CameraType.values()[Integer.parseInt(arg)]);   // 0 first person, 1 from behind, 2 from the front
                case "spoil" -> {    // "spoil <texture> <with> [over]": puts another picture in the place of a texture (see TextureWatch)
                    String[] q = arg.split(" ");
                    try { TextureWatch.spoil(net.minecraft.resources.ResourceLocation.parse(q[0]), net.minecraft.resources.ResourceLocation.parse(q[1]), q.length > 2); }
                    catch (Exception e) { LOG.error("PHOTO spoil failed", e); }
                    wait = 5;
                }
                case "swing" -> mc.player.swing(arg.equals("off") ? net.minecraft.world.InteractionHand.OFF_HAND : net.minecraft.world.InteractionHand.MAIN_HAND);
                case "use" -> {      // right click on whatever the crosshair is on, with the held item
                    if (mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit && mc.gameMode != null)
                        LOG.info("PHOTO use -> {}", mc.gameMode.useItemOn(mc.player, net.minecraft.world.InteractionHand.MAIN_HAND, hit));
                    else if (mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult hit && mc.gameMode != null)
                        LOG.info("PHOTO use entity {} -> {}", hit.getEntity().getType(), mc.gameMode.interact(mc.player, hit.getEntity(), net.minecraft.world.InteractionHand.MAIN_HAND));
                    wait = 5;
                }
                case "hold" -> {     // keeps the use button down ("hold on") or lets it go ("hold off"): eating, drawing a bow
                    mc.options.keyUse.setDown(arg.equals("on"));
                    wait = 2;
                }
                case "food" -> { LOG.info("PHOTO food | {} | sat {} | nausea {}", mc.player.getFoodData().getFoodLevel(), mc.player.getFoodData().getSaturationLevel(), mc.player.hasEffect(net.minecraft.world.effect.MobEffects.CONFUSION)); wait = 2; }
                case "break" -> {    // creative: breaks the block under the crosshair at once
                    if (mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit && mc.gameMode != null)
                        LOG.info("PHOTO break -> {}", mc.gameMode.startDestroyBlock(hit.getBlockPos(), hit.getDirection()));
                    wait = 5;
                }
                case "dig" -> dig = Integer.parseInt(arg);   // digs what is under the crosshair for this many ticks, by hand or with the held tool
                case "tip" -> {      // the tooltip of the held item, line by line, into the log
                    for (net.minecraft.network.chat.Component c : net.minecraft.client.gui.screens.Screen.getTooltipFromItem(mc, mc.player.getMainHandItem()))
                        LOG.info("PHOTO tip | {}", c.getString());
                    wait = 2;
                }
                case "fps" -> { fpsLabel = arg; fpsSum = 0; fpsLeft = 100; }
                case "burst" -> { String[] b = arg.split(" "); burstLabel = b[0]; burst = burstAll = Integer.parseInt(b[1]); }   // "burst name 20"
                case "shaders" -> {
                    Object api = Class.forName("net.irisshaders.iris.api.v0.IrisApi").getMethod("getInstance").invoke(null);
                    Object cfg = api.getClass().getMethod("getConfig").invoke(api);
                    Class.forName("net.irisshaders.iris.api.v0.IrisApiConfig").getMethod("setShadersEnabledAndApply", boolean.class).invoke(cfg, arg.equals("on"));
                    wait = 200;
                }
                case "clickchat" -> {   // opens the chat and clicks the text of the Nth line from the bottom (0 = newest)
                    mc.setScreen(new net.minecraft.client.gui.screens.ChatScreen(""));
                    double mx = 40, my = mc.getWindow().getGuiScaledHeight() - 40 - 9 * Integer.parseInt(arg) - 4;
                    net.minecraft.network.chat.Style st = mc.gui.getChat().getClickedComponentStyleAt(mx, my);
                    LOG.info("PHOTO clickchat at {},{} -> {}", mx, my, st == null ? "nothing" : String.valueOf(st.getClickEvent()));
                    if (st != null) LOG.info("PHOTO clickchat handled {}", mc.screen.handleComponentClicked(st));
                    wait = 10;
                }
                case "stroll" -> { mc.options.keyUp.setDown(arg.equals("on")); wait = 2; }   // walks, without running
                case "fly" -> { mc.player.getAbilities().flying = arg.equals("on"); mc.player.onUpdateAbilities(); wait = 2; }   // creative flight
                case "sneak" -> { mc.options.keyShift.setDown(arg.equals("on")); wait = 4; }
                case "walk" -> { mc.options.keyUp.setDown(arg.equals("on")); mc.options.keySprint.setDown(arg.equals("on")); wait = 2; }   // runs straight ahead
                case "satchelswap" -> { net.neoforged.neoforge.network.PacketDistributor.sendToServer(new dev.porting.balance.tier.SatchelBar.Swap()); wait = 5; }
                case "button" -> {   // presses the first button of the open screen whose text or class name contains the argument
                    boolean found = false;
                    if (mc.screen != null) for (var w : mc.screen.children()) {
                        if (!(w instanceof net.minecraft.client.gui.components.AbstractButton b)) continue;
                        String name = b.getMessage().getString() + " " + b.getClass().getSimpleName();
                        if (!name.toLowerCase(java.util.Locale.ROOT).contains(arg.toLowerCase(java.util.Locale.ROOT))) continue;
                        b.onPress(); found = true; LOG.info("PHOTO button pressed: {}", name); break;
                    }
                    if (!found) LOG.info("PHOTO button not found: {} (screen {})", arg, mc.screen == null ? "none" : mc.screen.getClass().getSimpleName());
                    wait = 5;
                }
                case "armor" -> { LOG.info("PHOTO armor (client) {} | {}", arg, mc.player.getInventory().armor); wait = 2; }   // what this client thinks is worn
                case "signature" -> net.neoforged.neoforge.network.PacketDistributor.sendToServer(
                        arg.startsWith("warm") ? new dev.porting.balance.tier.DragonBreath.Warmth(arg.endsWith("on"))
                                : new dev.porting.balance.tier.DragonBreath.Hold(arg.equals("on")));
                case "holdkey" -> {  // keeps a key binding down until "holdkey off"
                    if (heldKey != null) heldKey.setDown(false);
                    heldKey = null;
                    for (net.minecraft.client.KeyMapping km : mc.options.keyMappings) if (km.getName().equals(arg)) heldKey = km;
                    if (heldKey != null) heldKey.setKeyModifierAndCode(net.neoforged.neoforge.client.settings.KeyModifier.NONE, heldKey.getKey());   // nobody holds Alt here
                    LOG.info("PHOTO holdkey {} -> {}; commands sent by keys so far: {}", arg, heldKey != null, CommandKey.sent);
                }
                case "key", "tap" -> {      // presses a key binding once, by its name (e.g. key.hoofprint.open); tap = with no wait after it
                    boolean found = false;
                    for (net.minecraft.client.KeyMapping km : mc.options.keyMappings) {
                        if (km.getName().equals(arg)) { net.minecraft.client.KeyMapping.click(km.getKey()); found = true; }
                    }
                    LOG.info("PHOTO key {} -> {}", arg, found ? "pressed" : "no such key binding");
                    wait = p[0].equals("tap") ? 0 : 5;
                }
                case "scroll" -> {   // turns the wheel over the middle of the open screen: positive = in, negative = out
                    if (mc.screen != null) LOG.info("PHOTO scroll {} on {} -> {}", arg, mc.screen.getClass().getSimpleName(),
                            mc.screen.mouseScrolled(mc.screen.width / 2.0, mc.screen.height / 2.0, 0, Double.parseDouble(arg)));
                    else LOG.info("PHOTO scroll: no screen open");
                    wait = 3;
                }
                case "click" -> {    // clicks the open screen at a part of its width and height ("click 0.5 0.9"); then the pointer stays there
                    String[] at = arg.split(" ");
                    if (mc.screen != null) {
                        double cx = Double.parseDouble(at[0]) * mc.screen.width, cy = Double.parseDouble(at[1]) * mc.screen.height;
                        LOG.info("PHOTO click {} on {} -> {}", arg, mc.screen.getClass().getSimpleName(), mc.screen.mouseClicked(cx, cy, 0));
                        if (mc.screen != null) mc.screen.mouseReleased(cx, cy, 0);
                    }
                    wait = 5;
                }
                case "close" -> { if (mc.screen != null) mc.screen.onClose(); wait = 5; }   // closes the open screen, as Esc does
                case "drag" -> {     // presses at one point of the open screen, pulls to another and lets go ("drag x1 y1 x2 y2", parts of the screen), as the mouse does
                    String[] at = arg.split(" ");
                    net.minecraft.client.gui.screens.Screen s = mc.screen;
                    if (s != null) {
                        double ax = Double.parseDouble(at[0]) * s.width, ay = Double.parseDouble(at[1]) * s.height, bx = Double.parseDouble(at[2]) * s.width, by = Double.parseDouble(at[3]) * s.height;
                        if (!net.neoforged.neoforge.client.ClientHooks.onScreenMouseClickedPre(s, ax, ay, 0)) s.mouseClicked(ax, ay, 0);
                        for (int i = 1; i <= 10; i++) {
                            double x = ax + (bx - ax) * i / 10, y = ay + (by - ay) * i / 10;
                            if (!net.neoforged.neoforge.client.ClientHooks.onScreenMouseDragPre(s, x, y, 0, (bx - ax) / 10, (by - ay) / 10)) s.mouseDragged(x, y, 0, (bx - ax) / 10, (by - ay) / 10);
                        }
                        if (!net.neoforged.neoforge.client.ClientHooks.onScreenMouseReleasedPre(s, bx, by, 0)) s.mouseReleased(bx, by, 0);
                        LOG.info("PHOTO drag {} on {}", arg, s.getClass().getSimpleName());
                    } else LOG.info("PHOTO drag: no screen open");
                    wait = 5;
                }
                case "type" -> { if (mc.screen != null) for (char c : arg.toCharArray()) mc.screen.charTyped(c, 0); wait = 3; }   // writes on the open screen
                case "stay" -> { state = 3; LOG.info("PHOTO stay: script over, game left open"); }   // ends the script without closing the game
                case "join" -> {     // leaves the solo world and enters a server without closing the game ("join 127.0.0.1:25599")
                    if (mc.level != null) mc.level.disconnect();
                    mc.disconnect(new TitleScreen());
                    net.minecraft.client.gui.screens.ConnectScreen.startConnecting(new TitleScreen(), mc,
                            net.minecraft.client.multiplayer.resolver.ServerAddress.parseString(arg),
                            new net.minecraft.client.multiplayer.ServerData("teste", arg, net.minecraft.client.multiplayer.ServerData.Type.OTHER), false, null);
                    state = 1; wait = 0; idle = 0;
                }
                case "quit" -> { state = 3; mc.stop(); }
                default -> LOG.warn("PHOTO unknown step {}", line);
            }
        } catch (Throwable t) {
            LOG.error("PHOTO rig failed", t);
            state = 3;
            mc.stop();
        }
    }
}
