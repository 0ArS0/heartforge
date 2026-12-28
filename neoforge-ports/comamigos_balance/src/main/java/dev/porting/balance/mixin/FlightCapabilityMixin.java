package dev.porting.balance.mixin;

import dev.porting.balance.tier.WingRules;
import fuzs.fantasticwings.flight.FlightCapability;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Dormant wings: they grow, fold and move, but cannot lift you before the flight tier. */
@Mixin(value = FlightCapability.class, remap = false)
public abstract class FlightCapabilityMixin {
    private static java.lang.reflect.Method hf$holder;

    @Inject(method = "canFly", at = @At("RETURN"), cancellable = true, require = 0)
    private void hf$dormant(CallbackInfoReturnable<Boolean> cir) {
        if (!cir.getReturnValueZ()) return;
        try {
            if (hf$holder == null) {
                hf$holder = fuzs.puzzleslib.api.capability.v3.data.CapabilityComponent.class.getDeclaredMethod("getHolder");
                hf$holder.setAccessible(true);
            }
            if (hf$holder.invoke(this) instanceof Player p && (!WingRules.flightAwake(p) || dev.porting.balance.tier.WingLoad.grounded(p)
                    || ((dev.porting.balance.tier.WingLoad.glideOnly(p) || dev.porting.balance.tier.WingLoad.dragonFlight(p))
                        && (p.onGround() || p.isInWater()))))
                cir.setReturnValue(false);
        } catch (ReflectiveOperationException ignored) {
        }
    }

    /**
     * Gliding is free: Fantastic Wings charges hunger for every block flown. Only climbing (moving up) is paid now;
     * holding height or descending costs nothing, and the slow wing-braked descent is free too. Wings that only glide
     * (dragon) never beat, so rising with them (a spell, an updraft, speed traded for height) costs nothing either.
     * A Dracônico at Ápice pays a quarter for climbing: big wings, a grown dragon.
     */
    @org.spongepowered.asm.mixin.injection.Redirect(method = "onFlown", require = 0, at = @At(value = "INVOKE",
            target = "Lfuzs/fantasticwings/flight/apparatus/FlightApparatus;onFlying(Lnet/minecraft/world/entity/player/Player;Lnet/minecraft/world/phys/Vec3;)V"))
    private void hf$glideFree(fuzs.fantasticwings.flight.apparatus.FlightApparatus app, Player p, net.minecraft.world.phys.Vec3 move) {
        if (move.y > 0.02 && !dev.porting.balance.tier.WingLoad.glideOnly(p))   // pay only for the height gained
            app.onFlying(p, new net.minecraft.world.phys.Vec3(0, move.y * (dev.porting.balance.tier.WingLoad.dragonFlight(p) ? 0.25 : 1.0), 0));
    }

    @org.spongepowered.asm.mixin.injection.Redirect(method = "onFlown", require = 0, at = @At(value = "INVOKE",
            target = "Lfuzs/fantasticwings/flight/apparatus/FlightApparatus;onSlowlyDescending(Lnet/minecraft/world/entity/player/Player;Lnet/minecraft/world/phys/Vec3;)V"))
    private void hf$descendFree(fuzs.fantasticwings.flight.apparatus.FlightApparatus app, Player p, net.minecraft.world.phys.Vec3 move) {
    }

    /** Heavy armour drags the flight down (WingLoad). */
    @Inject(method = "tick", at = @At("TAIL"), require = 0)
    private void hf$load(org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci) {
        try {
            if (hf$holder == null) {
                hf$holder = fuzs.puzzleslib.api.capability.v3.data.CapabilityComponent.class.getDeclaredMethod("getHolder");
                hf$holder.setAccessible(true);
            }
            if (((FlightCapability) (Object) this).isFlying() && hf$holder.invoke(this) instanceof Player p)
                dev.porting.balance.tier.WingLoad.flying(p);
        } catch (ReflectiveOperationException ignored) {
        }
    }

    // ---- Elytra-style gliding (owner request) ----
    /** Ticks the glide stays on after its condition last held (avoids flicker between glide and flap). */
    @org.spongepowered.asm.mixin.Unique private static final int HF_GLIDE_HYSTERESIS = 5;
    @org.spongepowered.asm.mixin.Unique private int hf$glideHold;
    @org.spongepowered.asm.mixin.Unique private boolean hf$wasGliding;

