package dev.porting.balance.mixin;

import java.util.Map;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Foundation (inside WilderNature) goes through every model of the game and asks for the model before asking whether the
 * block is one of its few mimic blocks. With ModernFix a model is only read when asked for, so that one question read all
 * of them, on a single thread: 55 s of the start. Here the model is asked for only once the block is known to be one.
 */
@Pseudo
@Mixin(targets = "net.satisfy.foundation.neoforge.client.mimic.NeoForgeMimicModel", remap = false)
public abstract class FoundationMimicSpeedMixin {
    /** Only compared with null; whether there is a model at all is looked at below, for the blocks that matter. */
    @Redirect(method = "wrap", at = @At(value = "INVOKE", target = "Ljava/util/Map$Entry;getValue()Ljava/lang/Object;", ordinal = 0), require = 0, remap = false)
    private static Object hf$askLater(Map.Entry<?, ?> entry) {
        return entry;
    }

    @Redirect(method = "wrap", at = @At(value = "INVOKE", target = "Ljava/util/Map$Entry;setValue(Ljava/lang/Object;)Ljava/lang/Object;"), require = 0, remap = false)
    private static Object hf$onlyWhereThereIsAModel(Map.Entry<Object, Object> entry, Object wrapped) {
        return entry.getValue() == null ? null : entry.setValue(wrapped);
    }
}
