package dev.porting.balance.mixin;

import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * A schematic cannon that finishes its work used to hand back a blank sheet, so the same plan had to be drawn and
 * laid on the ground again for every further pass. Now the plan itself comes out, still laid where it was, ready to
 * go back in. (If blank sheets were already waiting in the way out, the plan stays where it went in.)
 */
@Pseudo
@Mixin(targets = "com.simibubi.create.content.schematics.cannon.SchematicannonBlockEntity", remap = false)
public abstract class CannonKeepSchematicMixin {
    @Unique private ItemStack hf$plan = ItemStack.EMPTY;

    @Unique
    private IItemHandlerModifiable hf$inv() {
        try {
            return (IItemHandlerModifiable) getClass().getField("inventory").get(this);
        } catch (ReflectiveOperationException | ClassCastException e) {
            return null;
        }
    }

    @Inject(method = "finishedPrinting", at = @At("HEAD"), require = 1)
    private void hf$remember(CallbackInfo ci) {
        IItemHandlerModifiable inv = hf$inv();
        hf$plan = inv == null ? ItemStack.EMPTY : inv.getStackInSlot(0).copy();
    }

    @Inject(method = "finishedPrinting", at = @At("RETURN"), require = 1)
    private void hf$handBack(CallbackInfo ci) {
        ItemStack plan = hf$plan;
        hf$plan = ItemStack.EMPTY;
        IItemHandlerModifiable inv = hf$inv();
        if (inv == null || plan.isEmpty()) return;
        ItemStack out = inv.getStackInSlot(1);
        if (out.getCount() <= 1) inv.setStackInSlot(1, plan);          // the blank sheet just made gives way to the plan
        else {
            out.shrink(1);                                              // the plan was not spent: no extra blank sheet
            inv.setStackInSlot(1, out);
            inv.setStackInSlot(0, plan);
        }
    }
}
