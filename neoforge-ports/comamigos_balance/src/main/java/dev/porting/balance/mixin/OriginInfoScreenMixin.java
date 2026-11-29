package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.screen.OriginInfoScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * The "O" screen (your own origins) caps its parchment at 400 px wide (panelW = min(width - 40, 400)), so the two
 * columns of power cards wrap into tall, thin blocks. Let it use up to 680 px, like the selection screen.
 */
@Mixin(value = OriginInfoScreen.class, remap = false)
public abstract class OriginInfoScreenMixin {
    @ModifyConstant(method = "init", constant = @Constant(intValue = 400), require = 0)
    private int hf$widerPanel(int original) {
        return 680;
    }
}
