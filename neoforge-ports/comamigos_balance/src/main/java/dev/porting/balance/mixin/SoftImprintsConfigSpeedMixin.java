package dev.porting.balance.mixin;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Soft Imprints reads its options from the file's text at every use. For the ones that are a choice from a list it looks for a
 * method that doesn't exist, throws, and only then reads the name: thousands of thrown errors a second for nothing. The same
 * text always gives the same choice, so the answer is kept.
 */
@Pseudo
@Mixin(targets = "com.nine.softimprints.config.ConfigValue", remap = false)
public abstract class SoftImprintsConfigSpeedMixin {
    @Unique private static final Map<Class<?>, Map<String, Object>> HF$KNOWN = new ConcurrentHashMap<>();
    @Shadow @Final public Class<?> clazz;

    @Inject(method = "cast", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$known(Object raw, CallbackInfoReturnable<Object> cir) {
        if (!(raw instanceof String text) || clazz == null || !clazz.isEnum()) return;
        Map<String, Object> of = HF$KNOWN.get(clazz);
        Object value = of == null ? null : of.get(text);
        if (value != null) cir.setReturnValue(value);
    }

    @Inject(method = "cast", at = @At("RETURN"), require = 0)
    private void hf$keep(Object raw, CallbackInfoReturnable<Object> cir) {
        if (raw instanceof String text && clazz != null && clazz.isEnum() && clazz.isInstance(cir.getReturnValue()))
            HF$KNOWN.computeIfAbsent(clazz, k -> new ConcurrentHashMap<>()).putIfAbsent(text, cir.getReturnValue());
    }
}
