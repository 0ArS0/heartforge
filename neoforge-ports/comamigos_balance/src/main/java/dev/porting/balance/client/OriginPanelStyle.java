package dev.porting.balance.client;

import com.cyberday1.neoorigins.api.origin.Origin;
import com.cyberday1.neoorigins.client.ClientPowerCache;
import com.cyberday1.neoorigins.screen.model.OriginDetailViewModel;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * Sorting of an origin's powers for the restyled NeoOrigins detail panel (OriginDetailPanelMixin): active abilities,
 * attributes, passives, weaknesses and resource bars, each with a fitting icon. Uses NeoOrigins' client power cache
 * (type id, active/toggle, hidden); falls back to one plain list when the cache doesn't know the powers.
 * Only touched from the mixin, so NeoOrigins is always present when this class loads.
 */
public final class OriginPanelStyle {
    private OriginPanelStyle() {}

    public enum Kind {
        SIGNATURE("Assinatura do Heartforge", 0xA0571A, 0xFFB347),
        AFFINITY("Afinidades", 0x5B3A8C, 0xC9A0FF),
        ACTIVE("Habilidades ativas", 0xB07A1E, 0xFFC860),
        ATTRIBUTE("Atributos", 0x2F5E8C, 0x7FB2FF),
        PASSIVE("Passivas", 0x3F6E2A, 0x8FE07A),
        WEAKNESS("Fraquezas", 0x8E2A22, 0xFF7A70),
        RESOURCE("Recursos", 0xB0561A, 0xFFA050),
        PLAIN("Poderes", 0x7A5A2A, 0xE0C080);

        public final String title;
        private final int parchment, flat;

        Kind(String title, int parchment, int flat) {
            this.title = title;
            this.parchment = parchment;
            this.flat = flat;
        }

        public int color(boolean flatTheme) {
            return 0xFF000000 | (flatTheme ? flat : parchment);
        }
    }

    public record Entry(Kind kind, String name, String desc, String key, Item icon) {}

    private static final Set<String> ACTIVE_TYPES = Set.of("toggle", "flight", "creative_flight", "become_dragon",
            "summon_minion", "shadow_orb", "js_custom_active", "wraith_phase");
    private static final Set<String> ACTIVE_IDS = Set.of("comamigos_balance:draconic_fire_breath");
    /** Heartforge signatures that predate the sig_ naming. */
    private static final Set<String> SIGNATURE_IDS = Set.of("comamigos_balance:draconic_fire_breath", "comamigos_balance:automaton_core");
    private static final Set<String> WEAK_TYPES = Set.of("damage_in_water", "burn", "breath_out_of_fluid", "food_restriction",
            "restrict_armor", "restrict_items", "projectile_vulnerability", "mobs_target_player", "no_natural_regen");
    private static final Set<String> ATTR_TYPES = Set.of("attribute_modifier", "size_scaling", "break_speed_modifier",
            "dodge_chance", "natural_regen_modifier", "underwater_mining_speed", "modify_damage", "craft_amount_bonus");
    private static final Pattern NEGATIVE_NUMBER = Pattern.compile("(^|[\\s(])[-−]\\s?\\d");

    private static String langOr(String key, String fallback) {
        net.minecraft.locale.Language l = net.minecraft.locale.Language.getInstance();
        return l.has(key) ? l.getOrDefault(key) : fallback;
    }

    static String norm(String s) {
        return Normalizer.normalize(s.toLowerCase(Locale.ROOT), Normalizer.Form.NFD).replaceAll("\\p{M}", "");
    }

    private static boolean negative(String name, String desc) {
        String s = norm(name + " " + desc);
        // negations of something bad are good news ("não sofre dano de queda", "não pode se afogar"...)
        for (String k : new String[] {"nao pode sofrer", "nao sofre", "nao pode se afogar", "nao precisa", "nao o deixa mais lento", "nao consegue te"}) {
            s = s.replace(k, " ");
        }
        s = s.replaceAll("sofre \\d+% menos", " ");
        if (NEGATIVE_NUMBER.matcher(s).find()) return true;
        if (s.contains("mais rapido") && (s.contains("vigor") || s.contains("fome"))) return true;
        for (String k : new String[] {"sofre ", "nao pode", "nao consegue", "fraqueza", "vulnera", "mais lento", "lentidao",
                "penalidade", "nao regenera", "recebe mais dano", "dano extra recebido", "queima ao sol", "queima sob o sol"}) {
            if (s.contains(k)) return true;
        }
        return false;
    }

