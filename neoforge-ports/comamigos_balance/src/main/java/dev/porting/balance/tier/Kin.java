package dev.porting.balance.tier;

import java.util.List;
import java.util.function.Predicate;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.AbstractSkullBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.StainedGlassBlock;
import net.minecraft.world.level.block.StainedGlassPaneBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.fml.ModList;

/**
 * The five lineages that have a place of their own (Lair): what it is made of, what counts as treasure there and how the pieces that raise it
 * are made ready (LairPiece). The rules, levels and numbers of the place itself are the same for all. The names of the blocks, items, files
 * and texts come from here; gen_altars.py writes the files of the four altars, gen_lair.py those of the lair.
 */
public enum Kin {
    DRACONIC("draconic", WingLoad.DRACONIC, "ember_heart", "ember_lair_", List.of("lair_claws", "lair_ribs", "lair_skull", "lair_crown"),
            new int[] {0, 0, 7, 21, 42, 70}, 200, ParticleTypes.FLAME, ParticleTypes.LAVA, SoundEvents.ENDER_DRAGON_GROWL, List.of()),
    /** Each Pacto Infernal signed with the piece in his hand is one seal. */
    DEMON("demon", "origins_fantasy:fiend", "pact_altar", "pact_altar_", List.of("demon_horns", "demon_ram", "demon_seal", "demon_crown"),
            new int[] {0, 0, 1, 2, 3, 4}, 7200, ParticleTypes.SOUL_FIRE_FLAME, ParticleTypes.LAVA, SoundEvents.WITHER_SPAWN, List.of(
            tag("candle", 1, BlockTags.CANDLES), ids("soul", 3, "soul_lantern", "soul_campfire"), ids("quartz", 1, "quartz_block"), ids("magma", 3, "magma_block"),
            ids("blackstone", 5, "gilded_blackstone"), ids("crying", 5, "crying_obsidian"), ids("anchor", 15, "respawn_anchor"), ids("debris", 75, "ancient_debris"))),
    /** Moonlight on the water: every second with his feet in it and the piece in his hand, at night, under the open sky. */
    ELF("elf", "origins_fantasy:elf", "moon_mirror", "moon_mirror_", List.of("elf_cup", "elf_arch", "elf_astrolabe", "elf_diadem"),
            new int[] {0, 0, 40, 90, 150, 240}, 100, ParticleTypes.END_ROD, ParticleTypes.END_ROD, SoundEvents.BEACON_ACTIVATE, List.of(
            tag("candle", 1, BlockTags.CANDLES), new Treasure("glass", 1, s -> s.getBlock() instanceof StainedGlassBlock || s.getBlock() instanceof StainedGlassPaneBlock),
            ids("lantern", 2, "lantern", "soul_lantern"), ids("shelf", 3, "bookshelf", "chiseled_bookshelf"), ids("amethyst", 3, "amethyst_block"), ids("glowstone", 3, "glowstone"),
            ids("sea", 3, "sea_lantern"), ids("rod", 3, "end_rod"), tag("flower", 1, BlockTags.FLOWERS), ids("table", 15, "enchanting_table"), ids("conduit", 75, "conduit"),
            store("lapis", 3), store("silver", 5))),
    /** Every second rooted in his own ground with the piece in his hand. */
    ENT("ent", EntRace.RACE, "mother_seed", "mother_seed_", List.of("ent_sprout", "ent_knot", "ent_mask", "ent_crown"),
            new int[] {0, 0, 9, 18, 27, 36}, 600, ParticleTypes.HAPPY_VILLAGER, ParticleTypes.COMPOSTER, SoundEvents.ROOTED_DIRT_PLACE, List.of(
            ids("rare_flower", 15, "torchflower", "pitcher_plant"), ids("blossom", 40, "spore_blossom"), tag("flower", 1, BlockTags.FLOWERS), tag("sapling", 2, BlockTags.SAPLINGS),
            tag("crop", 1, BlockTags.CROPS), tag("wood", 1, BlockTags.LOGS), ids("moss", 1, "moss_block"), ids("mushroom", 1, "red_mushroom", "brown_mushroom", "red_mushroom_block", "brown_mushroom_block"),
            ids("azalea", 3, "azalea", "flowering_azalea"), tag("hive", 15, BlockTags.BEEHIVES), ids("honey", 5, "honey_block"), ids("comb", 3, "honeycomb_block"))),
    /** Each beat of the open Vazio with the piece in his hand. */
    FALLEN("fallen", FallenHeart.RACE, "broken_reliquary", "broken_reliquary_", List.of("fallen_urn", "fallen_hand", "fallen_ribs", "fallen_crown"),
            new int[] {0, 0, 4, 10, 20, 30}, 1200, ParticleTypes.SCULK_SOUL, ParticleTypes.REVERSE_PORTAL, SoundEvents.WARDEN_HEARTBEAT, List.of(
            tag("candle", 1, BlockTags.CANDLES), ids("chain", 1, "chain"), ids("bone", 2, "bone_block"), ids("sculk", 3, "sculk"), ids("amethyst", 3, "amethyst_block"),
            ids("soul", 3, "soul_lantern", "soul_campfire"), ids("crying", 5, "crying_obsidian"), ids("sensor", 10, "sculk_sensor", "calibrated_sculk_sensor"),
            ids("shrieker", 40, "sculk_shrieker"), ids("catalyst", 40, "sculk_catalyst"), ids("anchor", 15, "respawn_anchor"), store("iron", 3)));

