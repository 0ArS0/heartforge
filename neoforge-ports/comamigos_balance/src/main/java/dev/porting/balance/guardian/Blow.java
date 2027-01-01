package dev.porting.balance.guardian;

import java.util.List;
import net.minecraft.util.Mth;

/**
 * What a guardian can do to whoever stands near. The places are measured on the recorded movement: each part is a stretch of the body (or of the
 * weapon), and it hurts only while and where it really passes. Sides in degrees: 0 before him, positive to his right, 180 behind.
 * near..far = blocks from his middle to theirs; side and wide = where somebody has to be for him to choose it; face = the side on which the blow falls
 * (he turns until the target stands there, up to {@code aims} seconds); weight = how much he likes it; rest = ticks before he repeats it.
 * again = instants from which whoever was already hit can be hit once more; later = a second aim: from, to, side.
 */
record Blow(String clip, float near, float far, float side, float wide, float face, int weight, int rest, float aims, List<Part> parts, Burst burst, float[] again, float[] later, Step step) {
    private Blow(String clip, float near, float far, float side, float wide, float face, int weight, int rest, float aims, List<Part> parts, Burst burst, float[] again, float[] later) {
        this(clip, near, far, side, wide, face, weight, rest, aims, parts, burst, again, later, null);
    }

    private Blow(String clip, float near, float far, float side, float wide, float face, int weight, int rest, float aims, List<Part> parts, Burst burst) {
        this(clip, near, far, side, wide, face, weight, rest, aims, parts, burst, new float[0], null);
    }

    /** from..to = seconds in which it cuts; a on bone, b on other = the ends of the stretch as sculpted (px); thick = blocks around it; harm = share of his blow;
     *  heavy = whoever it catches without a shield goes down. */
    record Part(String bone, float[] a, String other, float[] b, float from, float to, float thick, float harm, float push, float lift, boolean breaks, boolean heavy) {
        Part heavy(boolean is) { return new Part(bone, a, other, b, from, to, thick, harm, push, lift, breaks, is); }
    }

    /** A blow that goes to them: until {@code until} seconds he still measures how much of the recorded way he needs, from where they will be in {@code ahead} seconds.
     *  reach = blocks it reaches without walking; walks = blocks the record walks before it falls; least, most = how much of it he may use. */
    record Step(float until, float ahead, float reach, float walks, float least, float most) {
        float of(double dist) { return Mth.clamp((float) (dist - reach) / walks, least, most); }
    }

    Blow step(float until, float ahead, float reach, float walks, float least, float most) {
        return new Blow(clip, near, far, side, wide, face, weight, rest, aims, parts, burst, again, later, new Step(until, ahead, reach, walks, least, most));
    }

    /** The ground that bursts where a blow falls: a circle around a point, at one instant. */
    record Burst(float at, String bone, float[] p, float round, float harm, float push) {}

    private static float[] p(float x, float y, float z) { return new float[] {x, y, z}; }

    private static Part part(String bone, float[] a, float[] b, float from, float to, float thick, float harm, float push, float lift, boolean breaks) {
        return new Part(bone, a, bone, b, from, to, thick, harm, push, lift, breaks, breaks);
    }

    boolean fits(double dist, float at) {
        return dist >= near && dist <= far && Math.abs(Mth.wrapDegrees(at - side)) <= wide;
    }

    /** A raised shield does not hold it. */
    boolean breaks() {
        for (Part p : parts) if (p.breaks()) return true;
        return false;
    }

    /** The ones that are seen coming and put who they catch on the ground. */
    boolean heavy() {
        for (Part p : parts) if (p.heavy()) return true;
        return false;
    }

    /** Hardly any warning: what he answers with when somebody takes too much of his rest. */
    boolean quick() { return aims <= 0.45f; }

    /** It gets to who has just stepped back. */
    boolean chases() { return clip.equals("estocada") || clip.equals("investida") || clip.equals("rastro") || clip.equals("salto") || clip.equals("pontada") || clip.equals("machado") || clip.equals("cabecada") || clip.equals("bote"); }

    /** It goes after who is far. */
    boolean reaches() { return far > 12; }

