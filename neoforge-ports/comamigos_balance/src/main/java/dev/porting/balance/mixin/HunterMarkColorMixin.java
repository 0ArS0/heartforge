package dev.porting.balance.mixin;

import dev.porting.balance.client.HunterMarkClient;
import dev.porting.balance.tier.HunterMark;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Client: the Marca do Caçador outline is leaf green instead of white. Only for client-side entities (the integrated
 * server shares this JVM; its entities keep their normal team colour).
 */
@Mixin(Entity.class)
public abstract class HunterMarkColorMixin {
    @Inject(method = "getTeamColor", at = @At("HEAD"), cancellable = true)
    private void heartforge$hunterMarkColor(CallbackInfoReturnable<Integer> cir) {
        Entity self = (Entity) (Object) this;
        if (self.level().isClientSide() && HunterMark.clientMarked(self.getId())) cir.setReturnValue(HunterMarkClient.GLOW_COLOR);
    }
}
