package dev.porting.balance.mixin;

import dev.porting.balance.client.FarFog;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lands missing from the fog file get a horizon of their own (FarFog) the first time they are looked up. */
@Pseudo
@Mixin(targets = "com.beash.atmospherics.config.BiomeFogSettings", remap = false)
public abstract class AtmosphericsLandsMixin {
    @Shadow public float startDistance;
    @Shadow public float endDistance;
    @Shadow public float nightStartDistance;
    @Shadow public float nightEndDistance;

    @Inject(method = "applyRegistryColors", at = @At("HEAD"), require = 0, remap = false)
    private static void hf$horizon(@org.spongepowered.asm.mixin.injection.Coerce Object settings, String id, CallbackInfoReturnable<Boolean> cir) {
        if (!(settings instanceof AtmosphericsLandsMixin land) || land.endDistance != 150f || land.nightEndDistance != 120f) return;   // only the untouched default
        float[] ends = FarFog.ends(id);
        if (ends == null) return;
        land.endDistance = ends[0];
        land.startDistance = ends[0] * 0.12f;
        land.nightEndDistance = ends[1];
        land.nightStartDistance = ends[1] * 0.12f;
    }
}
