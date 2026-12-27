package dev.porting.balance.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.neoforged.fml.ModList;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.io.InputStreamReader;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Plays the movements of the race forms over their skeletons.
 * The defaults come from looks3d/anims.py (heartforge_gallery/animacoes.json); a file left in
 * the game folder as animacoes-heartforge.json goes over them. What the body does chooses the clip: standing, walking,
 * running, flying, gliding, jumping, striking, being hurt.
 */
final class LineageAnim {
    private static final org.slf4j.Logger LOG = LogUtils.getLogger();
    static final String FILE = "animacoes-heartforge.json";
    private static final String[] CHANNELS = {"rx", "ry", "rz", "px", "py", "pz", "s"};
    private static final int PY = 4, S = 6;

    /** axes: the frame this bone turns in (the creases of a wing), or null for the body's own. */
    record Bone(String name, int parent, float x, float y, float z, String group, Matrix3f axes) {}

    /** keys: [bone][channel] -> {time, value, time, value...} or null. */
    private record Clip(String name, String label, float dur, boolean loop, float ground, float speed, float[][][] keys) {
        float seconds() { return dur / speed; }
    }

    private static JsonObject defaults, own;

    final List<Bone> bones;
    private final Map<String, Clip> clips = new TreeMap<>();
    private final Map<String, Float> phase = new HashMap<>();
    private final boolean worn;
    private String base = "parado", prev, forced;
    private Clip once;
    private float mix = 1f, t, before = -1f, lean, laid, held = -1f;
    private boolean swung, second, wasOnGround = true, strange, alone;
    private int dwell;
    private float vx, vy;
    /** How much of the clip the wearer's own limbs follow, legs and upper body: 0 leaves them to the game. */
    float legs = 1f, upper = 1f, arms = 1f;

    LineageAnim(String id, String kind, List<Bone> bones, boolean worn) {
        this.bones = bones;
        this.worn = worn;
        read();
        for (JsonObject from : new JsonObject[]{child(defaults, kind), child(own, kind), child(own, id)}) {
            if (from == null) continue;
            for (var e : from.entrySet()) {
                try {
                    Clip c = clip(e.getKey(), e.getValue().getAsJsonObject());
                    if (c != null && stage(id) >= (e.getValue().getAsJsonObject().has("desde") ? e.getValue().getAsJsonObject().get("desde").getAsInt() : 0)) clips.put(e.getKey(), c);
                } catch (RuntimeException ex) {
                    LOG.warn("Lineage clip {} of {} left out: {}", e.getKey(), id, ex.toString());
                }
            }
        }
    }

    /** Only the wings are drawn, on a body the game moves: it stands unless Fantastic Wings lays it down. */
    LineageAnim alone() {
        alone = true;
        return this;
    }

    // ---- reading
    private static JsonObject child(JsonObject o, String name) {
        return o != null && o.get(name) instanceof JsonObject c ? c : null;
    }

    private static void read() {
        if (defaults == null) {
            try (var in = new InputStreamReader(LineageAnim.class.getResourceAsStream("/heartforge_gallery/animacoes.json"), StandardCharsets.UTF_8)) {
                defaults = JsonParser.parseReader(in).getAsJsonObject();
            } catch (Exception ex) {
                LOG.warn("Lineage animations unreadable", ex);
                defaults = new JsonObject();
            }
        }
        own = null;
        Path file = Minecraft.getInstance().gameDirectory.toPath().resolve(FILE);
        if (!Files.isRegularFile(file)) return;
        try {
            JsonObject o = JsonParser.parseString(Files.readString(file)).getAsJsonObject();
            if ("heartforge-animacoes".equals(o.get("formato").getAsString())) own = o.getAsJsonObject("animacoes");
        } catch (Exception ex) {
            LOG.warn("{} is not a file of the gallery: {}", FILE, ex.toString());
        }
    }

    static boolean hasOwn() { return own != null; }

    /** The number a form's name ends in: "draconico3". */
    private static int stage(String id) {
        int i = id.length();
        while (i > 0 && Character.isDigit(id.charAt(i - 1))) i--;
        return i == id.length() ? 99 : Integer.parseInt(id.substring(i));
    }

    private int index(String bone) {
        for (int i = 0; i < bones.size(); i++) if (bones.get(i).name.equals(bone)) return i;
        return -1;
    }

