package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Mergulho, for the wings that beat (Ápice on): crouching in flight folds them and height becomes speed (the movement itself is in
 * FlightCapabilityMixin, on his own game). From Dragão da Montanha on, keeping them folded to the ground is the Pouso devastador:
 * paid with Fogo Interior, hurts little, breaks nothing.
 */
public final class DragonDive {
    private DragonDive() {}

    /** Folded wings: the extra pull along the look, and the speed (blocks a tick) past which it stops pulling. */
    public static final double PULL = 0.07, FASTEST = 2.6;
    public static final float STEEP = 20f;                                      // looking down at least this much
    static final double DROP = 12, FULL_DROP = 40, RADIUS = 3;
    static final float LEAST = 2f, MOST = 6f, FIRE = 20f;
    static final int REST = 240;

    private static final class Fall { double top, y, speed; boolean flying, folded; long ready; }

    private static final Map<UUID, Fall> FALLS = new HashMap<>();

    public static boolean folds(Player p) { return p.isShiftKeyDown() && p.getXRot() >= STEEP && WingLoad.dragonFlight(p); }

    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> FALLS.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) if (WingLoad.dragonFlight(p)) tick(p);
        });
    }

    private static void tick(ServerPlayer p) {
        Fall f = FALLS.computeIfAbsent(p.getUUID(), k -> new Fall());
        double y = p.getY();
        boolean fly = LineageTrials.winged(p);
        if (f.flying && f.folded && p.onGround() && f.top - y >= DROP && f.speed > 0.7) land(p, f, f.top - y);
        if (!fly || p.onGround() || !p.isShiftKeyDown() || y > f.y + 0.05 || !f.folded) f.top = y;   // the height that counts is the one given up with folded wings
        f.folded = fly && !p.onGround() && p.isShiftKeyDown();
        if (f.folded && f.y - y > 1.1 && p.tickCount % 2 == 0)
            p.serverLevel().sendParticles(ParticleTypes.CLOUD, p.getX(), y + 0.8, p.getZ(), 2, 0.5, 0.2, 0.5, 0.01);
        f.flying = fly && !p.onGround();
        f.speed = f.y - y;
        f.y = y;
    }

    private static boolean foe(ServerPlayer p, LivingEntity e) {
        if (e == p || !e.isAlive() || e.isSpectator() || p.isAlliedTo(e) || e instanceof OwnableEntity o && o.getOwnerUUID() != null) return false;
        return e instanceof Player o ? p.canHarmPlayer(o) && !o.isCreative() : e instanceof Enemy || e instanceof Mob m && m.getTarget() == p;
    }

    private static void land(ServerPlayer p, Fall f, double drop) {
        long now = p.serverLevel().getGameTime();
        if (LineageMemories.stage(p) < 4 || now < f.ready) return;
        if (!DragonBreath.spendMix(p, FIRE)) {
            p.displayClientMessage(Component.translatable("comamigos_balance.dragon.land_fire", (int) FIRE), true);
            return;
        }
        f.ready = now + REST;
        ServerLevel l = p.serverLevel();
        float hurt = damage(drop);
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(RADIUS, 1.5, RADIUS), e -> foe(p, e))) {
            Vec3 d = e.position().subtract(p.position());
            if (d.horizontalDistance() > RADIUS + e.getBbWidth() / 2) continue;
            e.hurt(p.damageSources().playerAttack(p), hurt);
            e.knockback(0.8, -d.x, -d.z);
            e.setDeltaMovement(e.getDeltaMovement().add(0, 0.3 * (1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE)), 0));
            e.hurtMarked = true;
        }
        var ground = p.getBlockStateOn();
        if (!ground.isAir()) for (int i = 0; i < 48; i++) {                       // the dust runs out in a ring
            double a = i * Math.PI / 24;
            l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), p.getX() + Math.cos(a) * 1.2, p.getY() + 0.15, p.getZ() + Math.sin(a) * 1.2, 0,
                    Math.cos(a), 0.35, Math.sin(a), 1.6);
            if (i % 3 == 0) l.sendParticles(ParticleTypes.FLAME, p.getX(), p.getY() + 0.2, p.getZ(), 0, Math.cos(a), 0.08, Math.sin(a), 0.28);
        }
        l.playSound(null, p.blockPosition(), SoundEvents.MACE_SMASH_GROUND_HEAVY, SoundSource.PLAYERS, 1f, 0.8f);
        p.displayClientMessage(Component.translatable("comamigos_balance.dragon.land"), true);
    }

    /** 2 at 12 blocks, 6 from 40 on. */
    static float damage(double drop) { return Mth.lerp((float) Mth.clamp((drop - DROP) / (FULL_DROP - DROP), 0, 1), LEAST, MOST); }
}
