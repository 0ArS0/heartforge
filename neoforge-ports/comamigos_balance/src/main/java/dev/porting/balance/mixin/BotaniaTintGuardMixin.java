package dev.porting.balance.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Botania's colour for its dyed suffuser reads a "color" state without checking the block has one. The far-terrain
 * renderer asks every colour provider about every block it meets (a Cataclysm stone pillar, say) and the game went
 * down with "Cannot get property color". A block without that state simply has no tint.
 */
@Pseudo
@Mixin(targets = "velrondevs.botania.module.botaniaextras.client.BotaniaExtrasClient", remap = false)
public abstract class BotaniaTintGuardMixin {
    @Inject(method = "lambda$blockColors$2", at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$onlyWithColour(BlockState state, BlockAndTintGetter level, BlockPos pos, int tint, CallbackInfoReturnable<Integer> cir) {
        for (var p : state.getProperties()) {
            if (p.getName().equals("color")) return;
        }
        cir.setReturnValue(-1);
    }
}