    private static Kind classify(ResourceLocation id, ClientPowerCache.Entry e, String name, String desc) {
        String t = e.typeId() == null ? "" : e.typeId().getPath();
        if (id.getNamespace().equals("comamigos_balance") && (id.getPath().startsWith("sig_") || SIGNATURE_IDS.contains(id.toString()))) return Kind.SIGNATURE;
        if (id.getNamespace().equals("comamigos_balance") && id.getPath().startsWith("afinidade_")) return Kind.AFFINITY;
        if (id.getNamespace().equals("comamigos_balance") && (id.getPath().startsWith("fardo_") || id.getPath().startsWith("interdito_") || id.getPath().equals("draconic_waterlogged"))) return Kind.WEAKNESS;
        if (e.active() || e.toggle() || t.startsWith("active_") || ACTIVE_TYPES.contains(t) || ACTIVE_IDS.contains(id.toString())) return Kind.ACTIVE;
        if (t.equals("resource")) return Kind.RESOURCE;
        if (WEAK_TYPES.contains(t) || negative(name, desc)) return Kind.WEAKNESS;
        if (ATTR_TYPES.contains(t) || t.startsWith("modify_")) return Kind.ATTRIBUTE;
        return Kind.PASSIVE;
    }

    public static List<Entry> entries(OriginDetailViewModel vm) {
        List<Entry> out = new ArrayList<>();
        if (vm == null) return out;
        List<String> names = vm.powerNames(), descs = vm.powerDescs(), keys = vm.powerKeyTags();
        Origin origin = vm.origin();
        int unknown = 0;
        if (origin != null) {
            for (ResourceLocation id : origin.powers()) {
                ClientPowerCache.Entry e = ClientPowerCache.get(id);
                if (e == null) {
                    unknown++;
                    continue;
                }
                if (e.hidden()) continue;
                // powers with no name/description in their JSON reach the cache empty: use their lang keys, like NeoOrigins does
                String name = e.name() == null ? "" : e.name().getString();
                if (name.isBlank()) name = langOr("power." + id.getNamespace() + "." + id.getPath() + ".name", "");
                if (name.isBlank()) continue;
                String desc = e.description() == null ? "" : e.description().getString();
                if (desc.isBlank()) desc = langOr("power." + id.getNamespace() + "." + id.getPath() + ".description", "");
                Kind kind = classify(id, e, name, desc);
                String key = "";
                int i = names == null ? -1 : names.indexOf(name);
                if (i >= 0 && keys != null && i < keys.size() && keys.get(i) != null) key = keys.get(i);
                if (key.isEmpty() && (ACTIVE_IDS.contains(id.toString()) || id.getPath().startsWith("sig_") && id.getPath().endsWith("_g"))) key = "[" + DragonBreathClient.KEY.getTranslatedKeyMessage().getString() + "]";
                out.add(new Entry(kind, name, desc, key, icon(e.typeId() == null ? "" : e.typeId().getPath(), name, desc)));
            }
        }
        if (out.isEmpty() || unknown > out.size()) {        // the cache doesn't know these powers: plain list as NeoOrigins has it
            out.clear();
            if (names != null) {
                for (int i = 0; i < names.size(); i++) {
                    String d = descs != null && i < descs.size() ? descs.get(i) : "";
                    String k = keys != null && i < keys.size() && keys.get(i) != null ? keys.get(i) : "";
                    out.add(new Entry(Kind.PLAIN, names.get(i), d, k, icon("", names.get(i), d)));
                }
            }
        }
        return out;
    }