    static final List<Blow> KNIGHT = List.of(
            new Blow("ceifada", 2.0f, 5.4f, 35, 75, 35, 10, 50, 0.72f, List.of(part("arma", p(0, 62, 2), p(0, 98, 2), 0.99f, 1.38f, 0.55f, 1.0f, 0.9f, 0.25f, false), part("arma", p(0, 24, 0), p(0, 60, 0), 0.99f, 1.38f, 0.5f, 0.6f, 0.9f, 0.2f, false)), null),
            new Blow("mordida", 1.8f, 4.1f, 0, 36, 0, 12, 34, 0.24f, List.of(part("hhead", p(0, 50, 27), p(0, 40.5f, 38.5f), 0.31f, 0.47f, 0.5f, 0.5f, 0.35f, 0.15f, false)), null),
            new Blow("patada", 0, 2.9f, 0, 60, 0, 14, 44, 0.32f, List.of(new Part("fFL", p(6, 4, 20), "fFR", p(-6, 4, 20), 0.38f, 0.56f, 0.75f, 0.8f, 1.5f, 0.35f, false, false),
                    part("body", p(0, 24, 4), p(0, 24, 24), 0.38f, 0.56f, 0.7f, 0.8f, 1.5f, 0.35f, false)), null),
            new Blow("ombrada", 0, 3.6f, 82, 64, 84, 12, 60, 0.38f, List.of(part("body", p(-4, 28, -12), p(-4, 28, 16), 0.50f, 0.76f, 0.75f, 0.75f, 1.5f, 0.35f, false)), null),
            new Blow("estocada", 2.2f, 7.0f, 0, 30, 3, 11, 70, 0.40f, List.of(part("arma", p(0, 62, 0), p(0, 99, 0), 0.43f, 0.62f, 0.5f, 0.8f, 1.0f, 0.2f, false)), null).step(0.36f, 0.3f, 4.4f, 1.9f, 0.1f, 1.35f),
            new Blow("parelha", 2.0f, 4.8f, 8, 42, 8, 12, 100, 0.26f, List.of(part("hhead", p(0, 50, 27), p(0, 40.5f, 38.5f), 0.31f, 0.47f, 0.5f, 0.45f, 0.15f, 0.1f, false),
                    part("arma", p(0, 62, 2), p(0, 98, 2), 0.83f, 1.20f, 0.55f, 0.9f, 0.9f, 0.25f, false)), null, new float[] {0.62f}, new float[] {0.5f, 0.8f, 20}),
            new Blow("escudada", 0, 4.7f, -72, 74, -74, 11, 60, 0.50f, List.of(part("foL", p(17, 26, 2), p(17, 52, 2), 0.60f, 0.92f, 0.75f, 0.75f, 1.5f, 0.35f, false),
                    part("body", p(4, 28, -10), p(4, 28, 14), 0.62f, 0.90f, 0.75f, 0.75f, 1.5f, 0.35f, false)), null).step(0.50f, 0.2f, 2.1f, 1.7f, 0.1f, 1.5f),
            new Blow("esmagar", 1.8f, 5.4f, 17, 45, 17, 9, 90, 1.25f, List.of(part("arma", p(0, 62, 2), p(0, 98, 2), 1.38f, 1.58f, 0.6f, 1.4f, 0.5f, 0.3f, true)),
                    new Burst(1.54f, "arma", p(0, 86, 2), 2.8f, 0.5f, 0.7f)),
            new Blow("coice", 0, 4.2f, 180, 50, 180, 14, 40, 0.25f, List.of(new Part("fHL", p(6, 4, -20), "fHR", p(-6, 4, -20), 0.48f, 0.76f, 0.9f, 1.0f, 2.0f, 0.5f, false, true)), null),
            new Blow("investida", 8.5f, 20f, 0, 40, 4, 16, 160, 1.15f, List.of(part("arma", p(0, 56, 0), p(0, 99, 0), 1.50f, 2.45f, 0.6f, 1.35f, 1.6f, 0.5f, true),
                    part("body", p(0, 26, -8), p(0, 26, 24), 1.25f, 2.60f, 0.9f, 0.8f, 1.6f, 0.45f, false).heavy(true)), null));

