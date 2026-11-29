package dev.porting.balance.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * A standing lantern may rest on a petal apothecary (any block in the tag comamigos_balance:lantern_stand), whose
 * bowl has no solid centre for the game's usual rule. Hanging lanterns and every other support are untouched.
 */
@Mixin(LanternBlock.class)
public abstract class LanternStandMixin {
    @Unique
    private static final TagKey<Block> HF$STAND =
            TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "lantern_stand"));

    @Inject(method = "canSurvive", at = @At("RETURN"), cancellable = true)
    private void hf$standOnApothecary(BlockState state, LevelReader level, BlockPos pos, CallbackInfoReturnable<Boolean> cir) {
        if (!cir.getReturnValue() && !state.getValue(LanternBlock.HANGING) && level.getBlockState(pos.below()).is(HF$STAND)) {
            cir.setReturnValue(true);
        }
    }
}
