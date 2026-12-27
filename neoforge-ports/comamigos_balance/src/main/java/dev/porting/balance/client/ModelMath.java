package dev.porting.balance.client;

/** What ModelMathSpeedMixin asks: the same answers as Float.parseFloat, without a costly refusal. */
public final class ModelMath {
    private ModelMath() {}

    /** Thrown and dropped by the caller, so it needs no stack; one is enough for every word. */
    private static final NumberFormatException NOT_A_NUMBER = new NumberFormatException("not a number") {
        @Override
        public synchronized Throwable fillInStackTrace() { return this; }
    };

    public static float parse(String word) {
        if (word != null && !word.isEmpty()) {
            char c = word.charAt(0);
            boolean letter = c == '_' || c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z';
            if (letter && c != 'N' && c != 'I') throw NOT_A_NUMBER;   // only NaN and Infinity are numbers that begin with a letter
        }
        return Float.parseFloat(word);
    }
}
