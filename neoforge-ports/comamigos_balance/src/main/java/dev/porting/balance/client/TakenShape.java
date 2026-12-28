package dev.porting.balance.client;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.zip.GZIPInputStream;

/**
 * The shape of the taken hearts, with nothing of the game in it: reads the sculptures (looks3d/coracoes_jogo.py), grows the hearts of one
 * chest into each other, pushes them out through the ribs, shades them, and turns the voxels into faces and a picture. Repeats
 * coracoes.fused and coracoes_peito.swell / sunk; "coracoes_jogo.py --prova" compares the two voxel by voxel.
 * A volume has 64 voxels a side, x then y then z, y up, front = +z; the drawing measures 32 units.
 */
public final class TakenShape {
    private TakenShape() {}

    static final int N = 64, SOLID = 1, SHINE = 2, SINEW = 3, K0 = 28;
    private static final int ALL = N * N * N, WIDE = 256;
    private static final double UNIT = 0.5, SCALE = 0.196, THIN = 0.165, CY = 1.9, BACK = -2, BULGE = 9;
    private static final double[] DARK = {6, 4, 11};
    private static final double[] RIB_Y = {3.9, 2.5, 1.1, -0.2}, RIB = {1.5, 1.0, 1.3, 0.8}, WORN = {1.0, 1.1, 0.7, 0.35};

    /** what: 0 air, SOLID, SHINE or SINEW. rgb: three numbers for each voxel, also a little way under the skin. */
    static final class Vol {
        final byte[] what = new byte[ALL];
        final float[] rgb = new float[ALL * 3];
    }

    /** Faces: 4 corners (x y z u v) and the normal, 23 numbers each; the "bright" ones shine over them. Pictures: ARGB, WIDE across. */
    public record Mesh(float[] faces, int count, float[] bright, int brightCount, int[] picture, int[] glow, int high, int glowHigh) {
        public static final int EACH = 23, ACROSS = WIDE;
    }

    static int at(int x, int y, int z) {
        return (x * N + y) * N + z;
    }

    // ---------------------------------------------------------------- reading
    static Vol read(InputStream in) throws IOException {
        Vol v = new Vol();
        try (DataInputStream d = new DataInputStream(new GZIPInputStream(in))) {
            int[][] pal = new int[d.readUnsignedByte() + 1][4];
            for (int[] c : pal) for (int i = 0; i < 4; i++) c[i] = d.readUnsignedByte();
            byte[] bits = new byte[ALL / 8];
            d.readFully(bits);
            for (int i = 0; i < ALL; i++) v.what[i] = (byte) (bits[i >> 3] >> 7 - (i & 7) & 1);
            boolean[] known = skin(v.what);
            for (int i = 0; i < ALL; i++) if (known[i]) {
                int[] c = pal[d.readUnsignedByte()];
                if (c[3] != 0) v.what[i] = SHINE;
                for (int q = 0; q < 3; q++) v.rgb[i * 3 + q] = c[q];
            }
            spread(v, known);
        }
        return v;
    }

    /** Solid voxels open to the air on some side. */
    static boolean[] skin(byte[] what) {
        boolean[] s = new boolean[ALL];
        for (int x = 0, i = 0; x < N; x++) for (int y = 0; y < N; y++) for (int z = 0; z < N; z++, i++)
            s[i] = what[i] != 0 && (x == 0 || y == 0 || z == 0 || x == N - 1 || y == N - 1 || z == N - 1 || what[i - 1] == 0 || what[i + 1] == 0
                    || what[i - N] == 0 || what[i + N] == 0 || what[i - N * N] == 0 || what[i + N * N] == 0);
        return s;
    }

