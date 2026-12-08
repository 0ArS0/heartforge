package dev.porting.balance.mixin;

import dev.porting.balance.client.Arrow3D;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Client: arrows drawn by a plain ArrowRenderer get the 3D arrow renderer instead (see {@link Arrow3D}). */
@Mixin(EntityRenderDispatcher.class)
public abstract class EntityRenderDispatcherArrowMixin {
    @SuppressWarnings({"unchecked", "rawtypes"})
    @Inject(method = "getRenderer", at = @At("RETURN"), cancellable = true)
    private <T extends Entity> void heartforge$arrow3d(T entity, CallbackInfoReturnable<EntityRenderer<? super T>> cir) {
        EntityRenderer<?> r = cir.getReturnValue();
        EntityRenderer<?> w = Arrow3D.wrap(r);
        if (w != r) cir.setReturnValue((EntityRenderer) w);
    }
}
