package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.compat.CompatEventPowers;
import dev.porting.balance.tier.OffDiet;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Third way a race diet refuses food: the "may not use this item" rules, asked when the item is right-clicked, when
 * its use starts and on every tick of it. For food the answer becomes "go ahead" and the bite is handed to
 * {@link OffDiet}; anything that is not food stays refused.
 */
@Mixin(value = CompatEventPowers.class, remap = false)
public abstract class OriginDietCompatMixin {
    @Inject(method = "shouldPreventItemUse", at = @At("RETURN"), cancellable = true)
    private static void hf$foodPasses(ServerPlayer player, ItemStack stack, CallbackInfoReturnable<Boolean> cir) {
        if (cir.getReturnValueZ() && OffDiet.isFood(stack)) {
            OffDiet.mark(player, stack);
            cir.setReturnValue(false);
        }
    }
}
