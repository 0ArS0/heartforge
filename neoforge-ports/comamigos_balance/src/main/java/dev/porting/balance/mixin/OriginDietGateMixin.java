package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.event.InteractionPowerEvents;
import com.cyberday1.neoorigins.power.builtin.RestrictItemsPower;
import dev.porting.balance.tier.OffDiet;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Race diets written as "may only use these items" (vampire, skeleton, lich): the same gate that forbids shields or
 * tools to some races. For food the gate now lets the bite through and hands it to {@link OffDiet}; anything that is
 * not food stays forbidden as before.
 */
@Mixin(value = InteractionPowerEvents.class, remap = false)
public abstract class OriginDietGateMixin {
    @Redirect(method = {"lambda$onItemUseGateStart$1", "lambda$onRightClickItem$4"}, at = @At(value = "INVOKE",
            target = "Lcom/cyberday1/neoorigins/power/builtin/RestrictItemsPower;blocksUse(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/InteractionHand;Lcom/cyberday1/neoorigins/power/builtin/RestrictItemsPower$Config;)Z"))
    private static boolean hf$foodPasses(LivingEntity entity, ItemStack stack, InteractionHand hand, RestrictItemsPower.Config config) {
        boolean blocked = RestrictItemsPower.blocksUse(entity, stack, hand, config);
        if (blocked && entity instanceof ServerPlayer p && OffDiet.isFood(stack)) {
            OffDiet.mark(p, stack);
            return false;
        }
        return blocked;
    }
}
