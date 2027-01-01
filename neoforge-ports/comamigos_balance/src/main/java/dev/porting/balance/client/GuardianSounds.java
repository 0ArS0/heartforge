package dev.porting.balance.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.porting.balance.guardian.Guardian;
import dev.porting.balance.guardian.Guardians;
import dev.porting.balance.guardian.Motion;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * What a guardian sounds like. The table is heartforge_guardians/sons.json, made from looks3d/sons.json: the stage pages where he was approved play by the
 * very same one. An entry of "ev" is [voice, loudness, pitch, delay, reach]; one of "falas" is [instant, voice, loudness, pitch, reach].
 */
final class GuardianSounds {
    private GuardianSounds() {}

    private static final float NEAR = 40;                                         // blocks at which a voice of volume 1 is gone (attenuation_distance)
    private static JsonObject table;

    private static JsonObject table() {
        if (table == null) {
            JsonObject t = new JsonObject();
            try (var in = GuardianSounds.class.getResourceAsStream("/heartforge_guardians/sons.json")) {
                if (in != null) t = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            } catch (Exception e) {
                com.mojang.logging.LogUtils.getLogger().error("The voices of the guardians could not be read", e);
            }
            table = t;
        }
        return table;
    }

    private static float at(JsonArray a, int i, float otherwise) { return a.size() > i ? a.get(i).getAsFloat() : otherwise; }

    static void play(Guardian g, Vec3 at, String name, float loud, float pitch, float delay, float reach) {
        SoundEvent s = Guardians.heard(name);
        if (s == null || loud <= 0) return;
        float volume = reach > NEAR && loud > 0.75f ? reach / NEAR : Math.min(1, loud);
        var it = new SimpleSoundInstance(s, SoundSource.HOSTILE, volume, pitch * (0.96f + g.getRandom().nextFloat() * 0.08f), net.minecraft.util.RandomSource.create(g.getRandom().nextLong()), at.x, at.y, at.z);
        int wait = Math.round(delay * 20);
        if (wait > 0) Minecraft.getInstance().getSoundManager().playDelayed(it, wait);
        else Minecraft.getInstance().getSoundManager().play(it);
    }

    /** The voices of something that happens in the movement. */
    static void event(Guardian g, Motion.Clip c, String kind, float force, Vec3 at) {
        JsonObject m = table().getAsJsonObject(g.kind.look), ev = m == null ? null : m.getAsJsonObject("ev");
        if (ev == null || kind.equals("marca") || kind.equals("jorro")) return;        // these sound where the water rises, and the server knows where (Guardian.rise)
        if (kind.equals("golpe")) {                                                // who is struck already cries out; his own guard breaking is another matter
            if (!c.name.startsWith("que")) return;
            kind = "quebra";
        }
        float f = force > 4 ? 1 : force, k = Mth.clamp(0.55f + 0.45f * f, 0.35f, 1.2f);
        if (f < 0.75f && ev.has(kind + "_fraco")) kind += "_fraco";
        if (!ev.has(kind)) return;
        for (JsonElement e : ev.getAsJsonArray(kind)) {
            JsonArray a = e.getAsJsonArray();
            play(g, at, a.get(0).getAsString(), a.get(1).getAsFloat() * k, at(a, 2, 1), at(a, 3, 0), at(a, 4, 0));
        }
    }

    /** What he utters by himself between two instants of the movement, and what goes on sounding in his second half. */
    static void says(Guardian g, Motion.Clip c, float from, float to) {
        JsonObject m = table().getAsJsonObject(g.kind.look);
        if (m == null || to <= from) return;
        JsonObject all = m.getAsJsonObject("falas"), peak = table().getAsJsonObject("pico");
        if (all.has(c.name)) for (JsonElement e : all.getAsJsonArray(c.name)) {
            JsonArray a = e.getAsJsonArray();
            String name = a.get(1).getAsString();
            float pitch = at(a, 3, 1), when = Math.max(0, a.get(0).getAsFloat() - (peak.has(name) ? peak.get(name).getAsFloat() / pitch : 0));
            float turn = c.loop ? Mth.floor((to - when) / c.length) * c.length + when : when;
            if (turn >= from && turn < to && turn >= 0) play(g, g.getEyePosition(), name, a.get(2).getAsFloat(), pitch, 0, at(a, 4, 0));
        }
        if (m.has("sempre") && g.second() && !g.isDeadOrDying()) {
            JsonArray a = m.getAsJsonArray("sempre");
            if (g.tickCount % Math.max(1, Math.round(a.get(3).getAsFloat() * 20)) == 0) play(g, g.getEyePosition(), a.get(0).getAsString(), a.get(1).getAsFloat(), a.get(2).getAsFloat(), 0, 0);
        }
    }
}
