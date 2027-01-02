package dev.porting.balance.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.logging.LogUtils;
import dev.porting.balance.guardian.Motion;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.concurrent.CompletableFuture;
import java.util.zip.GZIPInputStream;
import net.minecraft.Util;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * The sculpted body of a guardian (looks3d/assar.py): faces that belong to one bone, grouped by bone and side, and the soft ones (cloth, skin, mane,
 * beard) that follow up to four. Twice: whole, and at half the detail for who is far and for the shadow.
 */
final class GuardianMesh {
    private static final float[][] SIDE = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};

    volatile Shape near, far;

    boolean ready() { return near != null && far != null; }

    /** Read aside: the first time he appears nothing stops. */
    static GuardianMesh read(String who) {
        GuardianMesh m = new GuardianMesh();
        CompletableFuture.runAsync(() -> {
            try (InputStream raw = GuardianMesh.class.getResourceAsStream("/heartforge_guardians/" + who + ".mesh")) {
                DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(raw), 1 << 16));
                if (in.readUnsignedByte() != 'M' || in.readUnsignedByte() != '2') throw new IOException("not a body");
                float w = in.readUnsignedShort(), h = in.readUnsignedShort();
                m.far = null;
                Shape whole = new Shape(in, w, h);
                m.far = new Shape(in, w, h);
                m.near = whole;
            } catch (IOException | RuntimeException e) {
                LogUtils.getLogger().error("Heartforge: cannot read the body of {}", who, e);
            }
        }, Util.backgroundExecutor());
        return m;
    }

    private record Group(int bone, int dir, int count, byte[] kind, float[] pos, float[] uv, float[] stay) {}

    static final class Shape {
        private final Group[] groups;
        private final int soft;
        private final byte[] kind, bone;
        private final float[] pos, uv, stay, weight, normal;

        Shape(DataInputStream in, float w, float h) throws IOException {
            groups = new Group[in.readUnsignedShort()];
            for (int g = 0; g < groups.length; g++) {
                int b = in.readUnsignedByte(), d = in.readUnsignedByte(), n = in.readInt();
                byte[] k = new byte[n];
                float[] p = new float[n * 12], t = new float[n * 8], s = new float[n];
                for (int i = 0; i < n; i++) {
                    k[i] = in.readByte();
                    face(in, p, i * 12, t, i * 8, w, h);
                    s[i] = stays(p, i * 12);
                }
                groups[g] = new Group(b, d, n, k, p, t, s);
            }
            soft = in.readInt();
            kind = new byte[soft];
            bone = new byte[soft * 16];
            pos = new float[soft * 12];
            uv = new float[soft * 8];
            stay = new float[soft];
            weight = new float[soft * 16];
            normal = new float[soft * 3];
            for (int i = 0; i < soft; i++) {
                kind[i] = in.readByte();
                System.arraycopy(SIDE[in.readUnsignedByte()], 0, normal, i * 3, 3);
                face(in, pos, i * 12, uv, i * 8, w, h);
                stay[i] = stays(pos, i * 12);
                in.readFully(bone, i * 16, 16);
                for (int c = 0; c < 4; c++) {
                    float sum = 0;
                    for (int k = 0; k < 4; k++) sum += weight[i * 16 + c * 4 + k] = in.readUnsignedByte();
                    for (int k = 0; k < 4; k++) weight[i * 16 + c * 4 + k] /= Math.max(1, sum);
                }
            }
        }

        private static void face(DataInputStream in, float[] p, int o, float[] t, int u, float w, float h) throws IOException {
            for (int k = 0; k < 12; k++) p[o + k] = in.readShort() / 4f;
            for (int k = 0; k < 8; k += 2) {
                t[u + k] = in.readUnsignedShort() / w;
                t[u + k + 1] = in.readUnsignedShort() / h;
            }
        }

        /** How long this face stays when he comes undone: from the ground up, unevenly. */
        private static float stays(float[] p, int o) {
            float x = (p[o] + p[o + 6]) / 2, y = (p[o + 1] + p[o + 7]) / 2, z = (p[o + 2] + p[o + 8]) / 2;
            double s = Math.sin(Math.floor(x / 2) * 12.9898 + Math.floor(y / 2) * 78.233 + Math.floor(z / 2) * 37.719) * 43758.5453;
            return (float) (s - Math.floor(s)) * 0.34f + y / 112 * 0.9f + 0.02f;
        }

        /**
         * bones: 12 numbers for each (turn by rows, with its place at the end of each row), in his own space. eye: where who looks is in that space, or null
         * to draw every side. eyes: light of what shines in him; gone: how much of him is no more; only: the bones that go, when not all of him does.
         */
        void draw(VertexConsumer out, Matrix4f at, Matrix3f turn, float[] bones, Vector3f eye, int light, int overlay, float eyes, float gone, boolean fire, boolean[] only) {
            float all = gone <= 0.001f ? -1 : gone * 1.35f;
            float e = Mth.clamp(eyes, 0, 1.25f);
            int glow = 0xFF000000 | (int) (255 * Math.min(1, 0.22f + 0.78f * e)) * 0x010101;
            int hot = fire ? 0xFFFFD9A0 : 0xFFB8FFF0;
            float[] m = new float[12];
            float a00 = at.m00(), a01 = at.m10(), a02 = at.m20(), a03 = at.m30(), a10 = at.m01(), a11 = at.m11(), a12 = at.m21(), a13 = at.m31(), a20 = at.m02(), a21 = at.m12(), a22 = at.m22(), a23 = at.m32();
            Vector3f n = new Vector3f();
            for (Group g : groups) {
                int b = g.bone * 12;
                float cut = only == null || only[g.bone] ? all : -1;
                float r00 = bones[b], r01 = bones[b + 1], r02 = bones[b + 2], tx = bones[b + 3], r10 = bones[b + 4], r11 = bones[b + 5], r12 = bones[b + 6], ty = bones[b + 7],
                        r20 = bones[b + 8], r21 = bones[b + 9], r22 = bones[b + 10], tz = bones[b + 11];
                if (r00 == 0 && r11 == 0 && r22 == 0 && r01 == 0 && r02 == 0 && r12 == 0) continue;      // it is not there
                int axis = g.dir >> 1;
                float sign = (g.dir & 1) == 0 ? 1 : -1, see = 0;
                if (eye != null) {                                                // the eye seen from the bone, along the side these faces look to
                    float ex = eye.x - tx, ey = eye.y - ty, ez = eye.z - tz;
                    see = bones[b + axis] * ex + bones[b + 4 + axis] * ey + bones[b + 8 + axis] * ez;
                }
                m[0] = a00 * r00 + a01 * r10 + a02 * r20; m[1] = a00 * r01 + a01 * r11 + a02 * r21; m[2] = a00 * r02 + a01 * r12 + a02 * r22; m[3] = a00 * tx + a01 * ty + a02 * tz + a03;
                m[4] = a10 * r00 + a11 * r10 + a12 * r20; m[5] = a10 * r01 + a11 * r11 + a12 * r21; m[6] = a10 * r02 + a11 * r12 + a12 * r22; m[7] = a10 * tx + a11 * ty + a12 * tz + a13;
                m[8] = a20 * r00 + a21 * r10 + a22 * r20; m[9] = a20 * r01 + a21 * r11 + a22 * r21; m[10] = a20 * r02 + a21 * r12 + a22 * r22; m[11] = a20 * tx + a21 * ty + a22 * tz + a23;
                turn.transform(n.set(bones[b + axis] * sign, bones[b + 4 + axis] * sign, bones[b + 8 + axis] * sign)).normalize();
                float[] p = g.pos, t = g.uv;
                for (int i = 0, o = 0, u = 0; i < g.count; i++, o += 12, u += 8) {
                    if (eye != null && (see - p[o + axis]) * sign <= 0) continue;
                    int k = g.kind[i], colour = k == 2 ? glow : 0xFFFFFFFF, lit = k == 2 ? LightTexture.FULL_BRIGHT : light, over = overlay;
                    if (cut > 0 && k != 3) {
                        float left = g.stay[i] - cut;
                        if (left < 0) continue;
                        if (left < 0.05f) { colour = hot; lit = LightTexture.FULL_BRIGHT; }
                    }
                    for (int c = 0; c < 4; c++) {
                        float x = p[o + c * 3], y = p[o + c * 3 + 1], z = p[o + c * 3 + 2];
                        out.addVertex(m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7], m[8] * x + m[9] * y + m[10] * z + m[11], colour, t[u + c * 2], t[u + c * 2 + 1], over, lit, n.x, n.y, n.z);
                    }
                }
            }
            float[] q = new float[12];
            for (int i = 0; i < soft; i++) {
                int k = kind[i], colour = k == 2 ? glow : 0xFFFFFFFF, lit = k == 2 ? LightTexture.FULL_BRIGHT : light;
                float cut = only == null || only[bone[i * 16] & 255] ? all : -1;
                if (cut > 0 && k != 3) {
                    float left = stay[i] - cut;
                    if (left < 0) continue;
                    if (left < 0.05f) { colour = hot; lit = LightTexture.FULL_BRIGHT; }
                }
                for (int c = 0; c < 4; c++) {
                    float x = pos[i * 12 + c * 3], y = pos[i * 12 + c * 3 + 1], z = pos[i * 12 + c * 3 + 2], sx = 0, sy = 0, sz = 0;
                    for (int j = i * 16 + c * 4, end = j + 4; j < end; j++) {
                        float w = weight[j];
                        if (w == 0) continue;
                        int b = (bone[j] & 255) * 12;
                        sx += w * (bones[b] * x + bones[b + 1] * y + bones[b + 2] * z + bones[b + 3]);
                        sy += w * (bones[b + 4] * x + bones[b + 5] * y + bones[b + 6] * z + bones[b + 7]);
                        sz += w * (bones[b + 8] * x + bones[b + 9] * y + bones[b + 10] * z + bones[b + 11]);
                    }
                    q[c * 3] = sx;
                    q[c * 3 + 1] = sy;
                    q[c * 3 + 2] = sz;
                }
                float ux = q[6] - q[0], uy = q[7] - q[1], uz = q[8] - q[2], vx = q[9] - q[3], vy = q[10] - q[4], vz = q[11] - q[5];   // across the two diagonals
                float nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = nx * nx + ny * ny + nz * nz;
                if (l < 1e-9f) continue;
                if (eye != null && nx * (eye.x - q[0]) + ny * (eye.y - q[1]) + nz * (eye.z - q[2]) <= 0) continue;
                turn.transform(n.set(nx, ny, nz)).normalize();
                for (int c = 0; c < 4; c++) {
                    float x = q[c * 3], y = q[c * 3 + 1], z = q[c * 3 + 2];
                    out.addVertex(a00 * x + a01 * y + a02 * z + a03, a10 * x + a11 * y + a12 * z + a13, a20 * x + a21 * y + a22 * z + a23, colour, uv[i * 8 + c * 2], uv[i * 8 + c * 2 + 1], overlay, lit, n.x, n.y, n.z);
                }
            }
        }
    }

    // ---- from the recorded pose to the bones of the drawing ---------------------------------------------------------------------------------------------

    static void bones(Motion m, float[] s, float look, float tilt, float[] out) {
        int head = java.util.Arrays.asList(m.bones).indexOf("head"), jaw = -1, o = Motion.BONES + Math.max(0, head) * 7;       // two of the last ones have no neck to turn
        float hx = s[o], hy = s[o + 1], hz = s[o + 2], ly = -look * Mth.DEG_TO_RAD, lx = tilt * Mth.DEG_TO_RAD;
        float[] t = turn(ly, lx);
        for (int b = 0; b < m.bones.length; b++) if (m.bones[b].equals("jaw") && java.util.Arrays.asList(m.bones).contains("litter")) jaw = b;
        for (int b = 0; b < m.bones.length; b++) {
            int i = Motion.BONES + b * 7, k = b * 12;
            if (s[i + 1] < Motion.NOWHERE) { java.util.Arrays.fill(out, k, k + 12, 0); continue; }
            matrix(s[i + 3], s[i + 4], s[i + 5], s[i + 6], out, k);
            if (b == head) multiply(t, out, k);
            if (b == jaw) {                                                       // goes with the head it hangs from
                multiply(t, out, k);
                float x = s[i] - hx, y = s[i + 1] - hy, z = s[i + 2] - hz;
                float[] q = m.pivots[b], at = {hx + t[0] * x + t[1] * y + t[2] * z, hy + t[3] * x + t[4] * y + t[5] * z, hz + t[6] * x + t[7] * y + t[8] * z};
                for (int r = 0; r < 3; r++) out[k + r * 4 + 3] = at[r] - (out[k + r * 4] * q[0] + out[k + r * 4 + 1] * q[1] + out[k + r * 4 + 2] * q[2]);
                continue;
            }
            float[] p = m.pivots[b];
            for (int r = 0; r < 3; r++) out[k + r * 4 + 3] = s[i + r] - (out[k + r * 4] * p[0] + out[k + r * 4 + 1] * p[1] + out[k + r * 4 + 2] * p[2]);
        }
        int at = Motion.BONES + m.bones.length * 7;
        float[] p = new float[m.nodes * 3];
        System.arraycopy(s, at, p, 0, p.length);
        float[] f = new float[9], g = new float[9];
        for (Motion.Net n : m.nets) {
            if (n.pin() == head) for (int i = 0; i < n.rows() * n.cols(); i++) {  // what hangs from the head turns with it, less and less as it goes down
                int a = (n.first() + i) * 3;
                float w = 1 - 0.75f * (i / n.cols()) / Math.max(1, n.rows() - 1), x = p[a] - hx, y = p[a + 1] - hy, z = p[a + 2] - hz;
                p[a] += w * (t[0] * x + t[1] * y + t[2] * z - x);
                p[a + 1] += w * (t[3] * x + t[4] * y + t[5] * z - y);
                p[a + 2] += w * (t[6] * x + t[7] * y + t[8] * z - z);
            }
            int pin = n.pin() * 12;
            if (p[n.first() * 3 + 1] < Motion.NOWHERE) { java.util.Arrays.fill(out, (m.bones.length + n.first()) * 12, (m.bones.length + n.first() + n.rows() * n.cols()) * 12, 0); continue; }
            for (int i = 0; i < n.rows() * n.cols(); i++) {
                frame(n, p, n.first() * 3, i, out[pin], out[pin + 4], out[pin + 8], f);
                frame(n, n.rest(), 0, i, 1, 0, 0, g);
                int k = (m.bones.length + n.first() + i) * 12, a = (n.first() + i) * 3;
                float[] rest = n.rest();
                for (int r = 0; r < 3; r++) {
                    float sum = 0;
                    for (int c = 0; c < 3; c++) {
                        float v = f[r * 3] * g[c * 3] + f[r * 3 + 1] * g[c * 3 + 1] + f[r * 3 + 2] * g[c * 3 + 2];
                        out[k + r * 4 + c] = v;
                        sum += v * rest[i * 3 + c];
                    }
                    out[k + r * 4 + 3] = p[a + r] - sum;
                }
            }
        }
    }

    /** How the cloth is turned at a node: along it, and across it. By rows. */
    private static void frame(Motion.Net n, float[] p, int o, int i, float sx, float sy, float sz, float[] out) {
        int cols = n.cols(), r = i / cols, c = i % cols, a = o + (Math.max(0, r - 1) * cols + c) * 3, b = o + (Math.min(n.rows() - 1, r + 1) * cols + c) * 3, l = c - 1, e = c + 1;
        if (n.ring()) {
            if (l < 0) l = cols - 2;
            if (e >= cols) e = 1;
        }
        float yx = p[a] - p[b], yy = p[a + 1] - p[b + 1], yz = p[a + 2] - p[b + 2], q = len(yx, yy, yz);
        yx /= q; yy /= q; yz /= q;
        if (cols > 1) {
            int u = o + (r * cols + Math.min(cols - 1, e)) * 3, v = o + (r * cols + Math.max(0, l)) * 3;
            sx = p[u] - p[v];
            sy = p[u + 1] - p[v + 1];
            sz = p[u + 2] - p[v + 2];
        }
        float d = sx * yx + sy * yy + sz * yz;
        sx -= yx * d; sy -= yy * d; sz -= yz * d;
        q = len(sx, sy, sz);
        sx /= q; sy /= q; sz /= q;
        out[0] = sx; out[3] = sy; out[6] = sz;
        out[1] = yx; out[4] = yy; out[7] = yz;
        out[2] = sy * yz - sz * yy; out[5] = sz * yx - sx * yz; out[8] = sx * yy - sy * yx;
    }

    private static float len(float x, float y, float z) { return Math.max(1e-6f, Mth.sqrt(x * x + y * y + z * z)); }

    private static float[] turn(float y, float x) {
        float cy = Mth.cos(y), sy = Mth.sin(y), cx = Mth.cos(x), sx = Mth.sin(x);
        return new float[] {cy, sy * sx, sy * cx, 0, cx, -sx, -sy, cy * sx, cy * cx};
    }

    private static void matrix(float x, float y, float z, float w, float[] m, int o) {
        m[o] = 1 - 2 * (y * y + z * z); m[o + 1] = 2 * (x * y - z * w); m[o + 2] = 2 * (x * z + y * w);
        m[o + 4] = 2 * (x * y + z * w); m[o + 5] = 1 - 2 * (x * x + z * z); m[o + 6] = 2 * (y * z - x * w);
        m[o + 8] = 2 * (x * z - y * w); m[o + 9] = 2 * (y * z + x * w); m[o + 10] = 1 - 2 * (x * x + y * y);
    }

    private static void multiply(float[] t, float[] m, int o) {
        for (int c = 0; c < 3; c++) {
            float a = m[o + c], b = m[o + 4 + c], d = m[o + 8 + c];
            m[o + c] = t[0] * a + t[1] * b + t[2] * d;
            m[o + 4 + c] = t[3] * a + t[4] * b + t[5] * d;
            m[o + 8 + c] = t[6] * a + t[7] * b + t[8] * d;
        }
    }
}