    private Clip clip(String name, JsonObject o) {
        if (o.has("needs") && index(o.get("needs").getAsString()) < 0) return null;
        JsonObject mult = child(o, "mult");
        float[][][] keys = new float[bones.size()][][];
        for (var e : o.getAsJsonObject("keys").entrySet()) {
            int b = index(e.getKey());
            if (b < 0) continue;
            float k = mult != null && mult.has(bones.get(b).group) ? mult.get(bones.get(b).group).getAsFloat() : 1f;
            keys[b] = new float[7][];
            for (int c = 0; c < 7; c++) {
                if (!(e.getValue().getAsJsonObject().get(CHANNELS[c]) instanceof JsonArray list) || list.isEmpty()) continue;
                float rest = c == S ? 1f : 0f, force = e.getKey().equals("flecha") && c == S ? 1f : k;
                float[] out = new float[list.size() * 2];
                int i = 0;
                for (JsonElement p : list) {
                    out[i++] = p.getAsJsonArray().get(0).getAsFloat();
                    out[i++] = rest + (p.getAsJsonArray().get(1).getAsFloat() - rest) * force;
                }
                keys[b][c] = out;
            }
        }
        float dur = o.get("dur").getAsFloat();
        if (!(dur > 0.02f)) return null;
        return new Clip(name, o.has("label") ? o.get("label").getAsString() : name, dur, o.get("loop").getAsBoolean(),
                o.has("v") ? o.get("v").getAsFloat() : 0f, o.has("vel") ? Mth.clamp(o.get("vel").getAsFloat(), 0.05f, 10f) : 1f, keys);
    }

    /** Smooth between keys and never past them; a loop closes on itself. */
    private static float sample(float[] k, float t, boolean loop) {
        int n = k.length / 2;
        if (n == 1) return k[1];
        int i = 0;
        while (i < n && k[i * 2] <= t) i++;
        if (!loop && (i == 0 || i == n)) return k[(i == 0 ? 0 : n - 1) * 2 + 1];
        float at = time(k, n, i - 1, loop), av = value(k, n, i - 1, loop), bt = time(k, n, i, loop), bv = value(k, n, i, loop), d = bt - at;
        if (d < 1e-6f) return bv;
        float m0 = slope(time(k, n, i - 2, loop), value(k, n, i - 2, loop), at, av, bt, bv) * d;
        float m1 = slope(at, av, bt, bv, time(k, n, i + 1, loop), value(k, n, i + 1, loop)) * d;
        float u = (t - at) / d, u2 = u * u, u3 = u2 * u;
        return (2 * u3 - 3 * u2 + 1) * av + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * bv + (u3 - u2) * m1;
    }

    private static float time(float[] k, int n, int j, boolean loop) {
        return loop ? k[Math.floorMod(j, n) * 2] + Math.floorDiv(j, n) : k[Mth.clamp(j, 0, n - 1) * 2];
    }

    private static float value(float[] k, int n, int j, boolean loop) {
        return k[(loop ? Math.floorMod(j, n) : Mth.clamp(j, 0, n - 1)) * 2 + 1];
    }

    private static float slope(float lt, float lv, float mt, float mv, float rt, float rv) {
        return (mv - lv) * (rv - mv) <= 0 || rt - lt < 1e-6f ? 0f : (rv - lv) / (rt - lt);
    }

    // ---- choosing
    /** Names and labels, for the command. */
    List<String> names() {
        List<String> out = new ArrayList<>(clips.keySet());
        out.add("livre");
        return out;
    }

    /** Plays a clip by name: a blow once, a loop until "livre". Null when there is none; otherwise its label. */
    String play(String name) {
        held = -1f;
        if (name.equals("livre")) { forced = null; return "Livre"; }
        Clip c = clips.get(name);
        if (c == null) return null;
        if (c.loop) { forced = name; once = null; }
        else strike(c);
        return c.label;
    }

    /** Stops a clip at a part of its length (0 to 1), to look at it. */
    String hold(String name, float at) {
        String label = play(name);
        if (label != null) held = at;
        return label;
    }

    private void strike(Clip c) {
        if (c == null) return;
        once = c;
        t = 0f;
    }

    private void strike(String name) { strike(clips.get(name)); }

