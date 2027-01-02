package dev.porting.balance.guardian;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * The movements of a guardian, recorded from the studio (looks3d/assar.js) with cloth, chain and bell already settled. Both sides read the same
 * record: the client draws it, the server knows from it where the weapon really is at each instant.
 * Space: px (16 = a block), x = his left, y up, z = where he looks, measured from the ground between his feet.
 * A sample is an array: root x, root z, light of the eyes, how much of him is gone, then 7 numbers for each bone (place of its pivot, turn) and 3 for each node of cloth.
 */
public final class Motion {
    /** Of the time a guard stays broken in the record, how much is lived: the same for every guardian. The fall and the getting up keep their pace. */
    static final float DOWN = 0.75f;
    public static final int ROOT_X = 0, ROOT_Z = 1, EYES = 2, GONE = 3, BONES = 4;
    private static final Map<String, Motion> READ = new HashMap<>();

    public record Event(float at, String kind, String part, float force, float stop, float x, float y, float z) {}
    public record Net(int rows, int cols, boolean ring, int pin, float[] rest, int first) {}

    public static final class Clip {
        public final String name;
        public final int index, frames;
        public final boolean loop;
        public final float length, warning, floor, openFrom, openTo, trailFrom, trailTo;
        public final Event[] events;
        private final float cut;
        private final short[] data;

        private Clip(DataInputStream in, int index, int wide) throws IOException {
            this.index = index;
            name = text(in);
            frames = in.readShort();
            loop = in.readUnsignedByte() == 1;
            float whole = in.readFloat();
            warning = in.readFloat();
            floor = in.readFloat();
            openFrom = in.readFloat();
            float opened = in.readFloat();
            openTo = name.startsWith("quebra") ? openFrom + (opened - openFrom) * DOWN : opened;
            cut = opened - openTo;
            length = whole - cut;
            trailFrom = in.readFloat();
            trailTo = in.readFloat();
            events = new Event[in.readShort()];
            for (int i = 0; i < events.length; i++) events[i] = new Event(lived(in.readFloat()), text(in), text(in), in.readFloat(), in.readFloat(), in.readFloat(), in.readFloat(), in.readFloat());
            byte[] hi = new byte[wide * frames], lo = new byte[wide * frames];
            in.readFully(hi);
            in.readFully(lo);
            data = new short[wide * frames];
            for (int k = 0, o = 0; k < wide; k++) {
                int last = 0, step = 0;
                for (int i = 0; i < frames; i++, o++) {
                    int z = (hi[o] & 255) << 8 | lo[o] & 255, d = z >>> 1 ^ -(z & 1);
                    int q = (short) (last + (i > 1 ? step : 0) + d);
                    step = i > 0 ? q - last : 0;
                    last = q;
                    data[i * wide + k] = (short) q;
                }
            }
        }

        /** From a time of the record to the time of the clock, and back: between {@code openFrom} and {@code openTo} the clock runs faster. */
        private float lived(float t) { return cut == 0 || t <= openFrom ? t : t >= openTo + cut ? t - cut : openFrom + (t - openFrom) * DOWN; }

        private float recorded(float t) { return cut == 0 || t <= openFrom ? t : t >= openTo ? t + cut : openFrom + (t - openFrom) / DOWN; }

        /**
         * The blows stop for a blink when they land, and then time catches up: this is the time of the pose for a time of the clock.
         * {@code felt}: also the stops of a blow that only happen when it finds somebody.
         */
        public float stopped(float t, boolean felt) {
            for (Event e : events) {
                if (e.stop <= 0 || t <= e.at || !felt && e.kind.equals("golpe")) continue;
                float over = t - e.at;
                if (over < e.stop) return e.at;
                if (over < e.stop * 3) return e.at + (over - e.stop) * 1.5f;
            }
            return t;
        }
    }

    public final String[] bones;
    public final float[][] pivots;
    public final Net[] nets;
    public final int nodes, width;
    private final Map<String, Clip> byName = new HashMap<>();
    public final Clip[] clips;

    private static String text(DataInputStream in) throws IOException {
        byte[] b = new byte[in.readShort()];
        in.readFully(b);
        return new String(b, java.nio.charset.StandardCharsets.UTF_8);
    }

    private Motion(DataInputStream in) throws IOException {
        if (in.readInt() != 0x48464732) throw new IOException("not a record of movements");
        if (in.readShort() != 30) throw new IOException("unexpected pace");
        bones = new String[in.readUnsignedByte()];
        pivots = new float[bones.length][3];
        for (int i = 0; i < bones.length; i++) {
            bones[i] = text(in);
            for (int k = 0; k < 3; k++) pivots[i][k] = in.readFloat();
        }
        nets = new Net[in.readUnsignedByte()];
        int n = 0;
        for (int i = 0; i < nets.length; i++) {
            int rows = in.readUnsignedByte(), cols = in.readUnsignedByte();
            boolean ring = in.readUnsignedByte() == 1;
            int pin = in.readUnsignedByte();
            float[] rest = new float[rows * cols * 3];
            for (int k = 0; k < rest.length; k++) rest[k] = in.readFloat();
            nets[i] = new Net(rows, cols, ring, pin, rest, n);
            n += rows * cols;
        }
        nodes = n;
        width = BONES + bones.length * 7 + nodes * 3;
        clips = new Clip[in.readUnsignedByte()];
        for (int i = 0; i < clips.length; i++) {
            clips[i] = new Clip(in, i, width);
            byName.put(clips[i].name, clips[i]);
        }
    }