    /** One kind of treasure: what a block of it is worth and which blocks are it. */
    record Treasure(String name, int worth, Predicate<BlockState> is) {}

    /** What every altar takes, whoever it belongs to: a rich hoard is rich anywhere. */
    private static final List<Treasure> COMMON = List.of(store("gold", 10), store("emerald", 15), store("diamond", 40), store("netherite", 150), ids("beacon", 250, "beacon"),
            new Treasure("skull", 40, s -> s.getBlock() instanceof AbstractSkullBlock));
    /** The Ent also counts how many different plants live around the seed: each species is worth 20, up to 32 of them. */
    static final int SPECIES = 20, MOST_SPECIES = 32;

    public final String id, race, core, part;
    public final List<String> pieces;
    final int[] need;                       // what a piece asks for, by form
    final int cools;                        // ticks until it loses one of them
    final ParticleOptions spark, burst;
    final SoundEvent voice;
    private final List<Treasure> treasure;

    Kin(String id, String race, String core, String part, List<String> pieces, int[] need, int cools, ParticleOptions spark, ParticleOptions burst, SoundEvent voice, List<Treasure> treasure) {
        this.id = id;
        this.race = race;
        this.core = core;
        this.part = part;
        this.pieces = pieces;
        this.need = need;
        this.cools = cools;
        this.spark = spark;
        this.burst = burst;
        this.voice = voice;
        this.treasure = treasure;
    }

    private static Treasure ids(String name, int worth, String... ids) {
        List<String> all = List.of(ids);
        return new Treasure(name, worth, s -> {
            ResourceLocation id = BuiltInRegistries.BLOCK.getKey(s.getBlock());
            return id.getNamespace().equals("minecraft") && all.contains(id.getPath());
        });
    }

    private static Treasure tag(String name, int worth, TagKey<Block> tag) { return new Treasure(name, worth, s -> s.is(tag)); }

    private static Treasure store(String metal, int worth) { return tag(metal, worth, TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath("c", "storage_blocks/" + metal))); }

    /** The lineage of whoever this is, or null if it has no place of its own. */
    static Kin of(Player p) {
        if (!(p instanceof ServerPlayer sp) || !ModList.get().isLoaded("neoorigins")) return null;
        String race = OriginsCompat.race(sp);
        for (Kin k : values()) if (k.race.equals(race)) return k;
        return null;
    }

    /** The name of a sculpture's file. */
    public String file(int form) { return this == DRACONIC ? String.valueOf(form) : id + "_" + form; }

    /** Where its texts are. */
    String text(String key) { return "comamigos_balance.lair." + (this == DRACONIC ? "" : id + ".") + key; }

    /** The name of the meter that shows a piece being made ready (client/ForgeMeter). */
    public String meter() { return text("meter"); }

    /** What this block is worth here, or null. */
    Treasure of(BlockState s) {
        if (s.isAir()) return null;
        for (Treasure t : treasure) if (t.is.test(s)) return t;
        for (Treasure t : COMMON) if (t.is.test(s)) return t;
        return null;
    }
}
