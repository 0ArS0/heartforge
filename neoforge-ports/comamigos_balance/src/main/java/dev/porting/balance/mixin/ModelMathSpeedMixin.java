package dev.porting.balance.mixin;

import dev.porting.balance.client.ModelMath;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Entity Model Features reads the animations of every model at the start, and tries each name ("limb_swing", "sin") as a
 * number first. The refusal is an exception with the whole stack written down, thrown away on the spot: about a third of
 * the time spent there. A word that begins with a letter is now refused at once.
 */
@Pseudo
@Mixin(targets = "traben.entity_model_features.models.animation.math.expression_tree.MathExpressionParser", remap = false)
public abstract class ModelMathSpeedMixin {
    @Redirect(method = "readVariableOrConstant", at = @At(value = "INVOKE", target = "Ljava/lang/Float;parseFloat(Ljava/lang/String;)F"), require = 0, remap = false)
    private float hf$askTheLetterFirst(String word) {
        return ModelMath.parse(word);
    }
}
