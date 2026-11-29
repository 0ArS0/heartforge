package dev.porting.balance.mixin;

import dev.porting.balance.tier.Signatures;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The Faro de Veios glow is the dwarf's own sense: those markers are only sent to the dwarf who cast it. */
@Mixin(Entity.class)
public abstract class EntityBroadcastMixin {
    @Inject(method = "broadcastToPlayer", at = @At("HEAD"), cancellable = true)
    private void hf$veinsOnlyForTheDwarf(ServerPlayer player, CallbackInfoReturnable<Boolean> cir) {
        Entity self = (Entity) (Object) this;
        if (self instanceof Display.BlockDisplay && !Signatures.veinVisibleTo(self, player)) cir.setReturnValue(false);
    }
}
