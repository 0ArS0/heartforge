package dev.porting.balance.mixin;

import dev.ghen.thirst.api.ThirstHelper;
import dev.ghen.thirst.content.thirst.PlayerThirst;
import dev.porting.balance.tier.EntRace;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Ent: its thirst is pinned full (FireBody.exempt), so every drink Thirst Was Taken counts (bottles, teas, juices,
 * drinkable food) goes to the Ent's own Hidratação instead (EntRace.drink).
 */
@Mixin(value = PlayerThirst.class, remap = false)
public abstract class ThirstEntDrinkMixin {
    @Inject(method = "drink(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/entity/player/Player;)V",
            at = @At("HEAD"), cancellable = true, require = 1)
    private static void hf$entDrinkItem(ItemStack stack, Player player, CallbackInfo ci) {
        if (ThirstHelper.itemRestoresThirst(stack) && EntRace.drink(player, ThirstHelper.getThirst(stack))) ci.cancel();
    }
}
