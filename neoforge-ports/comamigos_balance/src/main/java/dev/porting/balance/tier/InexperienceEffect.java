package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;

/** "Inexperiência": holding a tool above the group's tier. Per level: -20% block break speed. */
public class InexperienceEffect extends MobEffect {
    public InexperienceEffect() {
        super(MobEffectCategory.HARMFUL, 0x8A6A3A);
        addAttributeModifier(Attributes.BLOCK_BREAK_SPEED, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "effect.inexperience.speed"),
                -0.20, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }
}
