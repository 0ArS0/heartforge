package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.porting.balance.tier.DragonBreath;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/** Key for the Dracônico fire breath (default G): sends only "pressed" / "released" to the server. */
public final class DragonBreathClient {
    private DragonBreathClient() {}

    public static final KeyMapping KEY = new KeyMapping("key.comamigos_balance.dragon_breath", InputConstants.Type.KEYSYM,
            GLFW.GLFW_KEY_G, "key.categories.comamigos_balance");
    private static boolean wasDown;

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(RegisterKeyMappingsEvent.class, e -> e.register(KEY));
        gameBus.addListener(ClientTickEvent.Post.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.player == null || mc.getConnection() == null) {
                wasDown = false;
                return;
            }
            boolean down = KEY.isDown() && mc.screen == null;
            if (down != wasDown) {
                wasDown = down;
                PacketDistributor.sendToServer(new DragonBreath.Hold(down));
            }
        });
    }
}
