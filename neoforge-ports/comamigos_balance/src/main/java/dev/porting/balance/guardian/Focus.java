package dev.porting.balance.guardian;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Whom he goes after when there is more than one. He only knows what he can feel and see: who is opening him up now, whom he has already hit hard (and has
 * not been seen mending), who keeps slipping away from his blows, and who is at hand. Never the real life of anybody.
 */
final class Focus {
    /** What each of them took from him lately: half of it is forgotten in 6 s. */
    private final Map<UUID, Float> felt = new HashMap<>();
    /** How much of each of them he believes to have taken, 0 to 1: half of it is forgotten in 35 s, and faster when he sees them mend. */
    private final Map<UUID, Float> dealt = new HashMap<>();
    /** Blows in a row meant for each of them that did not hurt. */
    private final Map<UUID, Integer> wasted = new HashMap<>();
    private UUID last;
    private int streak;

    void clear() {
        felt.clear();
        dealt.clear();
        wasted.clear();
        last = null;
        streak = 0;
    }

    /** Every half second. */
    void fades() {
        felt.replaceAll((k, v) -> v * 0.944f);
        dealt.replaceAll((k, v) -> v * 0.99f);
    }

    void takes(UUID who, float harm) { felt.merge(who, harm, Float::sum); }

    void hurts(UUID who, float part) {
        dealt.merge(who, part, (a, b) -> Math.min(1, a + b));
        wasted.remove(who);
    }

    void mends(UUID who) { dealt.computeIfPresent(who, (k, v) -> v * 0.8f); }

    void falls(UUID who) {
        dealt.remove(who);
        wasted.remove(who);
    }

    void strikes(UUID who) {
        streak = who.equals(last) ? streak + 1 : 1;
        last = who;
        wasted.merge(who, 1, Integer::sum);
    }

    /** Of all that hurts him now, how much is theirs. */
    private float share(UUID who) {
        float all = 0;
        for (float v : felt.values()) all += v;
        return all < 0.5f ? 0 : felt.getOrDefault(who, 0f) / all;
    }

    /** beyond = blocks past the reach of his arm. 1 is somebody at hand who does nothing. */
    float wants(UUID who, double beyond, boolean mends, boolean down, boolean hard) {
        float d = dealt.getOrDefault(who, 0f), w = (0.7f + 2.1f * share(who)) * (1 + 1.6f * d * d);
        if (mends) w *= 1.6f;
        if (down) w *= 0.25f;                                                     // he would rather go after who still stands
        if (hard) w *= 0.6f;
        w /= 1 + 0.18f * Math.min(4, Math.max(0, wasted.getOrDefault(who, 0) - 1));
        if (who.equals(last)) w /= 1 + 0.15f * Math.max(0, streak - 2);           // nobody has him for himself for long
        return (float) (w / (1 + Math.max(0, beyond) / 5));
    }
}
