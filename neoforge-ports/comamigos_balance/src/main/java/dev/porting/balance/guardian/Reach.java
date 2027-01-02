package dev.porting.balance.guardian;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Does this blow find somebody who stands so far and so high? The movement itself is asked, with the same arithmetic as Guardian.cut, so that he never
 * spends a blow under the feet of who climbed. Every answer is kept: the movements do not change.
 */
final class Reach {
    private Reach() {}

    private static final Map<String, Boolean> KNOWN = new ConcurrentHashMap<>();

    /** From the ground, within a step of his own, he knows by heart; above and below it is measured. */
    static boolean finds(String look, Motion m, Blow b, double dist, double up) {
        int d = Mth.clamp((int) Math.round(dist * 2), 0, 50), h = Mth.clamp((int) Math.round(up * 2), -16, 24);
        return KNOWN.computeIfAbsent(look + b.clip() + d + "/" + h, k -> run(m, b, Math.max(0.6, d / 2.0), h / 2.0));
    }

    private static boolean run(Motion m, Blow b, double dist, double up) {
        Motion.Clip c = m.clip(b.clip());
        if (b.parts().isEmpty() && b.burst() == null) return loose(c, up);
        for (Motion.Event e : c.events) if (e.kind().equals("marca")) return up <= 12 && up >= -12;   // the water comes out under their own feet
        float[] s = new float[m.width], was = new float[m.width];
        float yaw = 0, stride = 1;
        Vec3 at = Vec3.ZERO, them = turned(b.face(), 0, 0, (float) dist * 16);
        AABB body = new AABB(them.x - 0.3, up, them.z - 0.3, them.x + 0.3, up + 1.8, them.z + 0.3);
        for (int tick = 1; tick <= c.length * 20; tick++) {
            float t = tick / 20f, to = c.stopped(t, false), from = c.stopped(t - 0.05f, false);
            if (t < b.aims() || b.later() != null && t > b.later()[0] && t < b.later()[1]) {
                Vec3 v = them.subtract(at);
                yaw = (float) (Mth.atan2(v.z, v.x) * Mth.RAD_TO_DEG) - 90 - (t < b.aims() ? b.face() : b.later()[2]);
            }
            if (b.step() != null && t < b.step().until()) stride = b.step().of(them.subtract(at).horizontalDistance());
            m.sample(c, from, was);
            m.sample(c, to, s);
            at = at.add(turned(yaw, s[0] - was[0], 0, s[1] - was[1]).scale(stride));
            for (Blow.Part p : b.parts()) {
                if (to < p.from() || from > p.to()) continue;
                for (int i = 0; i <= 4; i++) {
                    float u = from + (to - from) * i / 4;
                    if (u < p.from() || u > p.to()) continue;
                    m.sample(c, u, s);
                    Vec3 a = point(m, s, at, yaw, p.bone(), p.a()), z = point(m, s, at, yaw, p.other(), p.b());
                    AABB box = body.inflate(p.thick());
                    if (box.contains(a) || box.contains(z) || box.clip(a, z).isPresent()) return true;
                }
            }
            Blow.Burst q = b.burst();
            if (q != null && from < q.at() && to >= q.at() && up <= 1.2 && up >= -2.5) {
                m.sample(c, q.at(), s);
                Vec3 a = point(m, s, at, yaw, q.bone(), q.p());
                if (Math.hypot(them.x - a.x, them.z - a.z) < q.round() + 0.3) return true;
            }
        }
        return false;
    }

    /** The ones that only let something go: what comes out under their own feet finds them wherever they are, what runs over the ground does not climb. */
    private static boolean loose(Motion.Clip c, double up) {
        double most = c.name.equals("some") ? 2 : c.name.equals("sopro") ? 4 : 1.2;
        for (Motion.Event e : c.events) most = Math.max(most, switch (e.kind()) {
            case "marca" -> 12;
            case "onda", "brasa" -> 3.5;
            case "caco", "espinho" -> 2.4;
            default -> 0;
        });
        return Math.abs(up) <= most;
    }

    private static Vec3 point(Motion m, float[] s, Vec3 at, float yaw, String bone, float[] p) {
        float[] q = m.point(s, m.bone(bone), p[0], p[1], p[2]);
        return at.add(turned(yaw, q[0], q[1], q[2]));
    }

    private static Vec3 turned(float yaw, float x, float y, float z) {
        float r = yaw * Mth.DEG_TO_RAD, s = Mth.sin(r), c = Mth.cos(r);
        return new Vec3((x * c - z * s) / 16, y / 16, (x * s + z * c) / 16);
    }
}
