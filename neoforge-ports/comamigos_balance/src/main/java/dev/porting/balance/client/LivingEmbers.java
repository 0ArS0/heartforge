package dev.porting.balance.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;

import java.util.WeakHashMap;

/** Nearby dragons only. Visual and audio cues use client state, no network traffic. */
final class LivingEmbers {
    private static final WeakHashMap<AbstractClientPlayer,LivingEmbers> INSTANCES = new WeakHashMap<>();
    private boolean wet, flying;
    private int airborne, lastSteam = -100, lastLanding = -100;
    private float inhale;

    private LivingEmbers(AbstractClientPlayer p) {
        wet = p.isInWaterOrBubble();
        flying = p.isFallFlying();
    }

    static float inhale(AbstractClientPlayer p) {
        LivingEmbers s = INSTANCES.get(p);
        return s==null?0:s.inhale;
    }

    static void register(IEventBus bus) {
        bus.addListener(ClientTickEvent.Post.class,e -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level==null || mc.player==null || mc.isPaused()) return;
            for (AbstractClientPlayer p:mc.level.players()) {
                if (!p.isAlive() || p.isInvisible() || p.isSpectator() || p.distanceToSqr(mc.player)>32*32) continue;
                int[] state = DraconicClient.state(p);
                if (state!=null) INSTANCES.computeIfAbsent(p,LivingEmbers::new).tick(p,state[0],mc);
            }
        });
    }

    private void tick(AbstractClientPlayer p,int brasa,Minecraft mc) {
        boolean water = p.isInWaterOrBubble(), flight = p.isFallFlying();
        boolean draw = p==mc.player && mc.screen==null && DragonBreathClient.KEY.isDown() && !water;
        inhale = Math.clamp(inhale+(draw?.018f:-.09f),0f,1f);
        int tick = p.tickCount;
        if (wet && !water && tick-lastSteam>50) {
            lastSteam=tick;
            for (int i=0;i<7;i++)
                p.level().addParticle(ParticleTypes.CLOUD,p.getRandomX(.65),p.getRandomY(),p.getRandomZ(.65),0,.045,0);
            sound(p,SoundEvents.FIRE_EXTINGUISH,.17f,1.55f);
        }
        wet=water;
        if (!flying && flight) sound(p,SoundEvents.ENDER_DRAGON_FLAP,.28f,1.25f);
        flying=flight;
        if (!p.onGround()) {
            if (flight) airborne=30;
            else if (airborne>0) airborne--;
        } else {
            if (airborne>0 && tick-lastLanding>24 && !water) {
                lastLanding=tick;
                sound(p,SoundEvents.ENDER_DRAGON_FLAP,.36f,.85f);
                for (int i=0;i<10;i++) {
                    double a=i*Math.PI/5;
                    p.level().addParticle(ParticleTypes.POOF,p.getX(),p.getY()+.1,p.getZ(),
                        .15*Math.cos(a),.025,.15*Math.sin(a));
                }
            }
            airborne=0;
        }
        if (water || draw) return;
        boolean hurt=p.getHealth()<=8;
        if (tick%(hurt?34:p.isSleeping()?88:66)!=0) return;
        Vec3 direction=p.getLookAngle();
        Vec3 nose=p.getEyePosition().add(direction.scale(.62)).add(0,-.13,0);
        boolean cold=p.getTicksFrozen()>0 || p.level().getBiome(p.blockPosition()).value().coldEnoughToSnow(p.blockPosition());
        if (cold || brasa>=2) {
            for (int side:new int[]{-1,1})
                p.level().addParticle(cold?ParticleTypes.CLOUD:ParticleTypes.SMOKE,
                    nose.x+side*.085*direction.z,nose.y,nose.z-side*.085*direction.x,
                    direction.x*.04,.02,direction.z*.04);
            if (!cold && brasa==3 && p.getRandom().nextBoolean())
                p.level().addParticle(ParticleTypes.SMALL_FLAME,nose.x,nose.y,nose.z,0,.016,0);
        }
        if (hurt || p.isSleeping()) sound(p,SoundEvents.HORSE_BREATHE,hurt?.18f:.12f,hurt?.74f:.52f);
    }

    private static void sound(AbstractClientPlayer p,net.minecraft.sounds.SoundEvent sound,float volume,float pitch) {
        if (!p.isSilent()) p.level().playLocalSound(p.getX(),p.getY(),p.getZ(),sound,SoundSource.PLAYERS,volume,pitch,false);
    }
}