    /**
     * Glide test, the same rule FW's client animator uses for StateGlide (State#getNext / getPitch): flying, not flapping
     * (jump not held), falling (motion.y < 0) and looking at least as far down as the motion goes
     * (xRot >= -atan2(dy, horizontal) in degrees). While gliding FW's own velocity push is skipped and the vanilla
     * elytra physics of LivingEntity#travel (fall-flying branch) are applied instead. Flapping flight is untouched.
     * The physics run only where the player's movement is really simulated (his own game). The server never moves a
     * player itself, so there it only keeps the fall from counting: running the same sums there, with nothing to undo,
     * made the server-side speed grow without end.
     */
    @Inject(method = "onWornUpdate", at = @At("HEAD"), cancellable = true, require = 0)
    private void hf$glide(org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci) {
        FlightCapability self = (FlightCapability) (Object) this;
        Player p;
        try {
            if (hf$holder == null) {
                hf$holder = fuzs.puzzleslib.api.capability.v3.data.CapabilityComponent.class.getDeclaredMethod("getHolder");
                hf$holder.setAccessible(true);
            }
            if (!(hf$holder.invoke(this) instanceof Player pl)) return;
            p = pl;
        } catch (ReflectiveOperationException e) {
            return;
        }
        if (!p.level().isClientSide) {
            hf$glideHold = 0;
            hf$wasGliding = false;
            // dormancy/canFly: let FW land him as usual. Otherwise dragon wings never take FW's own push on the server
            if (self.isFlying() && self.canFly() && dev.porting.balance.tier.WingLoad.glideOnly(p)) {
                p.fallDistance = 0.0F;
                ci.cancel();
            }
            return;
        }
        if (!self.isFlying() || !p.isControlledByLocalInstance() || p.onGround() || p.isInWater() || p.isInLava() || p.isPassenger()) {
            hf$glideHold = 0;
            hf$wasGliding = false;
            return;
        }
        boolean jumping = ((LivingEntityJumpingAccessor) p).hf$isJumping();
        net.minecraft.world.phys.Vec3 v = p.getDeltaMovement();
        if (hf$wasGliding) {
            // undo the plain air physics vanilla travel() applied to our glide velocity since last tick
            // (x,z * 0.91; y = (y - gravity) * 0.98) so the elytra model continues from its own state
            double g = hf$gravity(p, v.y);
            v = new net.minecraft.world.phys.Vec3(v.x / 0.91, v.y / 0.98 + g, v.z / 0.91);
            // ...and the push travel() gave for the movement keys: wings that glide get no thrust from W (an elytra
            // doesn't either), or holding forward would build speed without end and trade it for height
            double ix = p.xxa, iz = p.zza, len = ix * ix + iz * iz;
            if (len > 1.0E-7) {
                double k = (len > 1.0 ? 1.0 / Math.sqrt(len) : 1.0) * (p.isSprinting() ? 0.025999999F : 0.02F);
                float yaw = p.getYRot() * ((float) Math.PI / 180F);
                double sin = net.minecraft.util.Mth.sin(yaw), cos = net.minecraft.util.Mth.cos(yaw);
                v = v.subtract((ix * cos - iz * sin) * k, 0.0, (iz * cos + ix * sin) * k);
            }
        }
        float motionPitch = (float) -Math.toDegrees(Math.atan2(v.y, v.horizontalDistance()));
        if (dev.porting.balance.tier.WingLoad.glideOnly(p)) hf$glideHold = HF_GLIDE_HYSTERESIS;   // dragon wings: always the elytra's physics
        else if (!jumping && (dev.porting.balance.tier.DragonDive.folds(p) || v.y < 0 && p.getXRot() >= motionPitch)) hf$glideHold = HF_GLIDE_HYSTERESIS;
        else if (jumping) hf$glideHold = 0;      // flapping always wins at once
        else if (hf$glideHold > 0) hf$glideHold--;
        if (hf$glideHold <= 0) {
            hf$wasGliding = false;
            return;
        }
        // vanilla LivingEntity#travel, fall-flying branch (1.21.1)
        double d0 = hf$gravity(p, v.y);
        net.minecraft.world.phys.Vec3 look = p.getLookAngle();
        float f = p.getXRot() * ((float) Math.PI / 180F);
        double d1 = Math.sqrt(look.x * look.x + look.z * look.z);
        double d3 = v.horizontalDistance();
        double d4 = look.length();
        double d5 = Math.cos(f);
        d5 = d5 * d5 * Math.min(1.0, d4 / 0.4);
        net.minecraft.world.phys.Vec3 vec = v.add(0.0, d0 * (-1.0 + d5 * 0.75), 0.0);            // lift from pitch
        if (vec.y < 0.0 && d1 > 0.0) {                                                             // diving speeds up
            double d6 = vec.y * -0.1 * d5;
            vec = vec.add(look.x * d6 / d1, d6, look.z * d6 / d1);
        }
        if (f < 0.0F && d1 > 0.0) {                                                                // climbing trades speed for height
            double d10 = d3 * (double) (-net.minecraft.util.Mth.sin(f)) * 0.04;
            vec = vec.add(-look.x * d10 / d1, d10 * 3.2, -look.z * d10 / d1);
        }
        if (d1 > 0.0) vec = vec.add((look.x / d1 * d3 - vec.x) * 0.1, 0.0, (look.z / d1 * d3 - vec.z) * 0.1);
        if (!jumping && dev.porting.balance.tier.DragonDive.folds(p) && vec.length() < dev.porting.balance.tier.DragonDive.FASTEST)
            vec = vec.add(look.scale(dev.porting.balance.tier.DragonDive.PULL));                       // folded wings: height becomes speed
        p.setDeltaMovement(vec.multiply(0.99F, 0.98F, 0.99F));                                     // elytra drag
        p.fallDistance = 0.0F;
        hf$wasGliding = true;
        ci.cancel();
    }

    /** Vanilla gravity used by travel(): the gravity attribute, capped at 0.01 by Slow Falling while descending. */
    @org.spongepowered.asm.mixin.Unique
    private static double hf$gravity(Player p, double vy) {
        double g = p.getGravity();
        if (vy <= 0.0 && p.hasEffect(net.minecraft.world.effect.MobEffects.SLOW_FALLING)) g = Math.min(g, 0.01);
        return g;
    }
}
