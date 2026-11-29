package dev.porting.balance.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.Optional;

/**
 * Enhanced Falling Trees slows the breaking of a trunk in proportion to the tree it will fell, and remembers that
 * figure per block for two seconds without looking at whether the player is crouching. Crouching (which, in this pack,
 * takes only the one block) therefore kept the slow whole-tree time for up to two seconds, long enough to feel no
 * different on a small tree. While the player crouches the remembered figure is skipped and the mod's own calculation
 * is asked afresh, so the single block breaks at its normal speed at once. Standing is untouched.
 */
@Mixin(targets = "me.adda.enhanced_falling_trees.utils.TreeBreakingUtils", remap = false)
public abstract class TreeBreakSpeedMixin {
    @Shadow(remap = false)
    private static Optional<Float> calculateMultiplier(BlockState state, Player player, Level level, BlockPos pos) {
        throw new AssertionError();
    }

    @Inject(method = "getCachedMultiplier", at = @At("HEAD"), cancellable = true, remap = false)
    private static void hf$crouchSkipsMemory(BlockState state, Player player, Level level, BlockPos pos,
                                             CallbackInfoReturnable<Optional<Float>> cir) {
        if (player != null && player.isCrouching()) cir.setReturnValue(calculateMultiplier(state, player, level, pos));
    }
}