    // ------------------------------------------------------------------ icons
    private static Item item(String id) {
        Item it = BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(id));
        return it == Items.AIR ? Items.AMETHYST_SHARD : it;
    }

    private static final String[][] TYPE_ICONS = {
            {"damage_in_water", "water_bucket"}, {"burn", "fire_charge"}, {"breath_out_of_fluid", "pufferfish"},
            {"food_restriction", "rotten_flesh"}, {"restrict_armor", "chainmail_chestplate"}, {"restrict_items", "barrier"},
            {"projectile_vulnerability", "arrow"}, {"lava_vision", "magma_cream"}, {"night_vision", "ender_eye"},
            {"enhanced_vision", "spyglass"}, {"water_breathing", "turtle_helmet"}, {"flight", "elytra"},
            {"creative_flight", "elytra"}, {"elytra_boost", "firework_rocket"}, {"natural_glide", "phantom_membrane"},
            {"scare_entities", "goat_horn"}, {"starting_equipment", "chest"}, {"effect_immunity", "milk_bucket"},
            {"wall_climbing", "vine"}, {"summon_minion", "bone"}, {"size_scaling", "armor_stand"},
            {"dodge_chance", "rabbit_foot"}, {"modify_lava_speed", "lava_bucket"}, {"bare_hand_tool", "iron_pickaxe"},
            {"break_speed_modifier", "iron_pickaxe"}, {"mobs_ignore_player", "zombie_head"}, {"edible_item", "cooked_beef"},
            {"thorns_on_hit", "cactus"}, {"active_teleport", "ender_pearl"}, {"active_dash", "sugar"},
            {"become_dragon", "dragon_head"}, {"invisibility", "fermented_spider_eye"}, {"wraith_phase", "phantom_membrane"},
    };

    private static final String[][] WORD_ICONS = {
            {"imune a fogo", "magma_cream"}, {"imune ao fogo", "magma_cream"}, {"queda", "feather"}, {"fall", "feather"},
            {"fome", "rotten_flesh"}, {"apetite", "rotten_flesh"}, {"vigor", "rotten_flesh"}, {"hunger", "rotten_flesh"},
            {"sopro", "fire_charge"}, {"teleport", "ender_pearl"}, {"ender", "ender_pearl"},
            {"voo", "elytra"}, {"voar", "elytra"}, {"asas", "elytra"}, {"planar", "elytra"},
            {"agua", "water_bucket"}, {"chuva", "water_bucket"}, {"nad", "prismarine_crystals"}, {"respir", "turtle_helmet"},
            {"fogo", "blaze_powder"}, {"chama", "blaze_powder"}, {"lava", "magma_cream"}, {"queim", "blaze_powder"},
            {"gelo", "blue_ice"}, {"frio", "blue_ice"}, {"neve", "snowball"},
            {"noite", "ender_eye"}, {"escur", "ender_eye"}, {"visao", "ender_eye"},
            {"invis", "fermented_spider_eye"}, {"veneno", "spider_eye"},
            {"regener", "glistering_melon_slice"}, {"cura", "glistering_melon_slice"},
            {"vida", "golden_apple"}, {"coracao", "golden_apple"}, {"vitalidade", "golden_apple"},
            {"mana", "lapis_lazuli"}, {"magia", "enchanted_book"}, {"feitic", "enchanted_book"}, {"arcan", "enchanted_book"},
            {"sorte", "rabbit_foot"}, {"fortuna", "rabbit_foot"},
            {"velocidade", "sugar"}, {"rapid", "sugar"}, {"agil", "sugar"},
            {"pulo", "slime_ball"}, {"salto", "slime_ball"},
            {"armadura", "iron_chestplate"}, {"defesa", "shield"}, {"resist", "shield"}, {"escudo", "shield"},
            {"minera", "iron_pickaxe"}, {"picareta", "iron_pickaxe"},
            {"arco", "bow"}, {"flecha", "arrow"},
            {"dano", "iron_sword"}, {"ataque", "iron_sword"}, {"golpe", "iron_sword"}, {"forca", "iron_sword"},
            {"estatura", "armor_stand"}, {"tamanho", "armor_stand"}, {"maior", "armor_stand"}, {"pequen", "armor_stand"},
            {"criaturas", "goat_horn"}, {"feras", "goat_horn"}, {"presenca", "goat_horn"},
            {"experiencia", "experience_bottle"}, {"planta", "wheat_seeds"}, {"colheita", "wheat"}, {"animal", "lead"},
    };

    static Item icon(String type, String name, String desc) {
        for (String[] m : TYPE_ICONS) if (type.equals(m[0])) return item(m[1]);
        String n = norm(name), d = norm(desc);
        for (String[] m : WORD_ICONS) if (n.contains(m[0])) return item(m[1]);
        for (String[] m : WORD_ICONS) if (d.contains(m[0])) return item(m[1]);
        return Items.AMETHYST_SHARD;
    }
}
