package dev.porting.balance.tier;

import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.common.crafting.DataComponentIngredient;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.brewing.IBrewingRecipe;
import net.neoforged.neoforge.event.brewing.RegisterBrewingRecipesEvent;

/**
 * Elixir Purificador on the Brewing Stand: Awkward Potion + honey -> Elixir I, then each level = the previous elixir +
 * one item that counters that heart's curse. Mod items fall back to vanilla ones when the mod is missing.
 */
public final class ElixirBrewing {
    private ElixirBrewing() {}

    /** Ingredient that upgrades the elixir to level L (index = L). Entries: preferred id, vanilla fallback. */
    private static final String[][] INGREDIENT = {
            {},
            {"minecraft:honey_bottle", "minecraft:honey_bottle"},          // I   indigestion
            {"minecraft:golden_apple", "minecraft:golden_apple"},          // II  brass heart (max health)
            {"irons_spellbooks:frozen_bone", "minecraft:blue_ice"},        // III magma fever
            {"minecraft:ghast_tear", "minecraft:ghast_tear"},              // IV  withering blood (healing)
            {"iceandfire:ambrosia", "minecraft:phantom_membrane"},         // V   dragon weight
            {"minecraft:heart_of_the_sea", "minecraft:heart_of_the_sea"},  // VI  drowned lungs
            {"minecraft:nether_star", "minecraft:nether_star"},            // VII void within
    };

    /** The item that brews elixir level {@code level} (also shown in the previous level's tooltip). */
    public static Item ingredientFor(int level) {
        if (level < 1 || level >= INGREDIENT.length) return Items.AIR;
        Item preferred = BuiltInRegistries.ITEM.get(ResourceLocation.parse(INGREDIENT[level][0]));
        return preferred != Items.AIR ? preferred : BuiltInRegistries.ITEM.get(ResourceLocation.parse(INGREDIENT[level][1]));
    }

    /** How elixir {@code level} is brewed, for tooltips: "Poção Estranha + Garrafa de Mel" / "Elixir Purificador I + Maçã Dourada". */
    public static net.minecraft.network.chat.MutableComponent recipeText(int level) {
        net.minecraft.network.chat.MutableComponent base = level == 1
                ? net.minecraft.network.chat.Component.literal("Poção Estranha")
                : net.minecraft.network.chat.Component.literal("Elixir Purificador " + Tiers.ROMAN[level - 1]);
        return base.append(" + ").append(ingredientFor(level).getDescription());
    }

    record Step(int level) implements IBrewingRecipe {
        @Override
        public boolean isInput(ItemStack stack) {
            if (level == 1) {
                PotionContents pc = stack.get(DataComponents.POTION_CONTENTS);
                return stack.is(Items.POTION) && pc != null && pc.is(Potions.AWKWARD);
            }
            return stack.is(ModItems.ELIXIRS.get(level - 2).get());
        }

        @Override
        public boolean isIngredient(ItemStack stack) {
            return stack.is(ingredientFor(level));
        }

        @Override
        public ItemStack getOutput(ItemStack input, ItemStack ingredient) {
            return isInput(input) && isIngredient(ingredient) ? new ItemStack(ModItems.ELIXIRS.get(level - 1).get()) : ItemStack.EMPTY;
        }
    }

    /**
     * Registered as NeoForge's standard BrewingRecipe (input/ingredient/output ingredients), so EMI and JEI can list
     * them and show them with R/U. The Step class above documents the same logic.
     */
    public static void register(IEventBus gameBus) {
        gameBus.addListener(RegisterBrewingRecipesEvent.class, e -> {
            for (int l = 1; l <= 7; l++) {
                Ingredient input = l == 1
                        ? DataComponentIngredient.of(false, DataComponents.POTION_CONTENTS, new PotionContents(Potions.AWKWARD), Items.POTION)
                        : Ingredient.of(ModItems.ELIXIRS.get(l - 2).get());
                e.getBuilder().addRecipe(input, Ingredient.of(ingredientFor(l)), new ItemStack(ModItems.ELIXIRS.get(l - 1).get()));
            }
        });
    }
}
