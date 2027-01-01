package dev.porting.balance.guardian;

import com.mojang.logging.LogUtils;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;

/**
 * A heavy blow takes the ground from under whoever it catches: the body is thrown and rolls, limp, until it can stand again. It is the very fall the
 * Minotaur of Asterion gives, asked of that mod; without it, the blow throws and no more. Whoever has just been down is not put down again at once.
 */
final class Felled {
    /** Ticks on the ground at most (who struggles gets up sooner), and ticks of respite after it. */
    static final int DOWN = 86, RESPITE = 80;
    /** What a blow of theirs does to who is on the ground. */
    static final float MERCY = 0.5f;
    private static final Map<UUID, Long> UNTIL = new HashMap<>();
    private static Method mark, down, noFall, canSend, send;
    private static Constructor<?> impulse;
    private static CustomPacketPayload.Type<?> type;
    private static boolean sought;

    private Felled() {}

    private static boolean there() {
        if (!sought) {
            sought = true;
            if (ModList.get().isLoaded("asterion")) try {
                Class<?> net = Class.forName("net.krodark.asterion.network.ragdoll.RagdollServerNetworking"), push = Class.forName("net.krodark.asterion.network.ragdoll.RagdollImpulsePayload");
                Class<?> wire = Class.forName("net.krodark.asterion.nativeapi.fabric.api.networking.v1.ServerPlayNetworking");
                down = net.getMethod("isRagdolled", ServerPlayer.class);
                noFall = net.getMethod("suppressThrowFallDamage", ServerPlayer.class, int.class);
                canSend = wire.getMethod("canSend", ServerPlayer.class, CustomPacketPayload.Type.class);
                send = wire.getMethod("send", ServerPlayer.class, CustomPacketPayload.class);
                impulse = push.getConstructor(Vec3.class, Vec3.class, float.class);
                type = (CustomPacketPayload.Type<?>) push.getField("TYPE").get(null);
                mark = net.getMethod("markRagdolled", ServerPlayer.class, int.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                LogUtils.getLogger().warn("Heavy blows will only push: {}", e.toString());
                mark = null;
            }
        }
        return mark != null;
    }

    static boolean isDown(Player p) {
        if (!(p instanceof ServerPlayer s) || !there()) return false;
        try {
            return (boolean) down.invoke(null, s);
        } catch (ReflectiveOperationException | LinkageError e) {
            return false;
        }
    }

    /** -> false when they stay on their feet. {@code way} = where and how fast the body goes, blocks a tick. */
    static boolean fell(Player p, Vec3 from, Vec3 way, float force) {
        if (!(p instanceof ServerPlayer s) || !s.isAlive() || s.isPassenger() || !there()) return false;
        long now = s.serverLevel().getServer().getTickCount();
        UNTIL.values().removeIf(t -> t < now || t > now + DOWN + RESPITE);
        if (UNTIL.containsKey(s.getUUID()) || isDown(s)) return false;
        try {
            if (!(boolean) canSend.invoke(null, s, type)) return false;
            UNTIL.put(s.getUUID(), now + DOWN + RESPITE);
            s.setDeltaMovement(way);
            s.hurtMarked = true;
            s.resetFallDistance();
            noFall.invoke(null, s, DOWN);                                             // the blow has already been paid for; the landing is not charged
            mark.invoke(null, s, DOWN);
            if (!isDown(s)) return false;
            send.invoke(null, s, impulse.newInstance(from, way, force));
            return true;
        } catch (ReflectiveOperationException | LinkageError e) {
            LogUtils.getLogger().warn("A heavy blow could not fell: {}", e.toString());
            mark = null;
            return false;
        }
    }
}
