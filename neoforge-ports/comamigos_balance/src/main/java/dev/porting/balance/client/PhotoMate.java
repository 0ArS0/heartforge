package dev.porting.balance.client;

import com.mojang.authlib.GameProfile;
import dev.porting.balance.guardian.Guardian;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;

/**
 * Only for {@link PhotoRig}: somebody else in the fight, made by the step "mate name angle blocks harm life". Stands at that side of the nearest guardian
 * (angle of the world), walks after him, hits him once a second. Nobody sees them in the pictures: the game draws only who has come in by the door.
 */
final class PhotoMate extends FakePlayer {
    private final float angle, far, harm;
    private int ticks, fallen;

    private PhotoMate(ServerLevel level, String name, float angle, float far, float harm, float life) {
        super(level, new GameProfile(UUID.nameUUIDFromBytes(name.getBytes(StandardCharsets.UTF_8)), name));
        this.angle = angle;
        this.far = far;
        this.harm = harm;
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(life);
        setHealth(life);
    }

    static void join(ServerLevel level, Vec3 by, String line) {
        String[] q = line.split(" ");
        PhotoMate m = new PhotoMate(level, q[0], Float.parseFloat(q[1]), Float.parseFloat(q[2]), Float.parseFloat(q[3]), Float.parseFloat(q[4]));
        m.setPos(by);
        level.addNewPlayer(m);
    }

    static void leave(ServerLevel level) {
        for (var p : java.util.List.copyOf(level.players())) if (p instanceof PhotoMate) level.removePlayerImmediately(p, RemovalReason.DISCARDED);
    }

    @Override public boolean isInvulnerableTo(DamageSource source) { return false; }

    @Override public boolean hurt(DamageSource source, float amount) {
        try {                                                                     // who has just come in is not hurt for 3 s, and nothing here counts them
            var f = net.minecraft.server.level.ServerPlayer.class.getDeclaredField("spawnInvulnerableTime");
            f.setAccessible(true);
            f.setInt(this, 0);
        } catch (ReflectiveOperationException e) { return false; }
        return super.hurt(source, amount);
    }

    @Override public void tick() {
        ticks++;
        if (invulnerableTime > 0) invulnerableTime--;
        if (!isAlive()) {
            if (++fallen > 100) { fallen = 0; deathTime = 0; setHealth(getMaxHealth()); }
            return;
        }
        var near = level().getEntitiesOfClass(Guardian.class, getBoundingBox().inflate(60));
        if (near.isEmpty()) return;
        Guardian g = near.getFirst();
        Vec3 to = g.position().add(-Mth.sin(angle * Mth.DEG_TO_RAD) * far, 0, Mth.cos(angle * Mth.DEG_TO_RAD) * far), way = to.subtract(position());
        double d = way.horizontalDistance();
        if (d > 0.3) setPos(position().add(new Vec3(way.x, 0, way.z).scale(Math.min(1, 0.24 / d))).with(net.minecraft.core.Direction.Axis.Y, g.getY()));
        if (harm > 0 && ticks % 20 == 0 && d < 1.5) {
            g.invulnerableTime = 0;
            g.hurt(damageSources().playerAttack(this), harm);
        }
    }
}