    /** The colours of the skin carried a little way in and out of it (12 voxels); deeper it is dark meat. */
    private static void spread(Vol v, boolean[] known) {
        int[] step = {1, -1, N, -N, N * N, -N * N}, edge = new int[ALL];
        int n = 0;
        for (int i = 0; i < ALL; i++) if (known[i]) edge[n++] = i;
        for (int round = 0; round < 12; round++) {
            int[] next = new int[ALL];
            boolean[] taken = new boolean[ALL];
            int m = 0;
            for (int e = 0; e < n; e++) for (int d = 0; d < 6; d++) {
                int j = beside(edge[e], d, step);
                if (j < 0 || known[j] || taken[j]) continue;
                taken[j] = true;
                next[m++] = j;
            }
            for (int e = 0; e < m; e++) {
                int i = next[e], c = 0;
                float r = 0, g = 0, b = 0;
                boolean shine = v.what[i] != 0;
                for (int d = 0; d < 6; d++) {
                    int j = beside(i, d, step);
                    if (j < 0 || !known[j]) continue;
                    c++;
                    r += v.rgb[j * 3];
                    g += v.rgb[j * 3 + 1];
                    b += v.rgb[j * 3 + 2];
                    shine &= v.what[j] == SHINE;
                }
                v.rgb[i * 3] = r / c;
                v.rgb[i * 3 + 1] = g / c;
                v.rgb[i * 3 + 2] = b / c;
                if (shine) v.what[i] = SHINE;                  // what shines does so all the way in: a furrow in it still shines
            }
            for (int e = 0; e < m; e++) known[next[e]] = true;
            edge = next;
            n = m;
        }
        for (int i = 0; i < ALL; i++) if (!known[i]) {
            v.rgb[i * 3] = 60;
            v.rgb[i * 3 + 1] = 7;
            v.rgb[i * 3 + 2] = 11;
        }
    }

    private static int beside(int i, int d, int[] step) {
        int c = d < 2 ? i % N : d < 4 ? i / N % N : i / (N * N);
        return (d & 1) == 0 ? c == N - 1 ? -1 : i + step[d] : c == 0 ? -1 : i + step[d];
    }

    // ---------------------------------------------------------------- growing into each other
    private static double ripple(double x, double y, double z, double size) {
        x /= size;
        y /= size;
        z /= size;
        long i = (long) Math.floor(x), j = (long) Math.floor(y), k = (long) Math.floor(z);
        double a = ease(x - i), b = ease(y - j), c = ease(z - k), v = 0;
        for (int dx = 0; dx < 2; dx++) for (int dy = 0; dy < 2; dy++) for (int dz = 0; dz < 2; dz++) {
            long h = (i + dx) * 374761393L + (j + dy) * 668265263L + (k + dz) * 1440670441L & 0xffffffffL;
            h = (h ^ h >> 13) * 1274126177L & 0xffffffffL;
            v += (dx == 1 ? a : 1 - a) * (dy == 1 ? b : 1 - b) * (dz == 1 ? c : 1 - c) * (h ^ h >> 16) / 4294967296.0;
        }
        return v;
    }

    private static double ease(double a) {
        return a * a * (3 - 2 * a);
    }

    private static double smooth(double a, double lo, double hi) {
        return ease(Math.clamp((a - lo) / (hi - lo), 0, 1));
    }

    /** Solid or not, averaged over the 27 voxels around. */
    private static float[] soft(byte[] what) {
        float[] a = new float[ALL], b = new float[ALL];
        for (int i = 0; i < ALL; i++) a[i] = what[i] != 0 ? 1 : 0;
        int[] step = {1, -1, N, -N, N * N, -N * N};
        for (int ax = 0; ax < 3; ax++) {
            for (int i = 0; i < ALL; i++) {
                int p = beside(i, ax * 2, step), q = beside(i, ax * 2 + 1, step);
                b[i] = (a[i] + (p < 0 ? 0 : a[p]) + (q < 0 ? 0 : a[q])) / 3;
            }
            float[] t = a;
            a = b;
            b = t;
        }
        return a;
    }

