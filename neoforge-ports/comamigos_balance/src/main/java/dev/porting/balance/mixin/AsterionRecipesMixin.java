package dev.porting.balance.mixin;

import java.util.Collection;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.crafting.RecipeHolder;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Asterion hands every recipe to each player who joins. Stellarity (kohara's libs) detects its spellbooks and its
 * sanity check through hidden "event" recipes, so that gave a free Tome of Return on every login and a red
 * "remove Unlock All Recipes" warning. Keep Asterion's unlock, minus those detector recipes (like Quark's ignore list).
 */
@Pseudo
@Mixin(targets = "net.krodark.asterion.Asterion", remap = false)
public abstract class AsterionRecipesMixin {
    @Redirect(method = "*", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/server/level/ServerPlayer;awardRecipes(Ljava/util/Collection;)I"), require = 0)
    private static int hf$skipDetectorRecipes(ServerPlayer player, Collection<RecipeHolder<?>> recipes) {
        return player.awardRecipes(recipes.stream().filter(r -> {
            var id = r.id();
            return !id.getNamespace().equals("kohara") && !id.getPath().startsWith("events/");
        }).toList());
    }
}
