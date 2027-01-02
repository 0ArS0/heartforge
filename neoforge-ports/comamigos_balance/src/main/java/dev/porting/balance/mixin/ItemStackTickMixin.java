package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import dev.porting.balance.tier.TierLocks;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * A ranged weapon above the group's era gives nothing while carried: some bows heal, add life, shed light or keep an
 * aura of damage from their own tick, without a single arrow. Only the item's tick is skipped, not the stack's.
 */
@Mixin(ItemStack.class)
public abstract class ItemStackTickMixin {
    @WrapWithCondition(method = "inventoryTick", require = 0, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/item/Item;inventoryTick(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/level/Level;Lnet/minecraft/world/entity/Entity;IZ)V"))
    private boolean comamigos$sleepingBow(Item item, ItemStack stack, Level level, Entity holder, int slot, boolean selected) {
        return !TierLocks.sleepingBow(stack, holder);
    }
}
