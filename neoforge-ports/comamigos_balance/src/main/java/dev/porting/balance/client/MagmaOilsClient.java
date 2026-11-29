package dev.porting.balance.client;

import dev.porting.balance.tier.FiendSync;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.material.FogType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderBlockScreenEffectEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

/**
 * Demônio: "Óleos de Magma" (comamigos_balance:fiend_magma_oils, every tier), client side only. With the camera inside
 * lava the fog is pushed out to water-like distances and tinted a dim orange-red, so the fiend sees through lava as if it
 * were water; the burning screen overlay is hidden (he is fire-immune anyway). The lava surface seen from outside stays
 * opaque (block rendering is untouched). The server tells the client the power through FiendSync.
 */
public final class MagmaOilsClient {
    private MagmaOilsClient() {}

    static final float NEAR = -8f, FAR = 96f;                       // vanilla water fog with full water vision
    static final float RED = 0.42f, GREEN = 0.12f, BLUE = 0.03f;    // still reads as lava, much clearer
    private static boolean wasInLava;

    public static void register(IEventBus bus) {
        bus.addListener(ViewportEvent.RenderFog.class, e -> {
            if (e.getType() != FogType.LAVA || !active(e.getCamera())) return;
            e.setNearPlaneDistance(NEAR);
            e.setFarPlaneDistance(Math.min(FAR, Minecraft.getInstance().gameRenderer.getRenderDistance()));
            e.setCanceled(true);                                    // a cancelled RenderFog applies the new planes
        });
        bus.addListener(ViewportEvent.ComputeFogColor.class, e -> {
            if (e.getCamera().getFluidInCamera() != FogType.LAVA || !active(e.getCamera())) return;
            e.setRed(RED);
            e.setGreen(GREEN);
            e.setBlue(BLUE);
        });
        bus.addListener(RenderBlockScreenEffectEvent.class, e -> {
            if (e.getOverlayType() == RenderBlockScreenEffectEvent.OverlayType.FIRE
                    && e.getPlayer() == Minecraft.getInstance().player && FiendSync.clientHas(FiendSync.MAGMA)) e.setCanceled(true);
        });
        bus.addListener(ClientTickEvent.Post.class, e -> {
            Minecraft mc = Minecraft.getInstance();
            boolean in = mc.player != null && FiendSync.clientHas(FiendSync.MAGMA)
                    && mc.gameRenderer.getMainCamera().getFluidInCamera() == FogType.LAVA;
            if (in && !wasInLava) {
                mc.player.displayClientMessage(Component.translatable("comamigos_balance.magma_oils.clear").withStyle(ChatFormatting.GOLD), true);
            }
            wasInLava = in;
        });
        bus.addListener(ClientPlayerNetworkEvent.LoggingOut.class, e -> FiendSync.clientBits = 0);
    }

    private static boolean active(Camera cam) {
        return FiendSync.clientHas(FiendSync.MAGMA) && cam.getEntity() == Minecraft.getInstance().player;
    }
}