    static final List<Blow> RINGER = List.of(
            new Blow("martelo", 3.0f, 7.6f, -19, 45, -19, 12, 70, 1.30f, List.of(part("tongue", p(0, 32, 0), p(0, 24, 0), 1.34f, 1.62f, 0.8f, 1.4f, 0.5f, 0.3f, true)),
                    new Burst(1.57f, "tongue", p(0, 26, 0), 3.2f, 0.5f, 0.4f)),
            new Blow("giro", 2.6f, 7.6f, 0, 180, 0, 7, 120, 1.0f, List.of(part("tongue", p(0, 40, 0), p(0, 22, 0), 1.48f, 2.62f, 0.75f, 1.1f, 0.9f, 0.35f, false),
                    new Part("elo0", p(0, 60, 0), "elo4", p(0, 36, 0), 1.48f, 2.62f, 0.35f, 0.6f, 0.8f, 0.2f, false, false),
                    new Part("elo4", p(0, 38, 0), "elo8", p(0, 13, 0), 1.48f, 2.62f, 0.35f, 0.6f, 0.8f, 0.2f, false, false)), null),
            new Blow("punho", 0, 4.8f, -40, 65, -38, 11, 50, 0.80f, List.of(part("haL", p(27, 24, 20), p(27, 14, 22), 0.88f, 1.06f, 0.95f, 1.0f, 0.5f, 0.35f, false)),
                    new Burst(1.01f, "haL", p(27, 18, 21), 2.6f, 0.45f, 0.7f)),
            new Blow("sentada", 0, 5.6f, 180, 62, 180, 15, 80, 0.60f, List.of(part("bell", p(0, 82, -14), p(0, 62, -14), 1.02f, 1.28f, 1.7f, 1.5f, 1.0f, 0.4f, true)),
                    new Burst(1.20f, "bell", p(0, 60, -14), 4.2f, 0.5f, 1.0f)),
            new Blow("dobre", 5.0f, 17f, 0, 180, 0, 9, 170, 1.60f, List.of(), null));

    // ---- only after the half of his life ----

    static final List<Blow> KNIGHT_LATER = List.of(
            new Blow("salto", 7.5f, 19f, 0, 50, 2, 16, 170, 1.18f, List.of(part("arma", p(0, 56, 2), p(0, 98, 2), 2.02f, 2.24f, 0.7f, 1.5f, 0.6f, 0.4f, true)),
                    new Burst(2.19f, "arma", p(0, 86, 2), 3.2f, 0.7f, 0.8f)).step(1.22f, 0.8f, 3.0f, 12.75f, 0.25f, 1.3f),
            new Blow("rastro", 2.8f, 16f, 20, 50, 12, 13, 130, 0.90f, List.of(part("arma", p(0, 62, 2), p(0, 98, 2), 1.16f, 1.55f, 0.55f, 0.9f, 0.8f, 0.25f, false),
                    part("arma", p(0, 62, 2), p(0, 98, 2), 2.14f, 2.41f, 0.55f, 0.9f, 0.8f, 0.25f, false)), null, new float[] {1.8f}, new float[] {1.55f, 2.05f, 12}),
            new Blow("luas", 1.4f, 5.6f, 25, 80, 35, 15, 130, 0.72f, List.of(part("arma", p(0, 62, 2), p(0, 98, 2), 0.99f, 1.38f, 0.55f, 0.9f, 0.5f, 0.2f, false),
                    part("foL", p(17, 26, 2), p(17, 52, 2), 1.88f, 2.20f, 0.75f, 0.75f, 1.0f, 0.3f, false), part("body", p(4, 28, -10), p(4, 28, 14), 1.90f, 2.18f, 0.75f, 0.75f, 1.0f, 0.3f, false),
                    part("arma", p(0, 62, 2), p(0, 98, 2), 3.97f, 4.20f, 0.6f, 1.5f, 0.5f, 0.3f, true)), new Burst(4.14f, "arma", p(0, 86, 2), 2.9f, 0.6f, 0.7f), new float[] {1.6f, 3.0f}, new float[] {2.3f, 3.92f, 17}));

    // ---- the knight whose horse has fallen: lower, nearer, and he turns faster than anybody can go around him ----

    private static Part blade(float from, float to, float harm, float push, boolean breaks) { return part("arma", p(0, 60, 2), p(0, 98, 2), from, to, 0.55f, harm, push, 0.25f, breaks); }
    private static Part shaft(float from, float to) { return part("arma", p(0, 26, 0), p(0, 58, 0), from, to, 0.5f, 0.6f, 0.9f, 0.2f, false); }