    /** The record of this guardian; read once, when he is first needed. */
    public static synchronized Motion of(String name) {
        return READ.computeIfAbsent(name, n -> {
            try (InputStream raw = Motion.class.getResourceAsStream("/heartforge_guardians/" + n + ".pose")) {
                if (raw == null) throw new IOException("missing");
                return new Motion(new DataInputStream(new BufferedInputStream(new GZIPInputStream(raw), 1 << 16)));
            } catch (IOException e) {
                throw new IllegalStateException("Heartforge: cannot read the movements of " + n, e);
            }
        });
    }

    public Clip clip(String name) {
        Clip c = byName.get(name);
        if (c == null) throw new IllegalArgumentException(name);
        return c;
    }

    public int bone(String name) {
        for (int i = 0; i < bones.length; i++) if (bones[i].equals(name)) return i;
        throw new IllegalArgumentException(name);
    }

    public void sample(Clip c, float t, float[] out) {
        float f = Math.max(0, c.recorded(t)) * 30;
        int i, j;
        if (c.loop) {
            f %= c.frames;
            i = Math.min((int) f, c.frames - 1);
            j = (i + 1) % c.frames;
        } else {
            f = Math.min(f, c.frames - 1);
            i = (int) f;
            j = Math.min(i + 1, c.frames - 1);
        }
        float w = f - (int) f;
        int a = i * width, b = j * width;
        short[] d = c.data;
        for (int k = 0; k < 2; k++) out[k] = mix(d[a + k], d[b + k], w) / 16;
        if (c.loop && j < i) { out[0] = d[a] / 16f; out[1] = d[a + 1] / 16f; }
        out[EYES] = mix(d[a + 2], d[b + 2], w) / 256;
        out[GONE] = mix(d[a + 3], d[b + 3], w) / 1024;
        int o = BONES;
        for (int q = 0; q < bones.length; q++, o += 7) {
            boolean here = d[a + o + 1] > NOWHERE * 32, there = d[b + o + 1] > NOWHERE * 32;
            if (here != there) {
                int of = (w < 0.5f ? a : b) + o;
                for (int k = 0; k < 7; k++) out[o + k] = d[of + k] / (k < 3 ? 32f : 32000f);
                continue;
            }
            for (int k = 0; k < 3; k++) out[o + k] = mix(d[a + o + k], d[b + o + k], w) / 32;
            float s = d[a + o + 3] * (float) d[b + o + 3] + d[a + o + 4] * (float) d[b + o + 4] + d[a + o + 5] * (float) d[b + o + 5] + d[a + o + 6] * (float) d[b + o + 6] < 0 ? -1 : 1;
            turn(out, o + 3, d[a + o + 3], d[a + o + 4], d[a + o + 5], d[a + o + 6], s * d[b + o + 3], s * d[b + o + 4], s * d[b + o + 5], s * d[b + o + 6], w);
        }
        for (int e = width; o < e; o += 3) {
            float u = d[a + o + 1] > NOWHERE * 32 == d[b + o + 1] > NOWHERE * 32 ? w : w < 0.5f ? 0 : 1;
            for (int k = 0; k < 3; k++) out[o + k] = mix(d[a + o + k], d[b + o + k], u) / 32;
        }
    }

    /** from = from + (to - from) * w; the root keeps the one of {@code to}. */
    public void blend(float[] from, float[] to, float w, float[] out) {
        out[0] = to[0];
        out[1] = to[1];
        for (int k = 2; k < BONES; k++) out[k] = mix(from[k], to[k], w);
        int o = BONES;
        for (int q = 0; q < bones.length; q++, o += 7) {
            if (from[o + 1] > NOWHERE != to[o + 1] > NOWHERE) { System.arraycopy(to, o, out, o, 7); continue; }
            for (int k = 0; k < 3; k++) out[o + k] = mix(from[o + k], to[o + k], w);
            float s = from[o + 3] * to[o + 3] + from[o + 4] * to[o + 4] + from[o + 5] * to[o + 5] + from[o + 6] * to[o + 6] < 0 ? -1 : 1;
            turn(out, o + 3, from[o + 3], from[o + 4], from[o + 5], from[o + 6], s * to[o + 3], s * to[o + 4], s * to[o + 5], s * to[o + 6], w);
        }
        for (; o < width; o += 3) {
            float u = from[o + 1] > NOWHERE == to[o + 1] > NOWHERE ? w : 1;
            for (int k = 0; k < 3; k++) out[o + k] = mix(from[o + k], to[o + k], u);
        }
    }

    /** A bone (or a thread) is written this far under him while it is not there: the crows that flew, the litter left behind. It is not drawn, and nothing goes there little by little. */
    public static final float NOWHERE = -800;

    private static float mix(float a, float b, float w) { return a + (b - a) * w; }

    private static void turn(float[] out, int o, float ax, float ay, float az, float aw, float bx, float by, float bz, float bw, float w) {
        float x = mix(ax, bx, w), y = mix(ay, by, w), z = mix(az, bz, w), q = mix(aw, bw, w), l = (float) Math.sqrt(x * x + y * y + z * z + q * q);
        if (l < 1e-6f) { q = l = 1; }
        out[o] = x / l;
        out[o + 1] = y / l;
        out[o + 2] = z / l;
        out[o + 3] = q / l;
    }

    /** Where a point of the body (given as it was sculpted) is in this sample, in px from the ground between his feet. */
    public float[] point(float[] s, int bone, float x, float y, float z) {
        float[] p = pivots[bone];
        int o = BONES + bone * 7;
        x -= p[0];
        y -= p[1];
        z -= p[2];
        float qx = s[o + 3], qy = s[o + 4], qz = s[o + 5], qw = s[o + 6];
        float tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x);
        return new float[] {s[o] + x + qw * tx + qy * tz - qz * ty, s[o + 1] + y + qw * ty + qz * tx - qx * tz, s[o + 2] + z + qw * tz + qx * ty - qy * tx};
    }
}
