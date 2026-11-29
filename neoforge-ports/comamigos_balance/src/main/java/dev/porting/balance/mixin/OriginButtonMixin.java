package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.screen.OriginButton;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Long race names ("Anão das Profundezas") shrink to fit the origin list button instead of spilling over its frame. */
@Mixin(value = OriginButton.class, remap = false)
public abstract class OriginButtonMixin {
    @Redirect(method = "renderWidget", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;IIIZ)I"))
    private int hf$fitLabel(GuiGraphics g, Font font, Component text, int x, int y, int color, boolean shadow) {
        AbstractWidget self = (AbstractWidget) (Object) this;
        int avail = self.getWidth() - 10;
        int w = font.width(text);
        if (w <= avail || avail <= 0) return g.drawString(font, text, x, y, color, shadow);
        float scale = (float) avail / w;
        float cx = self.getX() + self.getWidth() / 2f;
        float cy = y + font.lineHeight / 2f;
        var pose = g.pose();
        pose.pushPose();
        pose.translate(cx, cy, 0);
        pose.scale(scale, scale, 1f);
        int r = g.drawString(font, text, -w / 2, -font.lineHeight / 2, color, shadow);
        pose.popPose();
        return r;
    }
}
