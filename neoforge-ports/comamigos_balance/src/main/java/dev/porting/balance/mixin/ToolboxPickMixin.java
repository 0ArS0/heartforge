package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;

/**
 * With a Create toolbox nearby, the middle button aimed at somebody who is no item (another person, above all) closed the game: the toolbox asks what
 * item that is, is told "none" as null, and uses it. Here "none" becomes the empty stack it already knows how to refuse.
 */
@Pseudo
@Mixin(targets = "com.simibubi.create.content.equipment.toolbox.ToolboxHandlerClient", remap = false)
abstract class ToolboxPickMixin {
    @ModifyExpressionValue(method = "onPickItem", require = 0, at = {
            @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;getPickedResult(Lnet/minecraft/world/phys/HitResult;)Lnet/minecraft/world/item/ItemStack;"),
            @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;getCloneItemStack(Lnet/minecraft/world/phys/HitResult;Lnet/minecraft/world/level/LevelReader;Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/entity/player/Player;)Lnet/minecraft/world/item/ItemStack;")})
    private static ItemStack comamigos$noneIsEmpty(ItemStack it) { return it == null ? ItemStack.EMPTY : it; }
}
