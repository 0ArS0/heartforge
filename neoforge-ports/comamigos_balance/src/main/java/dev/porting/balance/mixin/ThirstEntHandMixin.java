package dev.porting.balance.mixin;

import dev.ghen.thirst.content.thirst.PlayerThirst;
import dev.ghen.thirst.foundation.network.message.DrinkByHandMessage;
import dev.porting.balance.tier.EntRace;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Ent drinking straight from water (crouch + empty hands): Thirst ignores a full player, and the Ent's thirst is
 * always full, so the "already full" check reads empty for an Ent and the sip goes to its Hidratação.
 * Water purity still applies (Thirst checks it before the sip).
 */
@Mixin(value = DrinkByHandMessage.class, remap = false)
public abstract class ThirstEntHandMixin {
    @Redirect(method = "lambda$serverHandle$0", at = @At(value = "INVOKE",
            target = "Ldev/ghen/thirst/content/thirst/PlayerThirst;getThirst()I"), require = 1)
    private static int hf$entNotFull(PlayerThirst t, IPayloadContext ctx, DrinkByHandMessage msg) {
        return EntRace.thirsty(ctx.player()) ? 0 : t.getThirst();
    }

    @Redirect(method = "lambda$serverHandle$0", at = @At(value = "INVOKE",
            target = "Ldev/ghen/thirst/content/thirst/PlayerThirst;drink(II)V"), require = 1)
    private static void hf$entSip(PlayerThirst t, int thirst, int quenched, IPayloadContext ctx, DrinkByHandMessage msg) {
        if (!EntRace.drink(ctx.player(), thirst)) t.drink(thirst, quenched);
    }
}
