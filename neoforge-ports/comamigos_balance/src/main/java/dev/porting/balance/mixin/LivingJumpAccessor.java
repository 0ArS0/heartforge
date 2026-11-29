package dev.porting.balance.mixin;

import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Whether the body is trying to go up right now (the jump key held). */
@Mixin(LivingEntity.class)
public interface LivingJumpAccessor {
    @Accessor("jumping")
    boolean hf$jumping();
}
