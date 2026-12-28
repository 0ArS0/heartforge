package dev.porting.balance.client;

/**
 * The open Vazio of the Coração Caído, as shapes only (nothing of the game in here, so a preview outside it draws the very same thing):
 * the ground goes dark around him and cracks, the light of the cracks runs inwards at every beat, black flames mark how far
 * it reaches, and what is caught in it is drawn to the chest. The pattern belongs to the ground, not to him: walking uncovers it.
 */
final class VoidShape {
    private VoidShape() {}

    /** The ground's picture wraps every 16 blocks, 16 pixels a block, like the world's own textures. */
    static final int SIZE = 256;
    static final int BEAT = 20;                                    // ticks between beats, as in tier/FallenHeart
    private static final int[] DARK = {0xF007060B, 0xE00B0911, 0xCC100D18, 0xA8181322, 0x70221B30};

    /** What the light is made of. glow by strength; cold: what lies under it (bluer in the violet one: the sun warms it); near: the beat on a thread; mote: the unlit crumbs. */
    record Look(int[] glow, int[] cold, int near, int mote) {
        int spark() { return glow[3]; }
    }

    static final Look VIOLET = new Look(new int[]{0, 0x2C1470, 0x4A1FD0, 0x7A45FF, 0xE4DCFF}, new int[]{0, 0x0C0740, 0x160C66, 0x281E96, 0x5248D8}, 0x8F80FF, 0x0B0911);
    /** In the order of tier/TakenKinds.Nature. */
    static final Look[] LOOKS = {
            new Look(new int[]{0, 0x4A0A0C, 0x941412, 0xD4302A, 0xF2D9B8}, new int[]{0, 0x2A0608, 0x4A0C0E, 0x7A1814, 0xA8402E}, 0xE8604A, 0xD8CDB4),
            new Look(new int[]{0, 0x0A2A5A, 0x1458A8, 0x2E9CE0, 0xD4F4FF}, new int[]{0, 0x061A3C, 0x0C2E62, 0x154A8C, 0x3C80B8}, 0x6CC4F4, 0x2A6FA8),
            new Look(new int[]{0, 0x5A1C04, 0xB84408, 0xFF8A1C, 0xFFE9B0}, new int[]{0, 0x341004, 0x5E2206, 0x8E3C0A, 0xC06A20}, 0xFFB850, 0x5A2A14),
            new Look(new int[]{0, 0x2A2C30, 0x5A6068, 0x9AA4AC, 0xEEF4F4}, new int[]{0, 0x16181C, 0x282C32, 0x454C54, 0x78828A}, 0xC4CCD0, 0xB8B4A6),
            new Look(new int[]{0, 0x3E2610, 0x84541E, 0xD09038, 0xFFEBB8}, new int[]{0, 0x221508, 0x40280F, 0x664218, 0x946A2C}, 0xE8B45C, 0x6E4A24),
            new Look(new int[]{0, 0x123A10, 0x2A7A20, 0x5CC83C, 0xE2FFC8}, new int[]{0, 0x0A2208, 0x163E12, 0x28641E, 0x4C9034}, 0x8CE068, 0x3E7A2C),
            VIOLET};
    private static final float[] ROUGH = new float[SIZE * SIZE], CRACK = new float[SIZE * SIZE], PATCH = new float[SIZE * SIZE];

    interface Cubes { void cube(double x, double y, double z, float half, int rgb, boolean glow); }

    interface Ground { double at(int x, int z); }                  // height of the floor in that column, NaN where there is none

