package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

/**
 * Snappy Blocks 0.0.30 crashes the client now and then (owner hit it twice, 2026-12-02/03): Pops.sound walks its
 * sound list with removeIf, and a sound played from inside that walk changes the same list (ConcurrentModification).
 * A nested call is skipped and a failed walk is dropped: at worst one block animation misses its sound.
 */
@Pseudo
@Mixin(targets = "io.github.profetgit.snappyblocks.pop.Pops", remap = false)
public abstract class SnappySoundGuardMixin {
    private static boolean hf$inside;

    @WrapMethod(method = "sound", require = 0)
    private static void hf$guard(double x, double y, double z, net.minecraft.sounds.SoundEvent ev, Operation<Void> original) {
        if (hf$inside) return;
        hf$inside = true;
        try {
            original.call(x, y, z, ev);
        } catch (java.util.ConcurrentModificationException ignored) {
        } finally {
            hf$inside = false;
        }
    }
}
