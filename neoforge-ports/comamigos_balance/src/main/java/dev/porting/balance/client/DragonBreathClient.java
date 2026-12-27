package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.porting.balance.tier.DragonBreath;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/** Key for the Dracônico fire breath (default G): sends only "pressed" / "released" to the server. */
public final class DragonBreathClient {
    private DragonBreathClient() {}

    public static final KeyMapping KEY = new KeyMapping("key.comamigos_balance.dragon_breath", InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_G, "key.categories.comamigos_balance");
    private static boolean wasDown;
    private static final KeyMapping ROAR = new KeyMapping("key.comamigos_balance.dragon_roar", InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_X, "key.categories.comamigos_balance");
    private static final KeyMapping HEAT = new KeyMapping("key.comamigos_balance.dragon_warm", KeyConflictContext.IN_GAME, KeyModifier.ALT, InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_G, "key.categories.comamigos_balance");

    private static final CommandKey roar = new CommandKey();
    private static boolean warming, letGo;
    private static long tick;

    /** Takes every click waiting on the key; a held key leaves several. */
    private static boolean clicked(KeyMapping key) {
        boolean any = false;
        while (key.consumeClick()) any = true;
        return any;
    }

    static String roarKey() { return shown(ROAR); }

    static String heatKey() { return shown(HEAT); }

    private static String shown(KeyMapping key) { return key.isUnbound() ? "[sem tecla]" : "[" + key.getTranslatedKeyMessage().getString() + "]"; }

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(RegisterKeyMappingsEvent.class, e -> { e.register(KEY); e.register(ROAR); e.register(HEAT); });
        LivingEmbers.register(gameBus);
        gameBus.addListener(ClientTickEvent.Post.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.player == null || mc.getConnection() == null) {
                wasDown = warming = letGo = false;
                return;
            }
            tick++;
            if (roar.fires(clicked(ROAR) && mc.screen == null && !mc.player.isPassenger(), ROAR.isDown(), tick)) mc.player.connection.sendCommand("heartforge rugido");
            clicked(HEAT);
            boolean warm = HEAT.isDown() && mc.screen == null;
            if (warm != warming) {
                warming = warm;
                PacketDistributor.sendToServer(new DragonBreath.Warmth(warm));
                letGo = true;
            }
            if (letGo && !warm && !KEY.isDown()) letGo = false;   // Alt let go first: the key still held must not start the great breath
            boolean down = KEY.isDown() && mc.screen == null && !letGo
                    && !(HEAT.getKey().equals(KEY.getKey()) && HEAT.getKeyModifier() != KeyModifier.NONE && HEAT.getKeyModifier().isActive(KeyConflictContext.IN_GAME));   // same key, with Alt: the short breath
            if (down != wasDown) {
                wasDown = down;
                PacketDistributor.sendToServer(new DragonBreath.Hold(down));
            }
        });
    }
}