    static {
        for (int z = 0; z < SIZE; z++) for (int x = 0; x < SIZE; x++)
            ROUGH[z * SIZE + x] = 0.6f * noise(x, z, 16, 1) + 0.3f * noise(x, z, 32, 2) + 0.1f * noise(x, z, 128, 3);
        for (int z = 0; z < SIZE; z++) for (int x = 0; x < SIZE; x++) PATCH[z * SIZE + x] = 0.7f * noise(x, z, 12, 10) + 0.3f * noise(x, z, 48, 11);
        int cells = 12;
        float wide = SIZE / (float) cells;
        for (int z = 0; z < SIZE; z++) for (int x = 0; x < SIZE; x++) {
            float px = (x + 14 * (noise(x, z, 16, 4) - 0.5f) + 5 * (noise(x, z, 64, 5) - 0.5f)) / wide,
                    pz = (z + 14 * (noise(x, z, 16, 6) - 0.5f) + 5 * (noise(x, z, 64, 7) - 0.5f)) / wide;
            int cx = (int) Math.floor(px), cz = (int) Math.floor(pz);
            float a = 9, b = 9;
            for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
                int gx = Math.floorMod(cx + i, cells), gz = Math.floorMod(cz + j, cells);
                float dx = cx + i + 0.1f + 0.8f * hash(gx, gz, 8) - px, dz = cz + j + 0.1f + 0.8f * hash(gx, gz, 9) - pz;
                float d = (float) Math.sqrt(dx * dx + dz * dz);
                if (d < a) { b = a; a = d; } else if (d < b) b = d;
            }
            CRACK[z * SIZE + x] = Math.max(0f, 1f - (b - a) * wide / 2.2f);
        }
    }

    static float hash(int x, int z, int salt) {
        int h = x * 374761393 + z * 668265263 + salt * 1274126177;
        h = (h ^ h >>> 13) * 1103515245;
        return ((h ^ h >>> 16) & 0xffff) / 65535f;
    }

    private static float noise(int x, int z, int cells, int salt) {
        float px = x * cells / (float) SIZE, pz = z * cells / (float) SIZE;
        int ix = (int) px, iz = (int) pz;
        float fx = px - ix, fz = pz - iz;
        fx = fx * fx * (3 - 2 * fx);
        fz = fz * fz * (3 - 2 * fz);
        int jx = (ix + 1) % cells, jz = (iz + 1) % cells;
        float a = hash(ix, iz, salt), b = hash(jx, iz, salt), c = hash(ix, jz, salt), d = hash(jx, jz, salt);
        return a + (b - a) * fx + (c - a) * fz + (a - b - c + d) * fx * fz;
    }

    /** How far it reaches now: tears open past its size and settles, and falls back into him when it closes (closing < 0: still open). */
    static float reach(float full, float age, float closing) {
        float x = Math.clamp(age / 9f, 0f, 1f) - 1f, open = 1f + 2.2f * x * x * x + 1.2f * x * x;
        float c = Math.clamp(closing / 9f, 0f, 1f);
        return full * open * (1f - c * c);
    }

    /** 1 at the beat, gone 8 ticks later. */
    private static float pulse(float beat) {
        float k = Math.clamp(1f - beat / 8f, 0f, 1f);
        return k * k;
    }

    /** Paints the ground: dark as ARGB, glow to be added over it (clear where there is none: shaders paint a black pixel black). cx, cz in blocks; beat = ticks since the last one. */
    static void paint(double cx, double cz, float reach, float beat, Look a, Look b, int[] dark, int[] glow) {
        java.util.Arrays.fill(dark, 0);
        java.util.Arrays.fill(glow, 0);
        int r = Math.min(127, (int) Math.ceil(reach * 16) + 2), mx = (int) Math.floor(cx * 16), mz = (int) Math.floor(cz * 16);
        float wave = reach * (1.05f - beat / 15f), pulse = pulse(beat);
        for (int j = -r; j <= r; j++) for (int i = -r; i <= r; i++) {
            float d = (float) Math.sqrt(i * i + j * j) / 16f;
            int at = (mz + j & SIZE - 1) * SIZE + (mx + i & SIZE - 1);
            float in = reach - d - 1.3f * ROUGH[at] + 0.35f;
            if (d > reach || in <= 0) continue;
            int shade = d < 0.9f + 0.7f * ROUGH[at] ? 0 : in > 2.2f ? 1 : in > 1f ? 2 : in > 0.3f ? 3 : 4;
            dark[at] = DARK[shade];
            float w = (d - wave) / 0.8f, lit = 0.25f + 1.1f * (float) Math.exp(-w * w) + 0.5f * pulse * Math.max(0f, 1f - d / 2f);
            float g = CRACK[at] * lit;
            if (in < 0.09f) g = Math.max(g, 0.3f + 0.4f * pulse);     // the torn edge
            int level = g > 0.95f ? 4 : g > 0.6f ? 3 : g > 0.3f ? 2 : g > 0.12f ? 1 : 0;
            if (level == 0) continue;
            Look look = PATCH[at] < 0.5f ? a : b;
            glow[at] = 0xFF000000 | look.glow[level];
            dark[at] = 0xF0000000 | look.cold[level];      // the crack has its colour even where a shader dims the light
        }
    }

    /** Black flames where it ends. They stay on their spot of ground and die down as the edge moves away. */
    static void flames(double cx, double cz, float reach, float age, float beat, Look a, Look b, Ground ground, Cubes out) {
        int r = (int) Math.ceil(reach) + 1, bx = (int) Math.floor(cx), bz = (int) Math.floor(cz);
        float tall = 1f + 0.6f * Math.clamp(1f - age / 14f, 0f, 1f) + 0.35f * pulse(beat);
        for (int z = bz - r; z <= bz + r; z++) for (int x = bx - r; x <= bx + r; x++) for (int n = 0; n < 2; n++) {
            double fx = x + 0.1 + 0.8 * hash(x, z, 20 + n), fz = z + 0.1 + 0.8 * hash(x, z, 22 + n), dx = cx - fx, dz = cz - fz;
            double d = Math.sqrt(dx * dx + dz * dz);
            float near = 1f - (float) Math.abs(d - (reach - 0.55)) / 0.75f;
            if (near <= 0.2f || d < 0.6) continue;
            double y = ground.at(x, z);
            if (Double.isNaN(y)) continue;
            float seed = hash(x, z, 24 + n) * 6.28f, h = (0.55f + 0.95f * hash(x, z, 26 + n)) * Math.min(1f, near * 1.5f) * tall * (0.85f + 0.15f * (float) Math.sin(age * 0.35f + seed));
            int steps = Math.max(2, Math.round(h / 0.1f));
            for (int k = 0; k < steps; k++) {
                float t = k / (float) steps, up = t * h, lean = 0.45f * t * t * h, sway = 0.12f * t * (float) Math.sin(age * 0.4f + seed + t * 4f);
                float half = 0.016f + 0.072f * (1f - t) * Math.min(1f, near * 1.6f);
                boolean lit = k == steps - 1 && n == 0;
                out.cube(fx + dx / d * lean - dz / d * sway, y + up + half * 0.6, fz + dz / d * lean + dx / d * sway, half,
                        lit ? (hash(x, z, 28) < 0.5f ? a : b).spark() : t > 0.6f ? 0x2F2642 : t > 0.3f ? 0x181322 : 0x07060B, lit);
            }
        }
    }

    /** Crumbs of dark lifted from the floor into the chest. */
    static void crumbs(double cx, double feet, double cz, double hx, double hy, double hz, float reach, float age, Look a, Look b, Cubes out) {
        int all = 8 + Math.round(reach * 2);
        for (int i = 0; i < all; i++) {
            Look look = (i / 3 & 1) == 0 ? a : b;
            float life = 24 + 16 * hash(i, 0, 30), run = age / life + hash(i, 1, 30), t = run - (float) Math.floor(run);
            int turn = (int) Math.floor(run);
            double turned = 6.283 * hash(i, turn, 31) + 1.5 * t, from = reach * (0.3 + 0.6 * hash(i, turn, 32)), k = t * t;
            double x = cx + Math.cos(turned) * from, z = cz + Math.sin(turned) * from;
            float half = 0.034f * Math.min(1f, t * 6f) * (1f - 0.6f * t);
            out.cube(x + (hx - x) * k, feet + 0.05 + (hy - feet) * Math.pow(t, 1.4), z + (hz - z) * k, half, i % 3 == 0 ? look.spark() : i % 3 == 1 ? look.mote : 0x0B0911, i % 3 == 0);
        }
    }

    /** What is torn from one caught creature on its way to the chest. hold: 1 while it is held, 0 when let go. */
    static void thread(double ex, double ey, double ez, double hx, double hy, double hz, int id, float age, float beat, float hold, Look a, Look b, Cubes out) {
        double dx = hx - ex, dy = hy - ey, dz = hz - ez, flat = Math.max(0.01, Math.sqrt(dx * dx + dz * dz));
        int all = (int) Math.clamp(Math.sqrt(dx * dx + dy * dy + dz * dz) * 8, 6, 56);
        float seed = hash(id, 0, 40) * 6.28f, run = age * 0.03f, burst = 1f - beat / 12f;       // the beat travels down the thread
        for (int i = 0; i < all; i++) {
            float s = (i + 1f) / all + run;
            s -= (float) Math.floor(s);
            float bow = (float) Math.sin(Math.PI * s), side = bow * 0.3f * (float) Math.sin(age * 0.09f + seed + s * 5f);
            float near = Math.max(0f, 1f - Math.abs(1f - s - burst) * 6f);
            float half = (0.018f + 0.016f * hash(i, id, 41) + 0.026f * near) * hold * (1f - 0.35f * s);
            boolean lit = near > 0.25f || i % 5 == 0;
            Look look = (i / 5 & 1) == 0 ? a : b;
            out.cube(ex + dx * s - dz / flat * side, ey + dy * s + 0.3 * bow, ez + dz * s + dx / flat * side, half,
                    near > 0.7f ? look.near : lit ? look.spark() : 0x0B0911, lit);
        }
    }
}
