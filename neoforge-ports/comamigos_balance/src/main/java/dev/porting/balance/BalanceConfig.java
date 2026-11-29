package dev.porting.balance;

import net.neoforged.neoforge.common.ModConfigSpec;

/** config/comamigos_balance-common.toml */
public final class BalanceConfig {
    public static final ModConfigSpec SPEC;
    private static final ModConfigSpec.IntValue STRUCTURE_MIN_DISTANCE;
    private static final ModConfigSpec.ConfigValue<java.util.List<? extends String>> PRIORITY_RULES;
    private static final ModConfigSpec.ConfigValue<java.util.List<? extends String>> CUSTOM_DATA_TIERS;
    private static final ModConfigSpec.DoubleValue ARMOR_PENALTY;
    private static final ModConfigSpec.IntValue SLOWNESS_PER_TIER;
    private static final ModConfigSpec.DoubleValue WEAPON_PENALTY;
    private static final ModConfigSpec.IntValue WEAKNESS_PER_TIER;
    private static final ModConfigSpec.DoubleValue DURABILITY_BASE;
    private static final ModConfigSpec.ConfigValue<java.util.List<? extends String>> NATURAL_SPAWN_CHANCE;
    private static final ModConfigSpec.ConfigValue<java.util.List<? extends String>> CREATURE_SPAWN_CHANCE;
    /** Common vampires were everywhere at night even at a tenth of their numbers; the baron and the hunters keep the mod-wide rule. */
    public static final java.util.List<String> DEFAULT_CREATURE_SPAWN_CHANCE = java.util.List.of(
            "vampirism:vampire=0.015", "vampirism:vampire_imob=0.015", "vampirism:advanced_vampire=0.02", "vampirism:advanced_vampire_imob=0.02");
    private static final ModConfigSpec.DoubleValue MONSTER_CHANCE_TIER1;
    private static final ModConfigSpec.IntValue MONSTER_CAP_TIER1;
    private static final ModConfigSpec.DoubleValue MONSTER_CAP_PER_TIER;
    private static final ModConfigSpec.IntValue MONSTER_CAP_RADIUS;
    private static final ModConfigSpec.IntValue CALM_RADIUS;
    private static final ModConfigSpec.DoubleValue CALM_FACTOR;
    public static final java.util.List<String> DEFAULT_NATURAL_SPAWN_CHANCE = java.util.List.of("vampirism=0.1", "werewolves=0.35", "born_in_chaos_v1=0.5", "mythsandlegends=0.5");
    public static final java.util.List<String> DEFAULT_CUSTOM_DATA_TIERS = java.util.List.of("stellarity.special_item=7");
    public static final java.util.List<String> DEFAULT_RULES = java.util.List.of(
            // 0 = ignored by the rule, 1 = small, 2 = default, 3 = temples/outposts, 4 = bosses/dungeons, 5 = villages
            "mmr:*=0", "hopo:underwater_city=3", "hopo:underwater_*=1", "hopo:portal_ruined=1", "dwarfs_tyranny:village=0",
            "cataclysm:*=4", "dungeons_arise:*=4", "bosses_of_mass_destruction:*=4", "mowziesmobs:*=4",
            "irons_spellbooks:*=4", "block_factorys_bosses:*=4", "aquamirae:*=4", "mythsandlegends:*=4",
            "iceandfire:pixie_village=3", "iceandfire:graveyard=3", "iceandfire:*=4",
            "terralith:rare_dungeon=4", "vampirism:mother=4", "minecraft:woodland_mansions=4", "minecraft:ocean_monuments=4",
            "minecraft:villages=3", "biomeswevegone:villages=3", "terralith:rare_village=3",
            "minecraft:pillager_outposts=3", "minecraft:desert_pyramids=3", "minecraft:jungle_temples=3", "minecraft:swamp_huts=3",
            "minecraft:igloos=3", "minecraft:trail_ruins=3", "minecraft:shipwrecks=3", "minecraft:ocean_ruins=3",
            "mtr:*=3", "vampirism:hunter_camp=1", "vampirism:*=3", "biomeswevegone:aspen_manors=3", "biomeswevegone:prairie_houses=3", "biomeswevegone:bog_trial=3",
            "born_in_chaos_v1:grave*=1", "mvs:*=1", "supplementaries:road_signs=1", "botania:*=1", "bosa:*=1", "terralith:rubble=1");

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.push("structures");
        STRUCTURE_MIN_DISTANCE = b
                .comment("Minimum distance, in chunks, between two structures of different structure sets.",
                        "The rarer structure (bigger spacing) wins; the other one is not generated. 0 = disabled.",
                        "Sets in the tag #comamigos_balance:spacing_exempt are ignored. Only affects new chunks.")
                .defineInRange("minDistanceChunks", 8, 0, 64);
        PRIORITY_RULES = b
                .comment("Priority classes: \"namespace:path=class\", wildcards with *. First match wins; unmatched = 2.",
                        "When two structures would be too close, the higher class wins (ties: bigger spacing, then id).",
                        "Class 0 = the set is ignored by the rule.")
                .defineListAllowEmpty("priorityRules", DEFAULT_RULES, () -> "ns:*=2", o -> o instanceof String);
        b.pop();
        b.push("tiers");
        CUSTOM_DATA_TIERS = b
                .comment("Items marked only by a custom_data key (datapack items such as Stellarity) and the tier they need:",
                        "\"key=tier\". Gear tiers otherwise come from the item tags comamigos_balance:tier_2 .. tier_8.")
                .defineListAllowEmpty("customDataTiers", DEFAULT_CUSTOM_DATA_TIERS, () -> "key=2", o -> o instanceof String);
        ARMOR_PENALTY = b
                .comment("Armor above the server tier can be worn, but each piece loses this fraction of its armor and",
                        "toughness per tier of difference (0.25 = -25% per tier, capped at 100%).")
                .defineInRange("armorPenaltyPerTier", 0.25, 0.0, 1.0);
        SLOWNESS_PER_TIER = b
                .comment("Slowness levels per tier of difference, using the biggest difference among the worn pieces",
                        "(1 = +1 tier gives Slowness I, +2 gives Slowness II...). 0 = no slowness.")
                .defineInRange("slownessPerTier", 1, 0, 5);
        WEAPON_PENALTY = b
                .comment("Melee weapons above the server tier deal this fraction less damage per tier of difference",
                        "(0.25 = -25% per tier; at 100% they deal no damage). Other locked items (bows, staffs...) stay blocked.")
                .defineInRange("weaponPenaltyPerTier", 0.25, 0.0, 1.0);
        WEAKNESS_PER_TIER = b
                .comment("Weakness levels per tier of difference while such a weapon is in the main hand. 0 = none.")
                .defineInRange("weaknessPerTier", 1, 0, 5);
        DURABILITY_BASE = b
                .comment("Armor and weapons above the tier lose durability faster: base^difference (2 = x2, x4, x8...). 1 = off.")
                .defineInRange("durabilityBase", 2.0, 1.0, 4.0);
        b.pop();
        b.push("spawns");
        NATURAL_SPAWN_CHANCE = b
                .comment("Chance that a NATURAL spawn of a mod's mobs is allowed: \"namespace=chance\" (0..1).",
                        "Only natural spawning is filtered: structures, spawners, villages, camps, eggs and commands are untouched.")
                .defineListAllowEmpty("naturalSpawnChance", DEFAULT_NATURAL_SPAWN_CHANCE, () -> "ns=1.0", o -> o instanceof String);
        CREATURE_SPAWN_CHANCE = b
                .comment("Same, for one creature: \"namespace:creature=chance\". Wins over the mod-wide rule above.")
                .defineListAllowEmpty("creatureSpawnChance", DEFAULT_CREATURE_SPAWN_CHANCE, () -> "ns:creature=1.0", o -> o instanceof String);
        MONSTER_CHANCE_TIER1 = b
                .comment("Overworld hostile natural spawns: chance allowed at tier I. Grows linearly to 1.0 at tier VI.")
                .defineInRange("monsterChanceTier1", 0.5, 0.0, 1.0);
        MONSTER_CAP_TIER1 = b
                .comment("Overworld: max hostile mobs within monsterCapRadius of a new natural spawn, at tier I.")
                .defineInRange("monsterCapTier1", 8, 0, 200);
        MONSTER_CAP_PER_TIER = b
                .comment("Extra hostile mobs allowed per tier above I (tier VIII = tier1 + 7 * this).")
                .defineInRange("monsterCapPerTier", 3.0, 0.0, 50.0);
        MONSTER_CAP_RADIUS = b
                .comment("Radius (blocks) counted for the hostile cap. 0 = no cap.")
                .defineInRange("monsterCapRadius", 48, 0, 128);
        CALM_RADIUS = b
                .comment("Within this distance of the world spawn the cap is lower (calmer start). 0 = off.")
                .defineInRange("spawnCalmRadius", 1500, 0, 100000);
        CALM_FACTOR = b
                .comment("Cap multiplier right at the world spawn; grows linearly to 1.0 at spawnCalmRadius.")
                .defineInRange("spawnCalmFactor", 0.5, 0.0, 1.0);
        b.pop();
        SPEC = b.build();
    }

    private BalanceConfig() {}

    public static java.util.List<? extends String> priorityRules() {
        return SPEC.isLoaded() ? PRIORITY_RULES.get() : DEFAULT_RULES;
    }

    public static double armorPenaltyPerTier() {
        return SPEC.isLoaded() ? ARMOR_PENALTY.get() : 0.25;
    }

    /** Chance (0..1) that a natural spawn of an entity from {@code namespace} is allowed (1 = untouched). */
    public static double naturalSpawnChance(net.minecraft.resources.ResourceLocation id) {
        String full = id.toString();
        for (String rule : SPEC.isLoaded() ? CREATURE_SPAWN_CHANCE.get() : DEFAULT_CREATURE_SPAWN_CHANCE) {
            int eq = rule.lastIndexOf('=');
            if (eq > 0 && rule.substring(0, eq).trim().equals(full)) {
                try { return Double.parseDouble(rule.substring(eq + 1).trim()); } catch (NumberFormatException ignored) { }
            }
        }
        return naturalSpawnChance(id.getNamespace());
    }

    public static double naturalSpawnChance(String namespace) {
        for (String rule : SPEC.isLoaded() ? NATURAL_SPAWN_CHANCE.get() : DEFAULT_NATURAL_SPAWN_CHANCE) {
            int eq = rule.lastIndexOf('=');
            if (eq > 0 && rule.substring(0, eq).trim().equals(namespace)) {
                try { return Double.parseDouble(rule.substring(eq + 1).trim()); } catch (NumberFormatException ignored) { }
            }
        }
        return 1.0;
    }

    public static double monsterChance(int tier) {
        double t1 = SPEC.isLoaded() ? MONSTER_CHANCE_TIER1.get() : 0.5;
        return Math.min(1.0, t1 + (1.0 - t1) * (tier - 1) / 5.0);
    }

    public static int monsterCapTier1() {
        return SPEC.isLoaded() ? MONSTER_CAP_TIER1.get() : 8;
    }

    public static double monsterCapPerTier() {
        return SPEC.isLoaded() ? MONSTER_CAP_PER_TIER.get() : 3.0;
    }

    public static int monsterCapRadius() {
        return SPEC.isLoaded() ? MONSTER_CAP_RADIUS.get() : 48;
    }

    public static int spawnCalmRadius() {
        return SPEC.isLoaded() ? CALM_RADIUS.get() : 1500;
    }

    public static double spawnCalmFactor() {
        return SPEC.isLoaded() ? CALM_FACTOR.get() : 0.5;
    }

    public static double weaponPenaltyPerTier() {
        return SPEC.isLoaded() ? WEAPON_PENALTY.get() : 0.25;
    }

    public static int weaknessPerTier() {
        return SPEC.isLoaded() ? WEAKNESS_PER_TIER.get() : 1;
    }

    public static double durabilityBase() {
        return SPEC.isLoaded() ? DURABILITY_BASE.get() : 2.0;
    }

    public static int slownessPerTier() {
        return SPEC.isLoaded() ? SLOWNESS_PER_TIER.get() : 1;
    }

    public static java.util.List<? extends String> customDataTiers() {
        return SPEC.isLoaded() ? CUSTOM_DATA_TIERS.get() : DEFAULT_CUSTOM_DATA_TIERS;
    }

    public static int structureMinDistanceChunks() {
        // Worldgen can run before configs are loaded on some threads; fall back to the default.
        return SPEC.isLoaded() ? STRUCTURE_MIN_DISTANCE.get() : 12;
    }
}
