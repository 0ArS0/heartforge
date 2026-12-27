package dev.porting.balance.mixin;

import dev.porting.balance.client.CullingShapes;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.spongepowered.asm.mixin.Dynamic;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * MoreCulling works out the shape of every state of every block at each start and resource reload (30 s on one thread, and
 * every model read again), even with the option that uses them turned off. Here each state works out its own the first time
 * it is asked for: the same shapes, only later. Chunks are built on several threads, hence the lock.
 */
@Mixin(value = BlockBehaviour.BlockStateBase.class, priority = 1500)
public abstract class MoreCullingShapesLaterMixin {
    @Unique private static final Object hf$shapes = new Object();
    @Unique private static final ThreadLocal<Boolean> hf$working = new ThreadLocal<>();
    @Unique private volatile boolean hf$owed;

    @Dynamic("added by MoreCulling")
    @Inject(method = "moreculling$initShapeCache()V", at = @At("HEAD"), cancellable = true, require = 0, remap = false)
    private void hf$later(CallbackInfo ci) {
        if (hf$working.get() != null || !CullingShapes.known()) return;
        hf$owed = true;
        ci.cancel();
    }

    @Dynamic("added by MoreCulling")
    @Inject(method = "moreculling$getFaceCullingShape(Lnet/minecraft/core/Direction;)Lnet/minecraft/world/phys/shapes/VoxelShape;", at = @At("HEAD"), require = 0, remap = false)
    private void hf$now(Direction face, CallbackInfoReturnable<VoxelShape> cir) {
        if (!hf$owed) return;
        synchronized (hf$shapes) {
            if (!hf$owed) return;
            hf$working.set(true);
            try {
                CullingShapes.work((BlockBehaviour.BlockStateBase) (Object) this);
            } finally {
                hf$working.remove();
                hf$owed = false;
            }
        }
    }
}
