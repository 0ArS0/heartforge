package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Arrays;
import java.util.List;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** The shape of a statue once carved: plain numbers, drawn again as they are or painted on a small picture for the inventory. */
final class StatueShape {
    private StatueShape() {}

    static final int EACH = 8;                                 // numbers of one corner: x y z, u v, normal; four corners make a face
    static final int PICTURE = 160;                            // px across; it covers two slots by two, to see what sticks out of its own
    private static final int FINE = 2, WIDE = PICTURE * FINE;  // painted this much bigger and brought down, for soft edges

    /** A skin as numbers (ABGR, as the game keeps them). */
    record Skin(int wide, int high, int[] px) {}

    /** Something to paint: faces, where they stand, their skin and how many times it repeats. */
    record Piece(float[] faces, Matrix4f at, Skin skin, float tile) {}

    /** Writes down the corners it is given. */
    static final class Pen implements VertexConsumer {
        private float[] all = new float[EACH * 256];
        private int n = -EACH;

        @Override
        public VertexConsumer addVertex(float x, float y, float z) {
            n += EACH;
            if (n + EACH > all.length) all = Arrays.copyOf(all, all.length * 2);
            return put(0, x, y, z);
        }

        private Pen put(int at, float a, float b, float c) {
            all[n + at] = a;
            all[n + at + 1] = b;
            all[n + at + 2] = c;
            return this;
        }

        @Override
        public VertexConsumer setUv(float u, float v) {
            all[n + 3] = u;
            all[n + 4] = v;
            return this;
        }

        @Override public VertexConsumer setNormal(float x, float y, float z) { return put(5, x, y, z); }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { return this; }
        @Override public VertexConsumer setUv1(int u, int v) { return this; }
        @Override public VertexConsumer setUv2(int u, int v) { return this; }

        /** Whole faces only, without those squeezed into nothing. */
        float[] faces() {
            int face = EACH * 4, end = (n + EACH) / face * face, to = 0;
            float[] out = new float[end];
            for (int f = 0; f < end; f += face) {
                if (!(area(all, f) > 1e-10f)) continue;
                System.arraycopy(all, f, out, to, face);
                to += face;
            }
            return to == end ? out : Arrays.copyOf(out, to);
        }

        private static float area(float[] v, int f) {          // of the cross made by its two diagonals
            float ax = v[f + 16] - v[f], ay = v[f + 17] - v[f + 1], az = v[f + 18] - v[f + 2];
            float bx = v[f + 24] - v[f + 8], by = v[f + 25] - v[f + 9], bz = v[f + 26] - v[f + 10];
            float x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx;
            return x * x + y * y + z * z;
        }
    }

    /** How far from the feet (the origin) the farthest corner lies. */
    static float reach(float[] v) {
        float far = 0;
        for (int i = 0; i < v.length; i += EACH) far = Math.max(far, v[i] * v[i] + v[i + 1] * v[i + 1] + v[i + 2] * v[i + 2]);
        return (float) Math.sqrt(far);
    }

    static void draw(float[] v, float tile, Matrix4f at, Matrix3f turn, VertexConsumer to, int light) {
        float a = at.m00(), b = at.m10(), c = at.m20(), d = at.m30(), e = at.m01(), f = at.m11(), g = at.m21(), h = at.m31(),
                k = at.m02(), l = at.m12(), m = at.m22(), o = at.m32();
        Vector3f n = new Vector3f();
        for (int i = 0; i < v.length; i += EACH) {
            float x = v[i], y = v[i + 1], z = v[i + 2];
            turn.transform(v[i + 5], v[i + 6], v[i + 7], n);
            to.addVertex(a * x + b * y + c * z + d, e * x + f * y + g * z + h, k * x + l * y + m * z + o, -1, v[i + 3] * tile, v[i + 4] * tile,
                    net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY, light, n.x, n.y, n.z);
        }
    }

    // ---------------------------------------------------------------- the picture
    private static final Vector3f[] LAMPS = {lamp(0.2f, 1f, -0.7f), lamp(-0.2f, 1f, 0.7f)};

    private static Vector3f lamp(float x, float y, float z) {   // the two lights the game puts over blocks in a slot
        return new Matrix4f().rotateYXZ(1.0821041f, 3.2375858f, 0f).rotateYXZ(-0.3926991f, 2.3561945f, 0f).transformDirection(new Vector3f(x, y, z).normalize());
    }

    /** What is seen of the pieces from the front (+z), between -1 and 1, all of it inside the slot. Safe away from the drawing thread. */
    static int[] paint(List<Piece> pieces) {
        int[] out = look(pieces);
        for (int i = 0; i < 2; i++) {                           // twice: the first look may have been cut at the edge of the picture
            Matrix4f into = inside(out);
            if (into == null) break;
            pieces = pieces.stream().map(q -> new Piece(q.faces, new Matrix4f(into).mul(q.at), q.skin, q.tile)).toList();
            out = look(pieces);
        }
        return out;
    }

