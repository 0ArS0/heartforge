package dev.porting.balance.mixin;

import dev.porting.balance.tier.Durability;
import dev.porting.balance.tier.TierLocks;
import java.util.function.Consumer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Gear above the server tier wears out faster (exponential in the tier difference), and no gear ever breaks for good:
 * it stops at its last point of durability, "partido" (tier.Durability), until it is repaired.
 * The target is the LivingEntity variant: the ServerPlayer one only hands over to it, while attacks, mining and armour
 * come straight here.
 */
@Mixin(ItemStack.class)
public abstract class ItemStackDurabilityMixin {
    @Unique
    private static final ThreadLocal<Integer> HF_BEFORE = new ThreadLocal<>();

    @ModifyVariable(method = "hurtAndBreak(ILnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/LivingEntity;Ljava/util/function/Consumer;)V",
            at = @At("HEAD"), argsOnly = true, ordinal = 0)
    private int comamigos$tierWear(int amount, int a, ServerLevel level, LivingEntity who, Consumer<Item> onBreak) {
        ItemStack self = (ItemStack) (Object) this;
        HF_BEFORE.set(self.getDamageValue());
        if (who != null && !(who instanceof Player)) return amount;   // what a beast wears may still break
        if (who instanceof ServerPlayer player && amount > 0) {
            int mult = TierLocks.durabilityMultiplier(player, self);
            if (mult == 1 && dev.porting.balance.tier.Signatures.heirloomSaves(player)) return 0;   // Anão: heirloom gear
            amount *= mult;
        }
        return Durability.cap(self, amount);   // never past the last point: broken, not gone
    }

    @Inject(method = "hurtAndBreak(ILnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/LivingEntity;Ljava/util/function/Consumer;)V",
            at = @At("TAIL"))
    private void comamigos$justBroke(int amount, ServerLevel level, LivingEntity who, Consumer<Item> onBreak, CallbackInfo ci) {
        ItemStack self = (ItemStack) (Object) this;
        Integer before = HF_BEFORE.get();
        HF_BEFORE.remove();
        if (who instanceof ServerPlayer player && before != null && before < self.getMaxDamage() - 1 && Durability.isBroken(self)) {
            Durability.justBroke(player, self);
        }
    }
}
