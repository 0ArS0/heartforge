package dev.porting.balance.mixin;

import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * The villagers' errand cards (the "quest updated" note and the tracked errand) take a third of the screen. They are
 * drawn from the top-left corner, so shrinking them around that corner keeps them where they were, only smaller.
 */
@Pseudo
@Mixin(targets = "com.jvn.villagerretaliation.client.quest.VillagerQuestTrackerOverlay", remap = false)
public abstract class VillagerQuestHudScaleMixin {
    private static final float HF_SCALE = 0.62f;

    @Inject(method = "onRenderGuiLayer", at = @At("HEAD"), require = 0)
    private static void hf$shrink(RenderGuiLayerEvent.Post event, CallbackInfo ci) {
        event.getGuiGraphics().pose().pushPose();
        event.getGuiGraphics().pose().scale(HF_SCALE, HF_SCALE, 1f);
    }

    @Inject(method = "onRenderGuiLayer", at = @At("RETURN"), require = 0)
    private static void hf$restore(RenderGuiLayerEvent.Post event, CallbackInfo ci) {
        event.getGuiGraphics().pose().popPose();
    }
}
