package dev.porting.balance.mixin;

import dev.porting.balance.tier.HunterMark;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Client: creatures under the elf's Marca do Caçador get the glowing outline (seen through walls) on this client only.
 * The real Glowing effect is never applied, so other players and the server see nothing.
 */
@Mixin(Minecraft.class)
public abstract class HunterMarkGlowMixin {
    @Inject(method = "shouldEntityAppearGlowing", at = @At("HEAD"), cancellable = true)
    private void heartforge$hunterMark(Entity entity, CallbackInfoReturnable<Boolean> cir) {
        if (HunterMark.clientMarked(entity.getId())) cir.setReturnValue(true);
    }
}
