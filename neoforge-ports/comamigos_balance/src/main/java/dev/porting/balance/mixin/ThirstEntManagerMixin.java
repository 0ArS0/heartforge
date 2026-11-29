package dev.porting.balance.mixin;

import dev.ghen.thirst.content.thirst.PlayerThirst;
import dev.ghen.thirst.content.thirst.PlayerThirstManager;
import dev.porting.balance.tier.EntRace;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Ent: drinks Thirst handles through the use-item event (modded drinks that are not food/potions) fill Hidratação. */
@Mixin(value = PlayerThirstManager.class, remap = false)
public abstract class ThirstEntManagerMixin {
    @Redirect(method = "drink(Lnet/neoforged/neoforge/event/entity/living/LivingEntityUseItemEvent$Finish;)V",
            at = @At(value = "INVOKE", target = "Ldev/ghen/thirst/content/thirst/PlayerThirst;drink(II)V"), require = 1)
    private static void hf$entDrink(PlayerThirst t, int thirst, int quenched, LivingEntityUseItemEvent.Finish e) {
        if (!(e.getEntity() instanceof net.minecraft.world.entity.player.Player p) || !EntRace.drink(p, thirst)) t.drink(thirst, quenched);
    }
}
