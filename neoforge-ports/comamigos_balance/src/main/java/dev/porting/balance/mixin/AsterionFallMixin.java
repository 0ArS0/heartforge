package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Asterion only lets a body go limp inside its own labyrinth. The guardians' heavy blows fell people anywhere, so the door opens while a fall the
 * server asked for is being started (one's own, or someone else's being shown), and only then: blasts and shoves elsewhere stay as they were.
 * Struggling gets one up sooner; who does nothing gets up alone when the time is over, so that nobody is ever left lying there.
 */
@Pseudo
@Mixin(targets = "net.krodark.asterion.port.client.ragdoll.DismembermentEngine", remap = false)
public abstract class AsterionFallMixin {
    /** The same time the server counts, in Felled.DOWN. */
    @Unique
    private static final int COMAMIGOS$DOWN = 86;
    @Unique
    private static boolean comamigos$asked;

    @Shadow
    private static boolean inAsterion(Entity who) { throw new AssertionError(); }

    @Shadow
    public abstract boolean isPlayerTumbling(int id);

    @Shadow
    public abstract int ragdollElapsedTicks(int id);

    @Shadow
    public abstract void releaseRagdoll(int id);

    @Inject(method = "tick", at = @At("HEAD"), require = 0)
    private void comamigos$rise(CallbackInfo ci) {
        Entity me = Minecraft.getInstance().player;
        if (me != null && isPlayerTumbling(me.getId()) && ragdollElapsedTicks(me.getId()) >= COMAMIGOS$DOWN && !inAsterion(me)) releaseRagdoll(me.getId());
    }

    @Inject(method = {"forcePlayerTumble", "applyRemoteState", "applyRemotePose"}, at = @At("HEAD"), require = 0)
    private void comamigos$open(CallbackInfo ci) {
        comamigos$asked = true;
    }

    @Inject(method = {"forcePlayerTumble", "applyRemoteState", "applyRemotePose"}, at = @At("RETURN"), require = 0)
    private void comamigos$close(CallbackInfo ci) {
        comamigos$asked = false;
    }

    @ModifyReturnValue(method = "inAsterion", at = @At("RETURN"), require = 0)
    private static boolean comamigos$anywhere(boolean there, Entity who) {
        return there || comamigos$asked;
    }
}