    void tick(Player p) {
        double dx = p.getX() - p.xo, dy = p.getY() - p.yo, dz = p.getZ() - p.zo;
        float now = (float) Math.sqrt(dx * dx + dz * dz);
        vx = now > 3f ? 0f : Mth.lerp(0.5f, vx, now);                    // a teleport is not a run
        vy = Math.abs(dy) > 3 ? 0f : (float) dy;
        boolean wings = ModList.get().isLoaded("fantasticwings") && FantasticFlight.flying(p);
        boolean air = p.getAbilities().flying || wings, ground = p.onGround();
        String want;
        if (air && !clips.containsKey("voar") && clips.containsKey("planar")) want = "planar";   // wings that do not beat yet
        else if (air && clips.containsKey("voar"))                         // as Fantastic Wings: going down no steeper than you look is a glide
            want = vy < -0.01f && vx > 0.05f && (!wings || p.getXRot() >= -Math.toDegrees(Math.atan2(dy, now))) && clips.containsKey("planar") ? "planar" : "voar";
        else want = vx < 0.015f ? "parado" : p.isSprinting() || vx > 0.25f ? "correr" : "andar";
        if (forced != null) want = forced;
        if (dwell > 0) dwell--;
        if (!want.equals(base) && dwell == 0 && clips.containsKey(want)) {
            prev = base;
            base = want;
            mix = 0f;
            dwell = air ? 6 : 2;
        }
        boolean borrowed = PlayerAnimator.active(p);
        boolean swing = p.swinging || borrowed;
        if (swing && !swung && (once == null || t > 0.5f)) {
            boolean bite = second && clips.containsKey("morder");
            second = !second;
            strike(p.isShiftKeyDown() ? "pesado" : bite ? "morder" : "bater");
        }
        swung = swing;
        if (p.hurtDuration > 0 && p.hurtTime == p.hurtDuration - 1 && once == null) strike("dano");
        if (wasOnGround && !ground && vy > 0.2f && !air && once == null) strike("pular");
        wasOnGround = ground;
        lean = Mth.lerp(0.15f, lean, Mth.clamp(vx / 0.3f, 0f, 1f));
        // the game keeps the limbs when it is doing something of its own with them
        boolean whole = wings || p.isCrouching() || p.isPassenger() || p.isVisuallySwimming() || p.isFallFlying() || p.isAutoSpinAttack();
        legs = Mth.approach(legs, whole ? 0f : 1f, 0.25f);
        upper = Mth.approach(upper, whole || borrowed ? 0f : 1f, borrowed ? 0.5f : 0.25f);
        arms = Mth.approach(arms, p.isUsingItem() || crossbow(p) ? 0f : 1f, 0.34f);
        laid = Mth.approach(laid, wings ? 1f : 0f, 0.1f);
        strange = wings;
    }

    private static boolean crossbow(Player p) {
        return p.getMainHandItem().getItem() instanceof net.minecraft.world.item.CrossbowItem && net.minecraft.world.item.CrossbowItem.isCharged(p.getMainHandItem());
    }

    /** age: ticks, with the part of the current one. */
    private void advance(float age) {
        float d = before < 0f || age < before ? 0f : Math.min(age - before, 4f) / 20f;
        before = age;
        for (String n : prev == null ? new String[]{base} : new String[]{base, prev}) {
            Clip c = clips.get(n);
            if (c == null) continue;
            float rate = 1f / c.seconds();
            if ((n.equals("andar") || n.equals("correr")) && forced == null && c.ground > 0f)   // the feet go with the ground, within reason
                rate *= Mth.clamp(vx * 320f / c.ground, 0.4f, n.equals("andar") ? 1.9f : 1.35f);
            phase.merge(n, d * rate, (a, b) -> (a + b) % 1f);
        }
        if (held >= 0f) {
            if (once != null) t = Math.min(held, 0.999f);
            else phase.put(base, held % 1f);
            if (forced == null || base.equals(forced)) { mix = 1f; prev = null; }
            return;
        }
        mix = Math.min(1f, mix + d / 0.22f);
        if (mix == 1f) prev = null;
        if (once != null && (t += d / once.seconds()) >= 1f) once = null;
    }

    // ---- posing
    private float[][] values(Clip c, float at) {
        float[][] out = new float[bones.size()][];
        if (c == null) return out;
        for (int b = 0; b < out.length; b++) {
            if (c.keys[b] == null) continue;
            out[b] = new float[7];
            for (int ch = 0; ch < 7; ch++) out[b][ch] = c.keys[b][ch] == null ? Float.NaN : sample(c.keys[b][ch], at, c.loop);
        }
        return out;
    }

    private static float get(float[][] v, int b, int c, float rest) {
        return v[b] == null || Float.isNaN(v[b][c]) ? rest : v[b][c];
    }

