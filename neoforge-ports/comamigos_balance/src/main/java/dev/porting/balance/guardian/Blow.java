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

    /** more = degrees he still has time to turn while the blow is being drawn. */
    boolean fits(double dist, float at, float more) {
        return dist >= near && dist <= far && Math.abs(Mth.wrapDegrees(at - side)) <= wide + more;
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
    boolean chases() { return clip.equals("estocada") || clip.equals("investida") || clip.equals("rastro") || clip.equals("salto") || clip.equals("pontada") || clip.equals("machado") || clip.equals("cabecada") || clip.equals("bote") || clip.equals("redemoinho") || clip.equals("some") || clip.equals("ombro"); }

    /** Seconds in which he is off the ground, in the blows that are a leap: in them he also goes up to where they stand. */
    static float[] air(String look, String clip) {
        return switch (look + "/" + clip) {
            case "cavaleiro/salto" -> new float[] {1.24f, 2.16f};
            case "andante/salto" -> new float[] {0.98f, 1.84f};
            case "coroado/bote" -> new float[] {1.36f, 2.18f};
            case "espantalho/salto" -> new float[] {0.80f, 1.42f};
            case "rei/bote" -> new float[] {0.78f, 1.30f};
            case "sineiro/tombo" -> new float[] {0.95f, 1.75f};
            default -> null;
        };
    }

    /** The water comes out under their own feet, however high they stand. */
    boolean wells() { return clip.equals("afogados"); }

    /** Only for who climbed: it goes high, comes down tearing, and brings them along. */
    boolean tears() { return clip.equals("arranca"); }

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
            new Blow("arranca", 0, 7.5f, 0, 60, 0, 16, 50, 0.80f, List.of(part("arma", p(0, 58, 2), p(0, 98, 2), 0.89f, 1.21f, 0.6f, 1.0f, -1.0f, 0.3f, false), part("arma", p(0, 20, 0), p(0, 58, 0), 0.89f, 1.21f, 0.55f, 0.7f, -1.0f, 0.3f, false)), null),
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
            new Blow("dobre", 5.0f, 17f, 0, 180, 0, 9, 170, 1.60f, List.of(), null),
            new Blow("tapa", 0, 4.3f, 0, 62, 2, 14, 34, 0.30f, List.of(palm(0.29f, 0.56f, 0.6f, 1.1f), part("foL", p(30, 43, 9), p(27, 24, 20), 0.29f, 0.56f, 0.7f, 0.6f, 1.1f, 0.25f, false)), null),
            new Blow("pisao", 0, 3.3f, 0, 180, 0, 9, 64, 0.30f, List.of(), new Burst(0.42f, "body", p(0, 30, 2), 3.8f, 0.5f, 0.9f)),
            new Blow("ombro", 2.0f, 6.6f, 0, 34, -4, 12, 70, 0.34f, List.of(new Part("upL", p(24, 62, 10), "chest", p(0, 62, 16), 0.34f, 0.66f, 0.95f, 0.8f, 1.5f, 0.3f, false, false),
                    new Part("foL", p(30, 42, 9), "haL", p(27, 20, 20), 0.34f, 0.66f, 0.9f, 0.8f, 1.5f, 0.3f, false, false)), null).step(0.34f, 0.25f, 2.6f, 2.9f, 0.15f, 1.4f),
            new Blow("tombo", 5.5f, 15.5f, 0, 50, 0, 14, 210, 0.95f, List.of(part("bell", p(0, 82, -14), p(0, 62, -14), 1.56f, 1.84f, 1.7f, 1.5f, 1.0f, 0.4f, true)),
                    new Burst(1.76f, "bell", p(0, 60, -14), 4.4f, 0.6f, 1.0f)).step(0.95f, 0.8f, 3.9f, 7.5f, 0.2f, 1.55f));

    private static Part palm(float from, float to, float harm, float push) { return part("haL", p(27, 26, 20), p(27, 12, 23), from, to, 1.0f, harm, push, 0.25f, false); }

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
            new Blow("escudo", 0, 4.6f, -5, 55, -4, 13, 60, 0.42f, List.of(part("esc", p(17, 26, 2), p(17, 52, 2), 0.48f, 0.70f, 0.75f, 0.75f, 1.5f, 0.3f, false),
                    part("chest", p(0, 40, 0), p(0, 56, 0), 0.48f, 0.70f, 0.7f, 0.75f, 1.5f, 0.3f, false)), null).step(0.42f, 0.2f, 0.7f, 2.3f, 0.1f, 1.5f),
            new Blow("machado", 2.6f, 8.0f, 0, 40, 4, 10, 110, 0.98f, List.of(blade(1.20f, 1.34f, 1.4f, 0.5f, true)), new Burst(1.31f, "arma", p(0, 86, 2), 2.8f, 0.5f, 0.7f)).step(0.92f, 0.5f, 3.6f, 3.5f, 0, 1.3f),
            new Blow("arranca", 0, 7.5f, 0, 60, 0, 16, 50, 0.80f, List.of(part("arma", p(0, 58, 2), p(0, 98, 2), 0.89f, 1.21f, 0.6f, 1.0f, -1.0f, 0.3f, false), part("arma", p(0, 20, 0), p(0, 58, 0), 0.89f, 1.21f, 0.55f, 0.7f, -1.0f, 0.3f, false)), null),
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

    static final List<Blow> CROWNED = List.of(
            new Blow("dentada", 2.9f, 5.6f, 0, 34, 0, 13, 34, 0.24f, List.of(skull(0.32f, 0.47f, 0.7f, 0.5f, false)), null),
            new Blow("mordida", 0, 5.0f, -34, 48, -30, 9, 40, 0.30f, List.of(skull(0.38f, 0.56f, 0.8f, 0.6f, false)), null).step(0.11f, 0, 3.4f, -2.375f, 0, 1),
            new Blow("mordida_d", 0, 5.0f, 34, 48, 30, 9, 40, 0.30f, List.of(skull(0.38f, 0.56f, 0.8f, 0.6f, false)), null).step(0.11f, 0, 3.4f, -2.375f, 0, 1),
            new Blow("cabecada", 4.0f, 8.6f, 0, 30, 0, 12, 70, 0.38f, List.of(skull(0.44f, 0.78f, 0.85f, 1.2f, false), horns(0.44f, 0.78f, 0.85f, 1.2f, false)), null).step(0.38f, 0.25f, 4.6f, 3.375f, 0.05f, 1.35f),
            new Blow("bocada", 0, 5.6f, 0, 60, 0, 11, 50, 0.96f, List.of(skull(1.00f, 1.24f, 1.1f, 0.5f, false)), null).step(0.24f, 0, 3.6f, -2.375f, 0, 1),
            new Blow("arado", 2.2f, 6.4f, 0, 40, 0, 10, 90, 1.18f, List.of(horns(1.34f, 1.68f, 1.4f, 0.9f, true), skull(1.34f, 1.60f, 1.2f, 0.9f, true)), null),
            new Blow("cauda", 0, 5.5f, 180, 92, 180, 15, 46, 0.60f, List.of(new Part("tail0", p(0, 50, -40), "tail2", p(0, 45, -56), 0.82f, 1.18f, 0.8f, 0.9f, 1.3f, 0.35f, false, false),
                    new Part("tail2", p(0, 45, -56), "tail4", p(0, 28, -74), 0.82f, 1.18f, 0.7f, 0.9f, 1.3f, 0.35f, false, false)), null),
            new Blow("inverno", 4.5f, 15f, 0, 30, 0, 13, 150, 1.55f, List.of(), new Burst(1.75f, "chest", p(0, 30, 24), 3.4f, 1.0f, 1.0f)),
            new Blow("investida", 9f, 24f, 0, 36, 0, 15, 170, 1.45f, List.of(horns(1.62f, 2.90f, 1.35f, 1.5f, true), skull(1.62f, 2.90f, 1.35f, 1.5f, true), part("chest", p(0, 34, -6), p(0, 34, 20), 1.62f, 3.0f, 1.2f, 0.9f, 1.5f, 0.45f, false).heavy(true)), null),
            new Blow("nevasca", 0, 10f, 0, 180, 0, 8, 260, 2.30f, List.of(), null));

    static final List<Blow> CROWNED_LATER = List.of(
            new Blow("bote", 7.5f, 21f, 0, 46, 0, 16, 170, 1.28f, List.of(part("chest", p(0, 30, -6), p(0, 30, 24), 2.04f, 2.26f, 1.3f, 1.4f, 0.8f, 0.4f, true)), new Burst(2.22f, "chest", p(0, 30, 22), 3.8f, 0.9f, 0.9f),
                    new float[] {2.25f}, null).step(1.28f, 0.7f, 3.2f, 14.1f, 0.15f, 1.3f),
            new Blow("furia", 0, 6.2f, 8, 62, 10, 15, 130, 0.96f, List.of(skull(1.00f, 1.24f, 0.9f, 0.1f, false), skull(1.92f, 2.14f, 0.9f, 0.1f, false), horns(3.84f, 4.18f, 1.5f, 0.9f, true), skull(3.84f, 4.10f, 1.3f, 0.9f, true)), null,
                    new float[] {1.7f, 3.0f}, new float[] {2.5f, 3.7f, 0}).step(0.24f, 0, 3.6f, -2.375f, 0, 1),
            new Blow("sopro", 2.0f, 11f, 0, 60, 0, 13, 190, 1.40f, List.of(), null));

    static final List<Blow> RINGER_LATER = List.of(
            new Blow("carrilhao", 3.5f, 17f, 0, 180, 0, 12, 260, 1.60f, List.of(), null),
            new Blow("arrasto", 3.0f, 6.7f, -19, 50, -19, 16, 110, 1.30f, List.of(part("tongue", p(0, 34, 0), p(0, 22, 0), 1.34f, 1.62f, 1.0f, 0.8f, 0, 0, true).heavy(false),
                    part("haL", p(27, 24, 20), p(27, 14, 22), 2.63f, 2.82f, 1.0f, 1.2f, 0.5f, 0.35f, true)), new Burst(2.76f, "haL", p(27, 18, 21), 2.9f, 0.6f, 0.7f), new float[] {1.9f}, new float[] {1.75f, 2.5f, -38}),
            new Blow("ressaca", 0, 4.3f, 0, 62, 2, 15, 120, 0.30f, List.of(palm(0.29f, 0.56f, 0.6f, 0.3f), palm(0.76f, 1.10f, 0.6f, 0.3f), palm(1.43f, 1.61f, 1.0f, 0.5f)), new Burst(1.56f, "haL", p(27, 18, 21), 2.8f, 0.5f, 0.7f),
                    new float[] {0.68f, 1.25f}, new float[] {1.12f, 1.42f, -34}),
            new Blow("afogados", 2f, 20f, 0, 180, -38, 13, 240, 0.80f, List.of(part("haL", p(27, 24, 20), p(27, 14, 22), 0.88f, 1.06f, 0.95f, 0.9f, 0.5f, 0.35f, false)), null));

    // ---- the warden of the harvest: he keeps them at the length of a scythe, and where he is not he comes out of the ground ----

    private static Part fio(float from, float to, float harm, float push, boolean breaks) { return new Part("scythe", p(-44, 109, 5.5f), "scythe", p(-8, 138, 1), from, to, 0.6f, harm, push, 0.3f, breaks, breaks); }
    private static Part cabo(float from, float to, float harm, float push) { return part("scythe", p(0, 30, 0), p(0, 132, 0), from, to, 0.5f, harm, push, 0.25f, false); }
    private static Part sickles(float from, float to, float harm, float push, boolean breaks) { return part("haL", p(40, 40, 9), p(39, 11, 21), from, to, 0.95f, harm, push, 0.25f, breaks); }
    private static Part stake(float from, float to, float harm, float push, boolean breaks) { return part("shR", p(-10.5f, 1, -1), p(-9.8f, 24, 4), from, to, 0.7f, harm, push, 0.25f, breaks); }
    private static Part crow(int i) { float d = 1.5f + 0.30f * i; return part("voo" + i, p(0, 10, -6), p(0, 14, 8), d - 0.26f, d + 0.24f, 0.75f, 0.4f, 0.3f, 0.1f, false); }

    static final List<Blow> STRAW = List.of(
            new Blow("rastelo", 1.7f, 6.2f, -4, 55, -3, 13, 34, 0.30f, List.of(sickles(0.36f, 0.60f, 0.7f, 0.6f, false)), null),
            new Blow("estocada", 0, 4.1f, 10, 42, 9, 13, 40, 0.32f, List.of(stake(0.37f, 0.50f, 0.75f, 0.9f, false)), null),
            new Blow("cabo", 3.4f, 7.0f, 6, 32, 6, 12, 50, 0.28f, List.of(part("scythe", p(0, 9, 0), p(0, 62, 0), 0.33f, 0.47f, 0.55f, 0.7f, 1.0f, 0.2f, false)), null),
            new Blow("ceifa", 3.7f, 8.4f, 2, 62, 2, 12, 60, 0.70f, List.of(fio(0.79f, 1.16f, 1.05f, 0.9f, false), cabo(0.79f, 1.16f, 0.6f, 0.9f)), null),
            new Blow("reves", 3.7f, 8.4f, -3, 58, -3, 11, 80, 0.56f, List.of(fio(0.67f, 1.0f, 0.9f, 0.3f, false), cabo(0.67f, 1.0f, 0.55f, 0.3f), fio(1.56f, 1.90f, 1.0f, 0.9f, false), cabo(1.56f, 1.90f, 0.6f, 0.9f)), null,
                    new float[] {1.3f}, new float[] {1.05f, 1.5f, -3}),
            new Blow("debulha", 4.7f, 9.4f, 16, 34, 16, 10, 110, 1.04f, List.of(fio(1.12f, 1.33f, 1.45f, 0.2f, true), part("scythe", p(0, 70, 0), p(0, 132, 0), 1.16f, 1.33f, 0.55f, 1.2f, 0.2f, 0.2f, true)),
                    new Burst(1.28f, "scythe", p(-20, 130, 3), 2.7f, 0.5f, 0.3f)),
            new Blow("roda", 2.3f, 7.8f, 0, 180, 0, 8, 130, 1.05f, List.of(fio(1.24f, 2.34f, 1.25f, 1.1f, true), cabo(1.24f, 2.34f, 0.7f, 1.1f)), null),
            new Blow("lanca", 7.0f, 13.5f, 0, 36, -2, 13, 120, 0.92f, List.of(part("scythe", p(-30, 120, 4), p(-4, 138, 1), 1.02f, 2.26f, 0.9f, 0.95f, 0.8f, 0.25f, false), part("scythe", p(0, 20, 0), p(0, 130, 0), 1.02f, 2.26f, 0.7f, 0.7f, 0.8f, 0.25f, false)), null,
                    new float[] {1.62f}, null),
            new Blow("corvos", 6.6f, 12.5f, 0, 44, 0, 11, 200, 1.30f, List.of(crow(0), crow(1), crow(2), crow(3), crow(4)), null, new float[] {1.76f, 2.06f, 2.36f, 2.66f}, new float[] {1.35f, 2.70f, 0}),
            new Blow("some", 6.5f, 28f, 0, 180, 0, 11, 190, 0.30f, List.of(), null));

    /** What he does when he comes back out of the ground, beside them. Never chosen by itself. */
    static final Blow SPROUT = new Blow("brota", 0, 6.5f, 0, 180, -2, 1, 0, 0.50f, List.of(sickles(0.54f, 0.80f, 1.3f, 0.9f, true)), null);

    static final List<Blow> STRAW_LATER = List.of(
            new Blow("redemoinho", 3.5f, 15f, 0, 44, -4, 14, 150, 0.98f, List.of(fio(1.0f, 2.95f, 1.1f, 1.2f, true), cabo(1.0f, 2.95f, 0.6f, 1.2f)), null, new float[] {1.75f, 2.4f}, null).step(1.0f, 0.5f, 4.5f, 10.5f, 0.1f, 1.15f),
            new Blow("salto", 6.0f, 19f, 0, 48, 2, 15, 170, 0.84f, List.of(stake(1.24f, 1.46f, 1.5f, 0.3f, true)), new Burst(1.42f, "shR", p(-10.5f, 1, -1), 3.1f, 0.9f, 0.9f)).step(0.86f, 0.7f, 1.3f, 11.9f, 0.3f, 1.35f),
            new Blow("furia", 0, 6.6f, 6, 60, 0, 15, 150, 0.30f, List.of(sickles(0.36f, 0.58f, 0.65f, 0.3f, false), stake(0.96f, 1.12f, 0.7f, 0.2f, false), fio(1.62f, 1.95f, 0.95f, 0.3f, false), cabo(1.62f, 1.95f, 0.55f, 0.3f), fio(2.68f, 2.90f, 1.45f, 0.3f, true)),
                    new Burst(2.85f, "scythe", p(-20, 130, 3), 2.7f, 0.5f, 0.3f), new float[] {0.8f, 1.35f, 2.3f}, new float[] {0.7f, 2.55f, 6}));

    // ---- the king who is carried: a house that walks, and his sword out of its window ----

    private static Part sword(float from, float to, float harm, float push, boolean breaks) { return new Part("sword", p(0, 50, 0), "sword", p(0, 98, 0), from, to, 0.6f, harm, push, 0.3f, breaks, breaks); }
    private static Part guard(float from, float to, float harm, float push) { return part("sword", p(0, 18, 0), p(0, 52, 0), from, to, 0.55f, harm, push, 0.25f, false); }
    private static Part palm(float from, float to, float harm, float push, boolean breaks) { return part("haL", p(18, 54, 42), p(18, 40, 46), from, to, 1.0f, harm, push, 0.3f, breaks); }
    private static Part prow(float from, float to, float harm, float push) { return new Part("litter", p(-24, 26, 60), "litter", p(24, 26, 60), from, to, 1.1f, harm, push, 0.5f, true, true); }

    static final List<Blow> KING = List.of(
            new Blow("tapa", 0, 6.4f, -3, 62, -3, 14, 36, 0.32f, List.of(palm(0.37f, 0.62f, 0.75f, 1.1f, false)), null),
            new Blow("estocada", 6.4f, 9.2f, 11, 34, 11, 13, 50, 0.34f, List.of(sword(0.38f, 0.58f, 0.85f, 1.0f, false)), null),
            new Blow("ceifa", 4.7f, 8.8f, 0, 64, 1, 12, 60, 0.68f, List.of(sword(0.76f, 1.10f, 1.05f, 1.0f, false), guard(0.76f, 1.10f, 0.7f, 1.0f)), null),
            new Blow("reves", 4.7f, 8.8f, -3, 60, -3, 11, 80, 0.50f, List.of(sword(0.56f, 0.90f, 0.9f, 0.3f, false), guard(0.56f, 0.90f, 0.6f, 0.3f), sword(1.53f, 1.88f, 1.05f, 1.0f, false), guard(1.53f, 1.88f, 0.7f, 1.0f)), null,
                    new float[] {1.2f}, new float[] {0.95f, 1.48f, -3}),
            new Blow("machado", 4.7f, 9.2f, 12, 32, 12, 10, 100, 1.04f, List.of(sword(1.12f, 1.34f, 1.5f, 0.4f, true)), new Burst(1.30f, "sword", p(0, 84, 0), 2.9f, 0.5f, 0.6f)),
            new Blow("pisao", 0, 7.0f, 0, 60, 0, 12, 110, 1.10f, List.of(prow(1.24f, 1.42f, 1.5f, 1.0f)), new Burst(1.36f, "litter", p(0, 20, 50), 3.8f, 0.8f, 1.0f)),
            new Blow("giro", 0, 7.8f, 0, 180, 0, 9, 130, 1.10f, List.of(sword(1.22f, 2.12f, 1.25f, 1.2f, true), guard(1.22f, 2.12f, 0.8f, 1.2f), prow(1.28f, 2.10f, 0.9f, 1.4f).heavy(false), new Part("litter", p(-24, 26, -60), "litter", p(24, 26, -60), 1.28f, 2.10f, 1.1f, 0.9f, 1.4f, 0.4f, false, false)), null),
            new Blow("investida", 9.5f, 26f, 0, 36, 0, 15, 170, 0.94f, List.of(prow(1.06f, 2.20f, 1.35f, 1.6f), sword(1.06f, 2.12f, 1.1f, 1.0f, true)), null).step(0.96f, 0.5f, 5.0f, 14.1f, 0.35f, 1.3f),
            new Blow("jarros", 6.4f, 12.5f, 0, 44, 0, 11, 150, 1.0f, List.of(), null, new float[0], new float[] {1.0f, 1.7f, 0}),
            new Blow("sede", 7.0f, 16f, 0, 60, 0, 12, 190, 2.6f, List.of(), null));

    // ---- and the king who touched the ground: no legs, and faster than anybody thought ----

    static final List<Blow> CRAWL = List.of(
            new Blow("garra", 1.3f, 5.2f, -12, 58, -11, 14, 30, 0.28f, List.of(palm(0.33f, 0.50f, 0.75f, 0.6f, false)), null),
            new Blow("corte", 0, 7.2f, 2, 62, 2, 12, 56, 0.34f, List.of(sword(0.40f, 0.70f, 0.85f, 0.3f, false), guard(0.40f, 0.70f, 0.6f, 0.3f), sword(1.02f, 1.34f, 0.95f, 0.9f, false), guard(1.02f, 1.34f, 0.65f, 0.9f)), null, new float[] {0.88f}, new float[] {0.72f, 1.0f, 2}),
            new Blow("martelo", 4.2f, 8.2f, 4, 36, 4, 11, 90, 0.62f, List.of(sword(0.68f, 0.88f, 1.5f, 0.4f, true)), new Burst(0.84f, "sword", p(0, 80, 0), 2.9f, 0.5f, 0.6f)),
            new Blow("bote", 6.0f, 19f, 0, 46, 4, 15, 140, 0.84f, List.of(sword(1.12f, 1.34f, 1.4f, 0.5f, true), part("chest", p(0, 70, 6), p(0, 92, 6), 1.16f, 1.36f, 1.2f, 1.1f, 0.8f, 0.4f, true)), new Burst(1.30f, "chest", p(0, 80, 20), 3.2f, 0.7f, 0.9f)).step(0.84f, 0.7f, 3.4f, 9.25f, 0.2f, 1.45f),
            new Blow("sorve", 2.0f, 15f, 0, 180, 0, 10, 240, 0.60f, List.of(part("hips", p(0, 60, -9), p(0, 70, -9), 2.84f, 2.96f, 2.2f, 1.7f, 1.2f, 0.6f, true)), new Burst(2.84f, "hips", p(0, 60, -9), 6.2f, 1.3f, 1.3f)),
            new Blow("furia", 0, 6.8f, -6, 60, -4, 14, 140, 0.28f, List.of(palm(0.33f, 0.50f, 0.65f, 0.2f, false), sword(0.84f, 1.14f, 0.8f, 0.2f, false), guard(0.84f, 1.14f, 0.55f, 0.2f), sword(1.40f, 1.70f, 0.8f, 0.2f, false), guard(1.40f, 1.70f, 0.55f, 0.2f),
                    palm(1.97f, 2.16f, 0.65f, 0.2f, false), sword(2.82f, 3.04f, 1.5f, 0.4f, true)), new Burst(2.98f, "sword", p(0, 80, 0), 2.9f, 0.5f, 0.6f), new float[] {0.7f, 1.25f, 1.85f, 2.5f}, new float[] {0.6f, 2.72f, 2}));
}
