package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

/**
 * Snappy Blocks 0.0.30 throws the player out of the server now and then (owner hit it 2026-12-02/03 and 2026-12-28):
 * some sounds of the server reach Pops.sound on the network thread while the drawing thread changes the same list, which
 * is made for one thread only. So a sound that comes from elsewhere waits its turn on the drawing thread. A nested call
 * is skipped and a failed walk is dropped: at worst one block animation misses its sound.
 */
@Pseudo
@Mixin(targets = "io.github.profetgit.snappyblocks.pop.Pops", remap = false)
public abstract class SnappySoundGuardMixin {
    private static boolean hf$inside;                          // only touched on the drawing thread

    @WrapMethod(method = "sound", require = 0)
    private static void hf$guard(double x, double y, double z, net.minecraft.sounds.SoundEvent ev, Operation<Void> original) {
        net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
        if (mc.isSameThread()) hf$play(x, y, z, ev, original);
        else mc.execute(() -> hf$play(x, y, z, ev, original));
    }

    private static void hf$play(double x, double y, double z, net.minecraft.sounds.SoundEvent ev, Operation<Void> original) {
        if (hf$inside) return;
        hf$inside = true;
        try {
            original.call(x, y, z, ev);
        } catch (RuntimeException ignored) {
        } finally {
            hf$inside = false;
        }
    }
}
