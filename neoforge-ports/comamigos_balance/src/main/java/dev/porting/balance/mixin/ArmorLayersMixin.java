package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import dev.porting.balance.client.ArmorLayers;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * DetailArmorBar throws the first full row away once the armour passes it and shows only what is beyond, over empty icons: 24 of armour
 * looked like 4. It keeps the first row now, and {@link ArmorLayers} paints the rest over it.
 */
@Pseudo
@Mixin(targets = "com.redlimerl.detailab.render.ArmorBarRenderer", remap = false)
public abstract class ArmorLayersMixin {
    @ModifyExpressionValue(method = "render", at = @At(value = "FIELD", target = "Lcom/redlimerl/detailab/config/DetailArmorBarConfig$Options;toggleArmorOverflow:Z"), require = 0)
    private boolean hf$keepFirstRow(boolean overflow) {
        return false;
    }

    @Inject(method = "render", at = @At("TAIL"), require = 0)
    private void hf$layers(GuiGraphics g, Player p, int y, CallbackInfo ci) {
        ArmorLayers.draw(g, p, y);
    }
}