    static final List<Blow> FOOT = List.of(
            new Blow("talho", 0, 5.0f, 15, 70, 10, 12, 30, 0.50f, List.of(blade(0.62f, 0.92f, 1.0f, 0.9f, false), shaft(0.62f, 0.92f)), null).step(0.50f, 0.2f, 3.0f, 1.375f, 0, 1.3f),
            new Blow("reves", 0, 5.4f, 10, 60, 8, 11, 60, 0.50f, List.of(blade(0.60f, 0.90f, 0.9f, 0.3f, false), shaft(0.60f, 0.90f), blade(1.18f, 1.46f, 0.9f, 0.9f, false), shaft(1.18f, 1.46f)), null,
                    new float[] {1.08f}, new float[] {0.9f, 1.12f, 0}),
            new Blow("pontada", 2.2f, 7.5f, 0, 32, 2, 12, 60, 0.36f, List.of(blade(0.42f, 0.60f, 0.8f, 1.0f, false)), null).step(0.36f, 0.25f, 5.0f, 2.375f, 0.05f, 1.35f),
            new Blow("escudo", 0, 4.6f, -5, 55, -4, 13, 60, 0.42f, List.of(part("foL", p(17, 26, 2), p(17, 52, 2), 0.48f, 0.70f, 0.75f, 0.75f, 1.5f, 0.3f, false),
                    part("chest", p(0, 40, 0), p(0, 56, 0), 0.48f, 0.70f, 0.7f, 0.75f, 1.5f, 0.3f, false)), null).step(0.42f, 0.2f, 0.7f, 2.3f, 0.1f, 1.5f),
            new Blow("machado", 2.6f, 8.0f, 0, 40, 4, 10, 110, 0.98f, List.of(blade(1.20f, 1.34f, 1.4f, 0.5f, true)), new Burst(1.31f, "arma", p(0, 86, 2), 2.8f, 0.5f, 0.7f)).step(0.92f, 0.5f, 3.6f, 3.5f, 0, 1.3f),
            new Blow("varrida", 0, 5.2f, 0, 180, 0, 9, 100, 0.70f, List.of(blade(0.92f, 1.46f, 1.1f, 1.0f, true), part("arma", p(0, 20, 0), p(0, 58, 0), 0.92f, 1.46f, 0.5f, 0.7f, 1.0f, 0.3f, false)), null));

    static final List<Blow> FOOT_LATER = List.of(
            new Blow("rastro", 2.4f, 16f, 10, 50, 6, 13, 130, 0.90f, List.of(blade(1.16f, 1.50f, 0.9f, 0.8f, false), shaft(1.16f, 1.50f), blade(2.06f, 2.38f, 0.9f, 0.8f, false), shaft(2.06f, 2.38f)), null, new float[] {1.8f}, new float[] {1.5f, 1.98f, 6}),
            new Blow("salto", 6.0f, 17f, 0, 50, 2, 15, 170, 0.98f, List.of(blade(1.70f, 1.90f, 1.5f, 0.6f, true)), new Burst(1.87f, "arma", p(0, 86, 2), 3.2f, 0.7f, 0.8f)).step(0.98f, 0.7f, 3.6f, 9.75f, 0.15f, 1.35f),
            new Blow("tempestade", 0, 6.0f, 8, 60, 8, 14, 200, 0.50f, List.of(blade(0.60f, 0.90f, 0.8f, 0.3f, false), shaft(0.60f, 0.90f), blade(1.18f, 1.46f, 0.8f, 0.3f, false), shaft(1.18f, 1.46f),
                    blade(2.20f, 2.76f, 0.9f, 0.4f, false), shaft(2.20f, 2.76f), blade(4.30f, 4.50f, 1.5f, 0.5f, true)), new Burst(4.47f, "arma", p(0, 86, 2), 2.9f, 0.6f, 0.7f),
                    new float[] {1.08f, 1.9f, 3.2f}, new float[] {2.8f, 4.2f, 4}));

    // ---- the crowned one: nine blocks from the nose to the tail, and every end of him hurts ----

    private static Part horns(float from, float to, float harm, float push, boolean breaks) { return part("head", p(-34, 102, 32), p(34, 102, 32), from, to, 0.85f, harm, push, 0.5f, breaks); }
    private static Part skull(float from, float to, float harm, float push, boolean heavy) { return part("head", p(0, 78, 46), p(0, 62, 68), from, to, 0.75f, harm, push, 0.4f, false).heavy(heavy); }
    private static Part claw(String side, float from, float to, float harm) { float x = side.equals("L") ? 12.5f : -12.5f; return new Part("lo" + "F" + side, p(x, 26, 14), "paF" + side, p(x, 3, 25), from, to, 0.85f, harm, 1.1f, 0.3f, false, false); }

