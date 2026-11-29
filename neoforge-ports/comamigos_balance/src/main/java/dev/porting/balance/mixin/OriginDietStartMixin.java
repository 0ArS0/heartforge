package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.event.MovementPowerEvents;
import dev.porting.balance.tier.OffDiet;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Race diets written as "when food is eaten, cancel": the race mod runs those rules when the bite starts and then asks
 * whether the bite was cancelled, to tell the player he cannot eat that. Here the cancel is taken back and the bite is
 * handed to {@link OffDiet}, which lets it finish and makes it worthless.
 */
@Mixin(value = MovementPowerEvents.class, remap = false)
public abstract class OriginDietStartMixin {
    @Redirect(method = "onItemUseStart", at = @At(value = "INVOKE",
            target = "Lnet/neoforged/neoforge/event/entity/living/LivingEntityUseItemEvent$Start;isCanceled()Z"))
    private static boolean hf$biteAnyway(LivingEntityUseItemEvent.Start e) {
        if (e.isCanceled() && e.getEntity() instanceof ServerPlayer p && OffDiet.isFood(e.getItem())) {
            e.setCanceled(false);
            OffDiet.mark(p, e.getItem());
            return false;
        }
        return e.isCanceled();
    }
}
