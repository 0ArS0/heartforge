package dev.porting.balance.mixin;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AnvilMenu;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Repairing on the anvil costs no experience: when the result only mends the item (same enchantments as before, with
 * its repair material or another copy of it), the cost is zero and the item's prior-work penalty doesn't grow.
 * Enchanting, merging books and renaming still cost levels as usual.
 */
@Mixin(AnvilMenu.class)
public abstract class AnvilFreeRepairMixin {
    @Shadow
    @Final
    private DataSlot cost;

    @Inject(method = "createResult", at = @At("TAIL"))
    private void hf$freeRepair(CallbackInfo ci) {
        AnvilMenu self = (AnvilMenu) (Object) this;
        ItemStack left = self.getSlot(0).getItem(), right = self.getSlot(1).getItem(), out = self.getSlot(2).getItem();
        if (left.isEmpty() || right.isEmpty() || out.isEmpty() || !left.isDamageableItem()) return;
        boolean material = left.getItem().isValidRepairItem(left, right);
        boolean sameItem = right.is(left.getItem());
        if (!material && !sameItem) return;
        if (out.getDamageValue() >= left.getDamageValue()) return;                      // nothing mended
        if (!java.util.Objects.equals(out.get(DataComponents.ENCHANTMENTS), left.get(DataComponents.ENCHANTMENTS))) return;   // enchanting: pay
        if (!java.util.Objects.equals(out.get(DataComponents.CUSTOM_NAME), left.get(DataComponents.CUSTOM_NAME))) return;     // renaming: pay
        cost.set(0);
        out.set(DataComponents.REPAIR_COST, left.getOrDefault(DataComponents.REPAIR_COST, 0));
    }

    /** Vanilla refuses a result that costs 0 levels; a free repair may be taken. */
    @Inject(method = "mayPickup", at = @At("HEAD"), cancellable = true)
    private void hf$takeFree(Player player, boolean hasStack, CallbackInfoReturnable<Boolean> cir) {
        if (cost.get() == 0 && !((AnvilMenu) (Object) this).getSlot(2).getItem().isEmpty()) cir.setReturnValue(true);
    }
}
