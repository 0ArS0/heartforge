package dev.porting.balance.mixin;

import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Easy Building reads the player's eyes every client tick without checking that there is a player: leaving a world
 * (a server restart, a kick, a lost connection) with its mode on crashed the game. No player or world: skip the tick.
 */
@Pseudo
@Mixin(targets = "marum.easybuilding.EasyBuildingClient", remap = false)
public abstract class EasyBuildingTickMixin {
    @Inject(method = "onClientTick", at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$needsPlayer(CallbackInfo ci) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) ci.cancel();
    }
}
