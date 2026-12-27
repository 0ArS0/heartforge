package dev.porting.balance.client;

/**
 * Decides when a key that sends a command may send it. A held key repeats its click about thirty times a second and the
 * server throws out whoever sends commands like that ("Kicked for spamming": each one weighs 20, one is forgiven per
 * tick, the limit is 200). So: once per press, and never two within a second, counting every key together.
 */
final class CommandKey {
    /** Ticks between two commands; at 20 the server's count never grows. */
    static final int GAP = 20;
    private static long last = Long.MIN_VALUE / 2;

    private boolean held;
    static int sent;               // read by the test rig

    /** Call every tick: whether there were clicks since the last one, and whether the key is down now. */
    boolean fires(boolean clicked, boolean down, long tick) {
        boolean fresh = clicked && !held;
        held = down;
        if (!fresh || tick - last < GAP) return false;
        last = tick;
        sent++;
        return true;
    }
}
