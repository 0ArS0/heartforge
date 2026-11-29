package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import dev.porting.balance.tier.AreaBreak;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * The building tool's area break walks its blocks one by one and skips the ones that are already air. Each block is
 * first charged to the player ({@link AreaBreak#pay}); one that could not be paid for is skipped the same way.
 */
@Pseudo
@Mixin(targets = "neoforge.nl.requios.effortlessbuilding.network.PacketHandler", remap = false)
public abstract class AreaBreakMixin {
    @Inject(method = "handleBreakBuildMode", at = @At("HEAD"), require = 1)
    private static void hf$begin(CallbackInfo ci) {
        AreaBreak.begin();
    }

    @Redirect(method = "handleBreakBuildMode", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/block/state/BlockState;isAir()Z"), require = 1)
    private static boolean hf$pay(BlockState state, @Local(argsOnly = true) ServerPlayer player, @Local net.minecraft.core.BlockPos pos) {
        return state.isAir() || !AreaBreak.pay(player, state, pos);
    }
}
