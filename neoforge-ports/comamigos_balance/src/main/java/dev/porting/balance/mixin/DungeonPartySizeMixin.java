package dev.porting.balance.mixin;

import dev.porting.balance.tier.Company;
import java.util.List;
import net.minecraft.server.level.ServerLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * The difficulty mod reinforces creatures by the number of players online at that moment. Here the count becomes the
 * company (everyone active in the last week, see {@link Company}), so waiting for the others to log off no longer
 * makes the world easier. Both ways of counting (whole server / same dimension) are replaced.
 */
@Pseudo
@Mixin(targets = "net.dungeon_difficulty.logic.PerPlayerDifficulty", remap = false)
public abstract class DungeonPartySizeMixin {
    @Redirect(method = "getAttributeModifiers", at = @At(value = "INVOKE", target = "Ljava/util/List;size()I"), require = 0)
    private static int hf$company(List<?> online, @Coerce Object entityData, ServerLevel level) {
        return Math.max(online.size(), Company.size(level.getServer()));
    }
}