    /** Each keeps its own side; along a crooked border one shape swells or sinks into the other, and so do the colours. */
    static Vol fuse(List<Vol> hearts) {
        int n = hearts.size();
        if (n == 1) return hearts.get(0);
        float[][] body = new float[n][];
        for (int k = 0; k < n; k++) body[k] = soft(hearts.get(k).what);
        double turn = n == 2 ? Math.PI / 2 : n == 3 ? Math.PI / 3 : Math.PI / 4;
        double[] far = new double[n], form = new double[n], tint = new double[n];
        boolean[][] skins = new boolean[n][];
        for (int k = 0; k < n; k++) skins[k] = skin(hearts.get(k).what);
        Vol out = new Vol();
        for (int i = 0; i < ALL; i++) {
            double z = (i % N + 0.5) * UNIT - 16, y = (i / N % N + 0.5) * UNIT, x = (i / (N * N) + 0.5) * UNIT - 16;
            boolean near = false;
            for (int k = 0; k < n; k++) near |= body[k][i] > 0;
            if (!near) continue;
            x += 5 * (ripple(x, y, z, 4.5) - 0.5);
            y = y - 15 + 5 * (ripple(x + 30, y, z, 4.5) - 0.5);
            double ang = Math.atan2(x, y), r = Math.hypot(x, y);
            int who = 0;
            for (int k = 0; k < n; k++) {
                double away = Math.abs(floorMod(ang - turn - 2 * Math.PI * k / n + Math.PI, 2 * Math.PI) - Math.PI);
                far[k] = r * Math.sin(Math.clamp(Math.PI / n - away, -Math.PI / 2, Math.PI / 2));
                if (far[k] > far[who]) who = k;
            }
            share(far, far[who], 1.5, form);
            share(far, far[who], 0.42, tint);
            Vol own = hearts.get(who);
            boolean pure = form[who] > 0.985, solid = own.what[i] != 0;
            if (!pure) {
                double sum = 0;
                for (int k = 0; k < n; k++) sum += form[k] * body[k][i];
                solid = sum > 0.5;
            }
            if (!solid) continue;
            out.what[i] = own.what[i] != 0 ? own.what[i] : SOLID;
            boolean keep = tint[who] > 0.97 && skins[who][i] || pure;
            for (int q = 0; q < 3; q++) {
                double c = own.rgb[i * 3 + q];
                if (!keep) {
                    c = 0;
                    for (int k = 0; k < n; k++) c += tint[k] * hearts.get(k).rgb[i * 3 + q];
                }
                out.rgb[i * 3 + q] = Math.round(c / 6) * 6;
            }
        }
        return out;
    }

    private static double floorMod(double a, double m) {
        return a - Math.floor(a / m) * m;
    }

    private static void share(double[] far, double most, double soft, double[] out) {
        double sum = 0;
        for (int k = 0; k < far.length; k++) sum += out[k] = Math.exp(Math.clamp((far[k] - most) / soft, -40, 0));
        for (int k = 0; k < far.length; k++) out[k] /= sum;
    }

    // ---------------------------------------------------------------- in the chest
    private static double tip(int rib, int side, int stage) {
        return 3 - RIB[side > 0 ? rib : (rib + 2) % 4] * WORN[stage];
    }

