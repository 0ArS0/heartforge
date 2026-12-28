package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import dev.porting.balance.tier.TakenGifts;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** Coração Caído: with some taken hearts the body doesn't close by itself (Gaia far from green, Remanescente on the move). */
@Mixin(FoodData.class)
public abstract class TakenRegenMixin {
    @WrapWithCondition(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Player;heal(F)V"), require = 0)
    private boolean hf$takenWounds(Player p, float life) {
        return !TakenGifts.openWounds(p);
    }
}
