package dev.porting.balance.mixin;

import dev.ghen.thirst.content.thirst.PlayerThirst;
import dev.porting.balance.tier.FireBody;
import dev.porting.balance.tier.TakenGifts;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Races made of fire ("Corpo de Chama") never get thirsty: their thirst stays full and never ticks down. */
@Mixin(value = PlayerThirst.class, remap = false)
public abstract class PlayerThirstMixin {
    @Unique
    private float hf$last = -1f;                               // to see how much was spent since the last tick (Coração Caído, Leviatã)

    @Inject(method = "tick", at = @At("HEAD"), cancellable = true)
    private void hf$fireBody(Player player, CallbackInfo ci) {
        if (!FireBody.exempt(player)) {
            // never let thirst exhaustion go negative: a negative store (seen at -110) freezes thirst for hours
            PlayerThirst self = (PlayerThirst) (Object) this;
            if (self.getExhaustion() < 0f) self.setExhaustion(0f);
            float spent = self.getExhaustion() - hf$last;
            if (spent > 0f && hf$last >= 0f && TakenGifts.parched(player)) self.setExhaustion(self.getExhaustion() + spent);
            hf$last = self.getExhaustion();
            return;
        }
        PlayerThirst self = (PlayerThirst) (Object) this;
        if (self.getThirst() < 20 || self.getQuenched() < 5) {
            self.setThirst(20);
            self.setQuenched(Math.max(5, self.getQuenched()));
            if (!player.level().isClientSide) self.updateThirstData(player);
        }
        self.setExhaustion(0f);
        ci.cancel();
    }
}