    /** The joint of every bone, on its own (px of the standing body, y up). grown: size of what hangs from the wearer, just after a change. */
    Matrix4f[] joints(float age, float grown) {
        advance(age);
        float[][] now = values(clips.getOrDefault(base, clips.get("parado")), phase.getOrDefault(base, 0f));
        float[][] old = prev == null ? null : values(clips.get(prev), phase.getOrDefault(prev, 0f));
        float[][] over = once == null ? null : values(once, t);
        float w = once == null ? 0f : Mth.clamp(Math.min(t * once.seconds() / 0.09f, (1f - t) * once.seconds() / 0.14f), 0f, 1f);
        boolean busy = !base.equals("parado") && forced == null;
        Matrix4f[] out = new Matrix4f[bones.size()];
        for (int b = 0; b < out.length; b++) {
            Bone bone = bones.get(b);
            float[] v = new float[7];
            for (int c = 0; c < 7; c++) {
                float rest = c != S ? 0f : bone.name.equals("flecha") ? 0f : 1f, x = get(now, b, c, rest);
                if (old != null) x = Mth.lerp(mix, get(old, b, c, rest), x);
                if (over != null && over[b] != null && !Float.isNaN(over[b][c]) && !(busy && (bone.group.equals("Pernas") || b == 0 && c == PY))) {
                    float d = over[b][c] - x;
                    if (c < 3 && w < 1f) d -= 360f * Math.round(d / 360f);
                    x += d * w;
                }
                v[c] = x;
            }
            if (worn && !strange && (base.equals("voar") || base.equals("planar"))) {   // hovering: the body stands and the wings lie down, so that they still beat up and down
                if (b == 0 || bone.name.equals("head")) v[0] *= lean;
                else if (bone.name.equals("asas")) v[0] -= 52f * (alone ? 1f : 1f - lean);
                else v[0] -= trail(bone.name) * (1f - lean);
            }
            if (laid > 0f && (base.equals("voar") || base.equals("planar"))) v[0] += 0.65f * laid * trail(bone.name);   // Fantastic Wings lays the body flatter than the clip does
            if (grown != 1f && bone.name.equals("asas")) v[S] *= grown;
            out[b] = joint(bone, v);
        }
        return out;
    }

    /** How far the clips of flight bring the tail down, so that it trails behind a body that lies (TRAIL in anims.py). */
    private static float trail(String bone) {
        return switch (bone) { case "tail0" -> 26f; case "tail1" -> 11f; case "tail2" -> 7f; default -> 0f; };
    }

    /** Turns in X, then Y, then Z about the pivot, with a shift and a size. */
    private static Matrix4f joint(Bone b, float[] v) {
        Matrix4f m = new Matrix4f().translate(b.x + v[3], b.y + v[4], b.z + v[5]);
        if (b.axes != null) m.mul(new Matrix4f().set3x3(b.axes));
        m.rotateZ(v[2] * Mth.DEG_TO_RAD).rotateY(v[1] * Mth.DEG_TO_RAD).rotateX(v[0] * Mth.DEG_TO_RAD).scale(v[S]);
        if (b.axes != null) m.mul(new Matrix4f().set3x3(new Matrix3f(b.axes).transpose()));
        return m.translate(-b.x, -b.y, -b.z);
    }

    /** Is the body carried by Fantastic Wings, which lays it down by itself? */
    boolean carried() { return strange; }

    /** Only touched with Fantastic Wings installed. */
    private static final class FantasticFlight {
        static boolean flying(Player p) {
            return fuzs.fantasticwings.init.ModRegistry.FLIGHT_CAPABILITY.get(p).isFlying();
        }
    }

    /** Better Combat and the like move the arms through playerAnimator: while they do, the blow is theirs. */
    private static final class PlayerAnimator {
        private static final MethodHandle GET, ACTIVE;

        static {
            MethodHandle get = null, active = null;
            if (ModList.get().isLoaded("playeranimator")) try {
                Class<?> player = Class.forName("dev.kosmx.playerAnim.impl.IAnimatedPlayer"), applier = Class.forName("dev.kosmx.playerAnim.impl.animation.AnimationApplier");
                get = MethodHandles.publicLookup().findVirtual(player, "playerAnimator_getAnimation", MethodType.methodType(applier))
                        .asType(MethodType.methodType(Object.class, Object.class));
                active = MethodHandles.publicLookup().findVirtual(applier, "isActive", MethodType.methodType(boolean.class))
                        .asType(MethodType.methodType(boolean.class, Object.class));
            } catch (ReflectiveOperationException ex) {
                LOG.warn("playerAnimator not understood: {}", ex.toString());
            }
            GET = get;
            ACTIVE = active;
        }

        static boolean active(Player p) {
            if (GET == null || ACTIVE == null) return false;
            try {
                return (boolean) ACTIVE.invokeExact((Object) GET.invokeExact((Object) p));
            } catch (Throwable ex) {
                return false;
            }
        }
    }
}