    static final List<Blow> CROWNED = List.of(
            new Blow("dentada", 2.9f, 5.6f, 0, 34, 0, 13, 34, 0.24f, List.of(skull(0.32f, 0.47f, 0.7f, 0.5f, false)), null),
            new Blow("tapa", 0, 4.3f, -20, 62, -14, 13, 40, 0.30f, List.of(claw("L", 0.38f, 0.66f, 0.8f)), null),
            new Blow("cabecada", 4.0f, 8.6f, 0, 30, 0, 12, 70, 0.38f, List.of(skull(0.44f, 0.78f, 0.85f, 1.2f, false), horns(0.44f, 0.78f, 0.85f, 1.2f, false)), null).step(0.38f, 0.25f, 4.6f, 3.375f, 0.05f, 1.35f),
            new Blow("garra", 0, 4.4f, 20, 65, 10, 11, 50, 0.96f, List.of(claw("R", 1.00f, 1.28f, 1.1f)), null),
            new Blow("arado", 2.2f, 6.4f, 0, 40, 0, 10, 90, 1.18f, List.of(horns(1.34f, 1.68f, 1.4f, 0.9f, true), skull(1.34f, 1.60f, 1.2f, 0.9f, true)), null),
            new Blow("cauda", 0, 5.5f, 180, 92, 180, 15, 46, 0.60f, List.of(new Part("tail0", p(0, 50, -40), "tail2", p(0, 45, -56), 0.82f, 1.18f, 0.8f, 0.9f, 1.3f, 0.35f, false, false),
                    new Part("tail2", p(0, 45, -56), "tail4", p(0, 28, -74), 0.82f, 1.18f, 0.7f, 0.9f, 1.3f, 0.35f, false, false)), null),
            new Blow("inverno", 4.5f, 15f, 0, 30, 0, 13, 150, 1.55f, List.of(), new Burst(1.75f, "chest", p(0, 30, 24), 3.4f, 1.0f, 1.0f)),
            new Blow("investida", 9f, 24f, 0, 36, 0, 15, 170, 1.45f, List.of(horns(1.62f, 2.90f, 1.35f, 1.5f, true), skull(1.62f, 2.90f, 1.35f, 1.5f, true), part("chest", p(0, 34, -6), p(0, 34, 20), 1.62f, 3.0f, 1.2f, 0.9f, 1.5f, 0.45f, false).heavy(true)), null),
            new Blow("nevasca", 0, 10f, 0, 180, 0, 8, 260, 2.30f, List.of(), null));

    static final List<Blow> CROWNED_LATER = List.of(
            new Blow("bote", 7.5f, 21f, 0, 46, 0, 16, 170, 1.28f, List.of(part("chest", p(0, 30, -6), p(0, 30, 24), 2.04f, 2.26f, 1.3f, 1.4f, 0.8f, 0.4f, true)), new Burst(2.22f, "chest", p(0, 30, 22), 3.8f, 0.9f, 0.9f),
                    new float[] {2.25f}, null).step(1.28f, 0.7f, 3.2f, 14.1f, 0.15f, 1.3f),
            new Blow("furia", 0, 6.2f, 8, 62, 10, 15, 130, 0.96f, List.of(claw("R", 1.00f, 1.28f, 0.9f), claw("L", 2.00f, 2.28f, 0.9f), horns(3.84f, 4.18f, 1.5f, 0.9f, true), skull(3.84f, 4.10f, 1.3f, 0.9f, true)), null,
                    new float[] {1.7f, 3.0f}, new float[] {2.5f, 3.7f, 0}),
            new Blow("sopro", 2.0f, 11f, 0, 60, 0, 13, 190, 1.40f, List.of(), null));

    static final List<Blow> RINGER_LATER = List.of(
            new Blow("carrilhao", 3.5f, 17f, 0, 180, 0, 12, 260, 1.60f, List.of(), null),
            new Blow("arrasto", 3.0f, 8.6f, -19, 50, -19, 16, 110, 1.30f, List.of(part("tongue", p(0, 34, 0), p(0, 22, 0), 1.34f, 1.62f, 1.0f, 0.8f, 0, 0, true).heavy(false),
                    part("haL", p(27, 24, 20), p(27, 14, 22), 2.63f, 2.82f, 1.0f, 1.2f, 0.5f, 0.35f, true)), new Burst(2.76f, "haL", p(27, 18, 21), 2.9f, 0.6f, 0.7f), new float[] {1.9f}, new float[] {1.75f, 2.5f, -38}),
            new Blow("afogados", 2f, 20f, 0, 180, -38, 13, 240, 0.80f, List.of(part("haL", p(27, 24, 20), p(27, 14, 22), 0.88f, 1.06f, 0.95f, 0.9f, 0.5f, 0.35f, false)), null));
}
