package dev.porting.balance.mixin;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The building wand looks into every item carried for a Botania block provider through a class that the Botania of
 * this pack no longer has, and that took the whole server down on the first use of a wand (2026-11-20).
 * That lookup is switched off: the wand simply does not draw blocks from Botania rods.
 */
@Pseudo
@Mixin(targets = "dev.polaris_light.constructionwand.containers.handlers.HandlerBotania", remap = false)
public abstract class WandBotaniaMixin {
    @Inject(method = "matches", at = @At("HEAD"), cancellable = true, remap = false)
    private void hf$noBotaniaLookup(Player player, ItemStack target, ItemStack current, CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(false);
    }
}
