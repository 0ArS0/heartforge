package dev.porting.balance.mixin;

import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.entity.EntityRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * Client: entity name tags are drawn at full brightness. Otherwise they take the light level where the entity stands,
 * and shader packs (Complementary/Euphoria...) darken them until they are unreadable.
 */
@Mixin(EntityRenderer.class)
public abstract class NameTagBrightMixin {
    @ModifyVariable(method = "renderNameTag", at = @At("HEAD"), argsOnly = true, ordinal = 0)
    private int heartforge$fullBright(int packedLight) {
        return LightTexture.FULL_BRIGHT;
    }
}
