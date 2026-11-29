package dev.porting.balance.mixin;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Voxy World Gen V2 (server side) greets every player who joins with its own packet, without asking whether that
 * player's game knows the packet. NeoForge refuses to send it to a client without the mod and the join fails
 * ("Invalid player data"). The friends' pack doesn't carry that mod (only the server needs it), so: no greeting for
 * a client that can't read it. Players who do have the mod are greeted as before.
 */
@Pseudo
@Mixin(targets = "com.ethan.voxyworldgenv2.network.NetworkHandler", remap = false)
public abstract class VoxyGenHandshakeMixin {
    private static final ResourceLocation HF_HANDSHAKE = ResourceLocation.fromNamespaceAndPath("voxyworldgenv2", "handshake");

    @Inject(method = "sendHandshake", at = @At("HEAD"), cancellable = true)
    private static void hf$onlyIfUnderstood(ServerPlayer player, CallbackInfo ci) {
        if (player.connection == null || !player.connection.hasChannel(HF_HANDSHAKE)) ci.cancel();
    }
}