    /** Pushed out through the hole: the middle bulges past the ribs, each rib sinks its furrow, sinews tie it to the dark behind. */
    static Vol swell(Vol v, Vol sinews, int stage) {
        Vol out = new Vol();
        for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) {
            double x = (i + 0.5) * UNIT - 16, y = (j + 0.5) * UNIT, px = -x * SCALE, py = (y - 15) * SCALE + CY;
            int push = (int) Math.rint(BULGE * (1 - smooth(Math.hypot(x / 11.5, (y - 14) / 12.5), 0.12, 1)));
            boolean furrow = false;
            for (int k = 0; k < 4; k++) for (int side = 1; side > -2; side -= 2)
                furrow |= Math.hypot(Math.max(0, tip(k, side, stage) - 0.1 - px * side), py - RIB_Y[k] + 0.06) < 0.52;
            for (int k = K0; k < N; k++) {
                int to = at(i, j, k), from = at(i, j, Math.max(k - push, K0));
                Vol src = v;
                byte w = furrow && 2.5 + ((k + 0.5) * UNIT - 16 - BACK) * THIN > 3 ? 0 : v.what[from];
                if (w == 0 && sinews.what[to] != 0) {
                    w = SINEW;
                    src = sinews;
                    from = to;
                }
                out.what[to] = w;
                if (w != 0) System.arraycopy(src.rgb, from * 3, out.rgb, to * 3, 3);
            }
        }
        return out;
    }

    /** The middle stands in the light, the sides turn away into the dark of the hollow, its lip and the ribs throw their shadow. */
    static void shade(Vol v, int stage) {
        double[] tops = new double[N * N];
        int n = 0;
        for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) {
            if (Math.hypot((i + 0.5) * UNIT - 16, (j + 0.5) * UNIT - 14) >= 9) continue;
            int k = N - 1;
            while (k >= 0 && v.what[at(i, j, k)] == 0) k--;
            if (k >= 0) tops[n++] = k * UNIT - 16;
        }
        Arrays.sort(tops, 0, n);
        double w = 0.85 * (n - 1), peak = n == 0 ? 8 : tops[(int) w] + (w - (int) w) * (tops[Math.min(n - 1, (int) w + 1)] - tops[(int) w]);
        for (int idx = 0; idx < ALL; idx++) {
            if (v.what[idx] == 0) continue;
            double z = (idx % N + 0.5) * UNIT - 16, y = (idx / N % N + 0.5) * UNIT, x = (idx / (N * N) + 0.5) * UNIT - 16;
            double r = Math.hypot(x / 14, (y - 14) / 15), px = -x * SCALE, py = (y - 15) * SCALE + CY, pz = 2.5 + (z - BACK) * THIN, lit;
            if (v.what[idx] == SINEW) lit = 0.22 + 0.45 * smooth(-r, -1.1, -0.5);
            else {
                double rib = 1;
                for (int k = 0; k < 4; k++) for (int side = 1; side > -2; side -= 2) {
                    double t = tip(k, side, stage), h = RIB_Y[k];
                    double under = smooth(py, h - 1.3, h - 0.6) * (1 - smooth(py, h + 0.55, h + 0.8)) * (1 - smooth(pz, 3.9, 4.6));
                    rib = Math.min(rib, 1 - 0.68 * under * smooth(px * side, t - 0.6, t + 0.1));
                }
                lit = (0.05 + 0.95 * smooth(z, BACK - 1, peak - 1.2)) * (1 - 0.66 * smooth(r, 0.45, 1)) * (1 - 0.35 * smooth(y, 19, 29)) * (1 - 0.25 * smooth(-y, -9, 0)) * rib;
                if (v.what[idx] == SHINE) lit = Math.pow(lit, 0.6);
            }
            for (int q = 0; q < 3; q++) {
                double c = DARK[q] * (1 - lit) + Math.min(v.rgb[idx * 3 + q] * 1.08, 255) * lit;
                v.rgb[idx * 3 + q] = (float) Math.clamp(Math.rint(c / 6) * 6, 0, 255);
            }
        }
    }

    // ---------------------------------------------------------------- faces
    /** One sheet, or a few, for each layer of voxels in each direction: what can be seen of the layer is painted on it and the rest is clear.
     *  A few hundred sheets look the same as the thousands of small faces they stand for. chest: only what comes out of the hollow, in px of
     *  the trunk (front = -z); otherwise the whole heart, in blocks, standing in the middle of the block. */
    static Mesh mesh(Vol v, boolean chest) {
        boolean[] air = air(v.what);
        Sheets all = sheets(v, air, chest, false), bright = sheets(v, air, chest, true);
        return new Mesh(all.faces, all.count, bright.faces, bright.count, all.picture, bright.picture, all.high, bright.high);
    }

    private record Sheets(float[] faces, int count, int[] picture, int high) {}

    private static Sheets sheets(Vol v, boolean[] air, boolean chest, boolean shine) {
        List<int[]> flat = new ArrayList<>();                  // direction, layer, i, j, height, width
        boolean[][] seen = new boolean[N][N];
        for (int d = 0; d < 6; d++) for (int p = 0; p < N; p++) {
            if (chest && d == 5 && p == K0) continue;          // its back, against the dark
            for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) seen[i][j] = seen(v, air, d, cell(d, p, i, j), shine);
            cut(seen, 0, N, 0, N, d, p, flat);
        }
        flat.sort((a, b) -> b[4] - a[4]);                      // the tallest first: they are laid in rows, side by side
        int x = 0, y = 0, row = 0;
        int[][] spot = new int[flat.size()][];
        for (int k = 0; k < spot.length; k++) {
            int[] f = flat.get(k);
            if (x + f[5] > WIDE) {
                x = 0;
                y += row;
                row = 0;
            }
            spot[k] = new int[]{x, y};
            x += f[5];
            row = Math.max(row, f[4]);
        }
        int high = Math.max(16, y + row);
        int[] picture = new int[WIDE * high];                  // clear, and black where it is clear: a glow adds nothing there
        float[] faces = new float[spot.length * Mesh.EACH];
        for (int k = 0; k < spot.length; k++) {
            int[] f = flat.get(k), s = spot[k];
            for (int a = 0; a < f[4]; a++) for (int b = 0; b < f[5]; b++) {
                int c = cell(f[0], f[1], f[2] + a, f[3] + b);
                if (seen(v, air, f[0], c, shine)) picture[(s[1] + a) * WIDE + s[0] + b] = 0xFF000000 | (int) v.rgb[c * 3] << 16 | (int) v.rgb[c * 3 + 1] << 8 | (int) v.rgb[c * 3 + 2];
            }
            face(faces, k * Mesh.EACH, f, s, high, chest, shine);
        }
        return new Sheets(faces, spot.length, picture, high);
    }

    private static boolean seen(Vol v, boolean[] air, int d, int c, boolean shine) {
        return (shine ? v.what[c] == SHINE : v.what[c] != 0) && open(air, c, d);
    }

    private static final int PRICE = 400;                      // pixels of picture one more sheet has to save

    /** The sheet that holds everything seen between these rows and columns, or two smaller ones when much of it would be empty. */
    private static void cut(boolean[][] seen, int i0, int i1, int j0, int j1, int d, int p, List<int[]> out) {
        int[][] rows = new int[N][], cols = new int[N][];      // first and last seen in each row and in each column
        int a0 = N, a1 = -1, b0 = N, b1 = -1;
        for (int i = i0; i < i1; i++) for (int j = j0; j < j1; j++) {
            if (!seen[i][j]) continue;
            if (rows[i] == null) rows[i] = new int[]{j, j};
            if (cols[j] == null) cols[j] = new int[]{i, i};
            rows[i][1] = j;
            cols[j][1] = i;
            a0 = Math.min(a0, i);
            a1 = Math.max(a1, i);
            b0 = Math.min(b0, j);
            b1 = Math.max(b1, j);
        }
        if (a1 < 0) return;
        int best = (a1 - a0 + 1) * (b1 - b0 + 1) - PRICE, at = -1;
        int[] up = areas(rows, a0, a1, 1), down = areas(rows, a1, a0, -1), left = areas(cols, b0, b1, 1), right = areas(cols, b1, b0, -1);
        for (int c = a0 + 1; c <= a1; c++) if (up[c - 1] + down[c] < best) {
            best = up[c - 1] + down[c];
            at = c;
        }
        for (int c = b0 + 1; c <= b1; c++) if (left[c - 1] + right[c] < best) {
            best = left[c - 1] + right[c];
            at = N + c;
        }
        if (at < 0) out.add(new int[]{d, p, a0, b0, a1 - a0 + 1, b1 - b0 + 1});
        else if (at < N) {
            cut(seen, a0, at, b0, b1 + 1, d, p, out);
            cut(seen, at, a1 + 1, b0, b1 + 1, d, p, out);
        } else {
            cut(seen, a0, a1 + 1, b0, at - N, d, p, out);
            cut(seen, a0, a1 + 1, at - N, b1 + 1, d, p, out);
        }
    }

    /** From one end to each line: the size of the sheet that holds what was met on the way. */
    private static int[] areas(int[][] lines, int from, int to, int step) {
        int[] out = new int[N];
        int lo = N, hi = -1, first = -1, last = -1;
        for (int i = from; i != to + step; i += step) {
            if (lines[i] != null) {
                lo = Math.min(lo, lines[i][0]);
                hi = Math.max(hi, lines[i][1]);
                if (first < 0) first = i;
                last = i;
            }
            out[i] = first < 0 ? 0 : (Math.abs(last - first) + 1) * (hi - lo + 1);
        }
        return out;
    }

    private static int cell(int d, int p, int i, int j) {
        return d < 2 ? at(p, i, j) : d < 4 ? at(i, p, j) : at(i, j, p);
    }

    /** Directions: +x -x +y -y +z -z. */
    private static boolean open(boolean[] air, int c, int d) {
        int x = c / (N * N) + 1, y = c / N % N + 1, z = c % N + 1, s = (d & 1) == 0 ? 1 : -1;
        if (d < 2) x += s;
        else if (d < 4) y += s;
        else z += s;
        return air[(x * (N + 2) + y) * (N + 2) + z];
    }

    /** The air that reaches it from outside: what is closed inside is never seen. */
    private static boolean[] air(byte[] what) {
        int m = N + 2, n = 0;
        boolean[] air = new boolean[m * m * m];
        int[] todo = new int[m * m * m], step = {1, -1, m, -m, m * m, -m * m};
        air[0] = true;
        todo[n++] = 0;
        while (n > 0) {
            int i = todo[--n], z = i % m, y = i / m % m, x = i / (m * m);
            for (int d = 0; d < 6; d++) {
                int c = d < 2 ? z : d < 4 ? y : x;
                if ((d & 1) == 0 ? c == m - 1 : c == 0) continue;
                int j = i + step[d], zz = j % m, yy = j / m % m, xx = j / (m * m);
                if (air[j]) continue;
                boolean inside = zz > 0 && yy > 0 && xx > 0 && zz <= N && yy <= N && xx <= N;
                if (inside && what[at(xx - 1, yy - 1, zz - 1)] != 0) continue;
                air[j] = true;
                todo[n++] = j;
            }
        }
        return air;
    }

    private static void face(float[] out, int o, int[] f, int[] spot, int high, boolean chest, boolean over) {
        int d = f[0], ax = d / 2;
        double p = f[1] + (d % 2 == 0 ? 1 : 0) + (over ? d % 2 == 0 ? 0.06 : -0.06 : 0);   // the light lies a hair above what it lights
        double[][] q = new double[4][3];
        double[] u = new double[4], w = new double[4];
        for (int c = 0; c < 4; c++) {
            int a = c == 1 || c == 2 ? 1 : 0, b = c >= 2 ? 1 : 0;       // a: along the first of the other two axes, b: along the second
            double i = f[2] + a * f[4], j = f[3] + b * f[5];
            double[] v = ax == 0 ? new double[]{p, i, j} : ax == 1 ? new double[]{i, p, j} : new double[]{i, j, p};
            q[c] = chest ? new double[]{-(v[0] * UNIT - 16) * SCALE, CY + (v[1] * UNIT - 15) * SCALE, -2.5 - (v[2] * UNIT - 16 - BACK) * THIN}
                    : new double[]{v[0] / N, v[1] / N, v[2] / N};
            u[c] = (spot[0] + (b == 1 ? f[5] - 0.02 : 0.02)) / WIDE;
            w[c] = (spot[1] + (a == 1 ? f[4] - 0.02 : 0.02)) / high;
        }
        double s = d % 2 == 0 ? 1 : -1;
        double[] n = {ax == 0 ? s : 0, ax == 1 ? s : 0, ax == 2 ? s : 0};
        if (chest) {
            n[0] = -n[0];
            n[2] = -n[2];
        }
        double[] a = {q[1][0] - q[0][0], q[1][1] - q[0][1], q[1][2] - q[0][2]}, b = {q[2][0] - q[0][0], q[2][1] - q[0][1], q[2][2] - q[0][2]};
        double turn = (a[1] * b[2] - a[2] * b[1]) * n[0] + (a[2] * b[0] - a[0] * b[2]) * n[1] + (a[0] * b[1] - a[1] * b[0]) * n[2];
        for (int c = 0; c < 4; c++) {
            int from = turn > 0 ? c : 3 - c, t = o + c * 5;
            for (int k = 0; k < 3; k++) out[t + k] = (float) q[from][k];
            out[t + 3] = (float) u[from];
            out[t + 4] = (float) w[from];
        }
        for (int k = 0; k < 3; k++) out[o + 20 + k] = (float) n[k];
    }

    /** Hearts as they come out of the hollow of this stage. */
    static Vol inChest(List<Vol> hearts, Vol sinews, int stage) {
        Vol v = swell(fuse(hearts), sinews, stage);
        shade(v, stage);
        return v;
    }

    /** For the proof: writes what each chest looks like, voxel by voxel. args: folder of the sculptures, folder to write, then stage:heart+heart... */
    public static void main(String[] args) throws IOException {
        java.util.function.Function<String, Vol> get = n -> {
            try (InputStream in = java.nio.file.Files.newInputStream(java.nio.file.Path.of(args[0], n + ".gz"))) {
                return read(in);
            } catch (IOException e) {
                throw new java.io.UncheckedIOException(e);
            }
        };
        Vol sinews = get.apply("nervos");
        for (int k = 2; k < args.length; k++) {
            String[] names = args[k].substring(2).split("\\+");
            List<Vol> hearts = Arrays.stream(names).map(get).toList();
            long t = System.nanoTime();
            Vol v = inChest(hearts, sinews, args[k].charAt(0) - '0');
            Mesh m = mesh(v, true);
            System.out.printf("%s: %d faces, %d que brilham, imagem %dx%d, %d ms%n", args[k], m.count, m.brightCount, WIDE, m.high, (System.nanoTime() - t) / 1000000);
            byte[] raw = new byte[ALL * 4];
            for (int i = 0; i < ALL; i++) {
                raw[i * 4] = v.what[i];
                for (int q = 0; q < 3; q++) raw[i * 4 + 1 + q] = (byte) (int) v.rgb[i * 3 + q];
            }
            java.nio.file.Files.write(java.nio.file.Path.of(args[1], args[k].charAt(0) + "_" + args[k].substring(2) + ".bin"), raw);
        }
    }
}
