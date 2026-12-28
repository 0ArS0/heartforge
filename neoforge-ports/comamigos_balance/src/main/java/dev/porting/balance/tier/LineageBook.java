package dev.porting.balance.tier;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The evolutions that count, as linhagens.py wrote them (three for everyone, more where the race has them) (heartforge_gallery/linhagens.json, the same file the lineage
 * screen reads): what each memory is worth, and how many a form asks for. Both sides may read it.
 */
public final class LineageBook {
    private LineageBook() {}

    /** One memory: id "stage.place", its nature, how much of it is needed, and whether the attempt is all or nothing. */
    public record Memory(String id, int stage, String nature, int total, boolean whole) {}

    /** What a form asks for: memories, different natures, how many may be left over from before, dawns for one to settle. */
    public record Form(List<Memory> memories, int need, int kinds, int old, int dawns, boolean rite) {}

    private static Map<String, List<Form>> races;

    /** Race key of the files ("draconico"...) for a NeoOrigins race id, or "" when it isn't one of the five. */
    public static String key(String race) {
        if (race.startsWith("origins_fantasy:fiend")) return "demon";
        return switch (race) {
            case "neoorigins:draconic" -> "draconico";
            case "comamigos_balance:ent" -> "ent";
            case "origins_fantasy:elf" -> "elfo";
            case FallenHeart.RACE -> "fallen";
            default -> "";
        };
    }

    /** The last form this race can reach by memories today. */
    public static int last(String race) {
        form(race, 1);
        List<Form> f = races.get(race);
        return f == null ? 0 : f.size() - 1;
    }

    /** Index 0 is birth and asks for nothing. */
    public static synchronized Form form(String race, int stage) {
        if (races == null) races = load();
        List<Form> f = races.get(race);
        return f == null || stage < 1 || stage >= f.size() ? null : f.get(stage);
    }

    public static Memory memory(String race, String id) {
        Form f = form(race, id.charAt(0) - '0');
        int i = Integer.parseInt(id.substring(2));
        return f == null || i >= f.memories.size() ? null : f.memories.get(i);
    }

    private static Map<String, List<Form>> load() {
        Map<String, List<Form>> out = new HashMap<>();
        try (var in = new InputStreamReader(LineageBook.class.getResourceAsStream("/heartforge_gallery/linhagens.json"), StandardCharsets.UTF_8)) {
            for (var e : JsonParser.parseReader(in).getAsJsonObject().entrySet()) {
                JsonArray stages = e.getValue().getAsJsonObject().getAsJsonArray("etapas");
                List<Form> forms = new ArrayList<>();
                for (int s = 0; s < stages.size(); s++) {
                    JsonObject o = stages.get(s).getAsJsonObject();
                    if (s > 3 && (o.getAsJsonArray("pede").isEmpty() || o.getAsJsonArray("pede").get(0).getAsJsonArray().size() < 6)) break;   // from here on it is only told
                    List<Memory> memories = new ArrayList<>();
                    JsonArray asks = o.getAsJsonArray("pede");
                    for (int i = 0; i < asks.size(); i++) {
                        JsonArray a = asks.get(i).getAsJsonArray();
                        memories.add(new Memory(s + "." + i, s, a.get(0).getAsString(), a.get(2).getAsInt(), a.get(4).getAsInt() == 1));
                    }
                    forms.add(new Form(memories, o.get("bastam").getAsInt(), o.get("categorias").getAsInt(), o.get("antigas").getAsInt(),
                            o.has("ritmo") ? o.get("ritmo").getAsInt() : 0, s > 3 && o.has("rito")));
                }
                out.put(e.getKey(), forms);
            }
        } catch (Exception ex) {
            com.mojang.logging.LogUtils.getLogger().warn("Lineage book unreadable", ex);
        }
        return out;
    }
}
