package dev.porting.balance.mixin;

import dev.porting.balance.tier.Company;
import java.util.List;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.neoforge.server.ServerLifecycleHooks;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The difficulty mod reinforces creatures by the number of players online at that moment. Here the count becomes the
 * company (everyone active in the last week, see {@link Company}), so waiting for the others to log off no longer
 * makes the world easier. Both ways of counting (whole server / same dimension) are replaced. Companions who are
 * away bring a smaller share than those present: the result is lowered on the way out.
 */
@Pseudo
@Mixin(targets = "net.dungeon_difficulty.logic.PerPlayerDifficulty", remap = false)
public abstract class DungeonPartySizeMixin {
    @Redirect(method = "getAttributeModifiers", at = @At(value = "INVOKE", target = "Ljava/util/List;size()I"), require = 0)
    private static int hf$company(List<?> online, @Coerce Object entityData, ServerLevel level) {
        return Math.max(online.size(), Company.size(level.getServer()));
    }

    @Inject(method = "getAttributeModifiers", at = @At("RETURN"), cancellable = true, require = 0)
    private static void hf$absentWeighLess(CallbackInfoReturnable<Object> cir) {
        Object result = cir.getReturnValue();
        Object softened = Company.soften(result, ServerLifecycleHooks.getCurrentServer());
        if (softened != result) cir.setReturnValue(softened);
    }
}
