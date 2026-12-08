package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.ModList;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Corpse 1.1.22 "take all" dresses the armour back but drops accessories (Curios slots come back as the corpse's
 * extra items) loose in the bag. Each stack it would add to the bag first tries an empty accessory slot that takes
 * it; what doesn't fit goes to the bag as before. Server side only (the button runs on the server).
 *
 * Corpse also puts the armour straight into the player's armour list without telling the client, so the armour
 * looked gone until something else synced the inventory (seen 2026-12-08). After the transfer we resend it.
 */
@Pseudo
@Mixin(targets = "de.maxhenkel.corpse.gui.CorpseInventoryContainer", remap = false)
public abstract class CorpseWearCuriosMixin {

    @WrapOperation(method = "transferItems", require = 0,
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Inventory;add(Lnet/minecraft/world/item/ItemStack;)Z"))
    private boolean hf$wearFirst(Inventory inv, ItemStack stack, Operation<Boolean> original) {
        if (inv.player instanceof ServerPlayer sp && ModList.get().isLoaded("curios")) {
            try {
                if (dev.porting.balance.tier.CuriosCompat.tryWear(sp, stack)) return true;
            } catch (RuntimeException ignored) {
                // never lose the item: whatever is left goes to the bag below
            }
        }
        return original.call(inv, stack);
    }

    private static java.lang.reflect.Field hf$invField;

    @Inject(method = "transferItems", at = @At("TAIL"), require = 0)
    private void hf$resync(CallbackInfo ci) {
        try {
            if (hf$invField == null) {
                Class<?> c = getClass();
                while (c != null && hf$invField == null) {
                    try { hf$invField = c.getDeclaredField("playerInventory"); } catch (NoSuchFieldException e) { c = c.getSuperclass(); }
                }
                if (hf$invField == null) return;
                hf$invField.setAccessible(true);
            }
            if (hf$invField.get(this) instanceof Inventory inv && inv.player instanceof ServerPlayer sp) {
                sp.inventoryMenu.sendAllDataToRemote();
            }
        } catch (ReflectiveOperationException | RuntimeException ignored) {
        }
    }
}
