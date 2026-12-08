package dev.porting.balance.mixin;

import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Client: one entity model at a time is built during the long load; redraw the loading bar between them. */
@Mixin(EntityModelSet.class)
public abstract class LoadingPumpEntityModelsMixin {
    @Inject(method = "bakeLayer", at = @At("HEAD"), require = 0)
    private void hf$pump(ModelLayerLocation layer, CallbackInfoReturnable<ModelPart> cir) {
        dev.porting.balance.client.LoadingPump.tick();
    }
}