    /** What brings a picture that leaves its slot (the middle half) back into it, smaller only if it must be; null if it is inside. */
    private static Matrix4f inside(int[] px) {
        int x0 = PICTURE, y0 = PICTURE, x1 = 0, y1 = 0, slot = PICTURE / 4, half = PICTURE / 2;
        for (int i = 0; i < px.length; i++) if (px[i] >>> 24 > 40) {
            x0 = Math.min(x0, i % PICTURE);
            x1 = Math.max(x1, i % PICTURE + 1);
            y0 = Math.min(y0, i / PICTURE);
            y1 = Math.max(y1, i / PICTURE + 1);
        }
        if (x0 >= x1 || x0 >= slot - 2 && y0 >= slot - 2 && x1 <= PICTURE - slot + 2 && y1 <= PICTURE - slot + 2) return null;
        float left = (float) x0 / half - 1, right = (float) x1 / half - 1, top = 1 - (float) y0 / half, foot = 1 - (float) y1 / half;
        float s = Math.min(1f, 1f / Math.max(right - left, top - foot));
        return new Matrix4f().translation(back(left * s, right * s), back(foot * s, top * s), 0).scale(s);
    }

    private static float back(float from, float to) { return from < -0.5f ? -0.5f - from : to > 0.5f ? 0.5f - to : 0f; }

    private static int[] look(List<Piece> pieces) {
        int[] big = new int[WIDE * WIDE];
        float[] near = new float[WIDE * WIDE];
        Arrays.fill(near, Float.NEGATIVE_INFINITY);
        float[] p = new float[20];                              // the face on the picture: x y depth u v
        for (Piece piece : pieces) {
            float[] v = piece.faces;
            Vector3f w = new Vector3f();
            for (int f = 0; f + EACH * 4 <= v.length; f += EACH * 4) {
                for (int c = 0; c < 4; c++) {
                    int i = f + c * EACH, o = c * 5;
                    piece.at.transformPosition(v[i], v[i + 1], v[i + 2], w);
                    p[o] = (w.x + 1) * 0.5f * WIDE;
                    p[o + 1] = (1 - w.y) * 0.5f * WIDE;
                    p[o + 2] = w.z;
                    p[o + 3] = v[i + 3] * piece.tile;
                    p[o + 4] = v[i + 4] * piece.tile;
                }
                piece.at.transformDirection(v[f + 5], v[f + 6], v[f + 7], w);
                if (w.lengthSquared() > 1e-12f) w.normalize();
                float shine = Math.min(1f, 0.4f + 0.6f * (Math.max(0f, LAMPS[0].dot(w)) + Math.max(0f, LAMPS[1].dot(w))));
                half(p, 0, 5, 10, piece.skin, shine, big, near);
                half(p, 10, 15, 0, piece.skin, shine, big, near);
            }
        }
        int[] out = new int[PICTURE * PICTURE];
        for (int y = 0; y < PICTURE; y++) for (int x = 0; x < PICTURE; x++) {
            int full = 0, r = 0, g = 0, b = 0;
            for (int q = 0; q < FINE * FINE; q++) {
                int c = big[(y * FINE + q / FINE) * WIDE + x * FINE + q % FINE];
                if (c == 0) continue;
                full++;
                r += c & 255;
                g += c >> 8 & 255;
                b += c >> 16 & 255;
            }
            if (full > 0) out[y * PICTURE + x] = 255 * full / (FINE * FINE) << 24 | b / full << 16 | g / full << 8 | r / full;
        }
        return out;
    }

    private static void half(float[] p, int a, int b, int c, Skin skin, float shine, int[] big, float[] near) {
        float ax = p[a], ay = p[a + 1], bx = p[b], by = p[b + 1], cx = p[c], cy = p[c + 1];
        float all = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
        if (!(Math.abs(all) > 1e-6f)) return;                   // seen from its edge (or not a number)
        int x0 = Math.max(0, (int) Math.floor(Math.min(ax, Math.min(bx, cx)))), x1 = Math.min(WIDE - 1, (int) Math.ceil(Math.max(ax, Math.max(bx, cx))));
        int y0 = Math.max(0, (int) Math.floor(Math.min(ay, Math.min(by, cy)))), y1 = Math.min(WIDE - 1, (int) Math.ceil(Math.max(ay, Math.max(by, cy))));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f, py = y + 0.5f;
            float kb = ((px - ax) * (cy - ay) - (py - ay) * (cx - ax)) / all, kc = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / all, ka = 1 - kb - kc;
            if (ka < 0 || kb < 0 || kc < 0) continue;
            int at = y * WIDE + x;
            float z = ka * p[a + 2] + kb * p[b + 2] + kc * p[c + 2];
            if (z <= near[at]) continue;
            int u = Math.floorMod((int) Math.floor((ka * p[a + 3] + kb * p[b + 3] + kc * p[c + 3]) * skin.wide), skin.wide);
            int v = Math.floorMod((int) Math.floor((ka * p[a + 4] + kb * p[b + 4] + kc * p[c + 4]) * skin.high), skin.high);
            int s = skin.px[v * skin.wide + u];
            if (s >>> 24 < 26) continue;
            near[at] = z;
            big[at] = 0xFF000000 | (int) ((s >> 16 & 255) * shine) << 16 | (int) ((s >> 8 & 255) * shine) << 8 | (int) ((s & 255) * shine);
        }
    }
}
