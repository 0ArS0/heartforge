package dev.porting.balance.client;

import com.cyberday1.neoorigins.client.ClientNightVisionState;
import com.cyberday1.neoorigins.client.NeoOriginsKeybindings;
import com.cyberday1.neoorigins.network.payload.ToggleNightVisionPayload;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Racial night vision no longer flips instantly: the eyes take a moment to adjust (ADJUST ticks) before the toggle
 * reaches the server, and after a change they need a short rest (REST ticks) before they can change again.
 * NeoOrigins reads its toggle key in PlayerTickEvent.Pre; we drain the key earlier (ClientTickEvent.Pre) and send the
 * same toggle packet ourselves once the eyes have adjusted.
 */
public final class NightEyesClient {
    private NightEyesClient() {}

    static final int ADJUST = 30, REST = 160;
    private static int pending = -1, rest = 0;

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.HIGHEST, ClientTickEvent.Pre.class, e -> tick());
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        boolean pressed = false;
        while (NeoOriginsKeybindings.TOGGLE_NIGHT_VISION.consumeClick()) pressed = true;
        if (mc.player == null) {
            pending = -1;
            rest = 0;
            return;
        }
        if (rest > 0) rest--;
        if (pending > 0 && --pending == 0) {
            PacketDistributor.sendToServer(new ToggleNightVisionPayload());
            pending = -1;
            rest = REST;
        }
        if (!pressed || pending > 0) return;
        if (rest > 0) {
            mc.player.displayClientMessage(Component.literal("Seus olhos ainda ardem da última mudança.")
                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC), true);
            return;
        }
        pending = ADJUST;
        boolean on = ClientNightVisionState.isEnabled();
        mc.player.displayClientMessage(Component.literal(on ? "Você deixa a escuridão voltar aos seus olhos..."
                : "Seus olhos se ajustam lentamente à escuridão...").withStyle(ChatFormatting.DARK_AQUA, ChatFormatting.ITALIC), true);
    }
}
