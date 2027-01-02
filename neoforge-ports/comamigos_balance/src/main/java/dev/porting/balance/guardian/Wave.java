package dev.porting.balance.guardian;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Something that leaves a guardian and runs over the ground: the toll of the bell, a ring of fire, the embers that come off the blade. Both sides
 * make the same one from the same instant of the movement: the server asks whom it finds, the client draws it. Who is in the air when it passes feels nothing.
 */
public final class Wave {
    public final boolean fire, cold;
    public final double x, y, z;
    public final Vec3 way;                                                        // null: all around
    public float last, r;
    private final float speed, far;
    final float harm;
    final Set<UUID> struck = new HashSet<>();

    private Wave(boolean fire, boolean cold, Vec3 at, Vec3 way, float r, float speed, float far, float harm) {
        this.fire = fire;
        this.cold = cold;
        x = at.x;
        y = at.y;
        z = at.z;
        this.way = way;
        this.r = last = r;
        this.speed = speed;
        this.far = far;
        this.harm = harm;
    }

    /** What this instant of a movement lets loose, if it lets anything. */
    public static List<Wave> of(Guardian g, Motion.Event e) {
        Vec3 here = g.position();
        return switch (e.kind()) {
            case "onda" -> List.of(new Wave(false, false, here, null, 0.3f, 9, 18, 0.9f));
            case "onda2" -> g.second() ? List.of(new Wave(false, false, here, null, 0.3f, 9, 14, 0.7f)) : List.of();      // the bell on the water: only once the water has come with him
            case "roda" -> List.of(new Wave(true, false, here.add(g.turned(e.x(), 0, e.z())), null, 0.5f, 10.3f, 1.9f + 8.1f * e.force(), 0.6f));
            case "brasa" -> {
                float[] to = e.force() < 0.5f ? new float[] {-44, -22, 0, 22, 44} : new float[] {-33, -11, 11, 33};
                List<Wave> all = new java.util.ArrayList<>();
                for (float a : to) all.add(new Wave(true, false, here, g.turned((float) Math.sin(Math.toRadians(a)) * 16, 0, (float) Math.cos(Math.toRadians(a)) * 16), 3.9f, 14.4f, 19, 0.7f));
                yield all;
            }
            case "nevasca" -> List.of(new Wave(false, true, here, null, 1.2f, 13, 11.5f, 0.9f));
            case "batida" -> List.of(new Wave(false, false, here, null, 2.4f, 8.5f, 11 + 4 * e.force(), 0.55f * Math.max(0.8f, e.force())));       // the heart of the forge: the ground jumps with it
            case "martelo" -> {
                if (g.kind != Guardian.Kind.EMBER && g.kind != Guardian.Kind.BARE) yield List.of();
                Vec3 at = g.position().add(g.turned(e.x(), 0, e.z()));
                List<Wave> all = new java.util.ArrayList<>();
                for (float a : new float[] {-30, 0, 30}) all.add(new Wave(true, false, at, g.turned((float) Math.sin(Math.toRadians(a)) * 16, 0, (float) Math.cos(Math.toRadians(a)) * 16), 1.2f, 12, 15, 0.6f));
                yield all;
            }
            case "pisa" -> g.kind == Guardian.Kind.SKY ? List.of(new Wave(false, false, g.spot(e), null, 0.5f, 9.5f, 8, 0.55f)) : List.of();
            case "desaba" -> g.kind == Guardian.Kind.SKY || g.kind == Guardian.Kind.FREE ? List.of(new Wave(false, false, g.spot(e), null, 1.4f, 10, 4 + 4 * e.force(), 0.55f)) : g.king() ? List.of(new Wave(false, false, here.add(g.turned(0, 0, 44)), null, 1.6f, 11, 9.5f, 0.55f)) : List.of();    // the litter falls on its front: the sand runs
            case "estoura" -> List.of(new Wave(false, false, here, null, 5.5f, 12, 13, 0.6f));
            default -> List.of();
        };
    }

    /** Once her heart is out it does not stop: every two seconds of the world, on both sides. */
    public static Wave beat(Guardian g) { return new Wave(false, false, g.position(), null, 2.4f, 8, 11, 0.4f); }

    /** A twentieth of a second of it; false when it is over. */
    public boolean step(Level level) {
        last = r;
        r += speed / 20;
        if (r > far) return false;
        if (way == null) return true;
        BlockPos at = BlockPos.containing(x + way.x * r, y + 1.1, z + way.z * r);  // a wall puts it out
        return level.getBlockState(at).getCollisionShape(level, at).isEmpty();
    }

    boolean finds(Vec3 p) {
        double dx = p.x - x, dz = p.z - z;
        if (Math.abs(p.y - y) > 3.5) return false;
        if (way == null) {
            double d = Math.sqrt(dx * dx + dz * dz);
            return d <= r + 0.5 && d >= last - 0.25;
        }
        double along = dx * way.x + dz * way.z, across = dx * way.z - dz * way.x;
        return along <= r + 0.5 && along >= last - 0.3 && Math.abs(across) < 1.1;
    }
}
