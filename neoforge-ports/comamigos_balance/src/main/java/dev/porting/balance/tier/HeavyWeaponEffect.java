package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;

/**
 * "Arma Pesada": holding a melee weapon above the group's tier. Per level: -1 attack damage and -10% attack speed.
 * A separate effect from vanilla Weakness, so Weakness immunities (Warrior's Iron Will etc.) don't cancel it.
 */
public class HeavyWeaponEffect extends MobEffect {
    public HeavyWeaponEffect() {
        super(MobEffectCategory.HARMFUL, 0x6B6B7A);
        addAttributeModifier(Attributes.ATTACK_DAMAGE, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "effect.heavy_weapon.damage"),
                -1.0, AttributeModifier.Operation.ADD_VALUE);
        addAttributeModifier(Attributes.ATTACK_SPEED, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "effect.heavy_weapon.speed"),
                -0.10, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }
}
