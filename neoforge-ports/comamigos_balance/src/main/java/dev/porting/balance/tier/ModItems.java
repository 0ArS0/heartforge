package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModItems {
    private ModItems() {}

    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ComamigosBalance.MOD_ID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ComamigosBalance.MOD_ID);

    /** Index = tier (2..8). */
    public static final List<DeferredItem<TierHeartItem>> TIER_HEARTS = new ArrayList<>();
    /** Hearts dropped by the key bosses (ingredients of the tier hearts). */
    public static final String[] BOSS_HEARTS = BossHeartIds.IDS;
    public static final List<DeferredItem<BossHeartItem>> BOSS_HEART_ITEMS = new ArrayList<>();
    public static final List<DeferredItem<Item>> INCOMPLETE = new ArrayList<>();
    public static final List<DeferredItem<ElixirItem>> ELIXIRS = new ArrayList<>();
    /** Creative/admin only: resets the progression. No recipe. */
    public static DeferredItem<TierResetItem> RESET;
    public static DeferredItem<BossCompassItem> BOSS_COMPASS;
    public static DeferredItem<BossCompassItem> BOSS_COMPASS_ATTUNED;
    /** Quest reward bags, index = rank (0 Comum .. 5 Mítica). */
    public static final List<DeferredItem<BagItem>> BAGS = new ArrayList<>();
    /** Tomo do Esquecimento: talent respec (rare, loot bags). */
    public static DeferredItem<RespecItem> RESPEC;
    /** Bornal de Couro: 9-slot stopgap backpack. */
    public static DeferredItem<SatchelItem> SATCHEL;
    /** Manopla de Demolição: area clearing with the building tool. */
    public static DeferredItem<DemolitionGauntletItem> GAUNTLET;

    static {
        TIER_HEARTS.add(null);
        TIER_HEARTS.add(null);
        for (int t = 2; t <= TierData.MAX; t++) {
            final int tier = t;
            // no food value: it is a lump of forged materials, not a meal (eating it curses you, see Curses)
            FoodProperties food = new FoodProperties.Builder().nutrition(0).saturationModifier(0f).alwaysEdible().build();
            TIER_HEARTS.add(ITEMS.registerItem("tier_heart_" + t, p -> new TierHeartItem(p, tier),
                    new Item.Properties().stacksTo(1).food(food).fireResistant()
                            .rarity(t >= 7 ? Rarity.EPIC : t >= 5 ? Rarity.RARE : Rarity.UNCOMMON)));
        }
        // transitional items of the Create sequenced assembly recipes (tiers IV..VIII)
        for (int t = 4; t <= TierData.MAX; t++) {
            INCOMPLETE.add(ITEMS.registerSimpleItem("incomplete_tier_heart_" + t, new Item.Properties().stacksTo(1).fireResistant()));
        }
        // Elixir Purificador I..VII: level L cures the curses of hearts II..L+1
        for (int l = 1; l <= 7; l++) {
            final int lvl = l;
            ELIXIRS.add(ITEMS.registerItem("purifying_elixir_" + l, p -> new ElixirItem(p, lvl),
                    new Item.Properties().stacksTo(1).rarity(l >= 6 ? Rarity.EPIC : l >= 4 ? Rarity.RARE : Rarity.UNCOMMON)));
        }
        BOSS_COMPASS = ITEMS.registerItem("boss_compass", BossCompassItem::new,
                new Item.Properties().stacksTo(1).rarity(Rarity.RARE));
        // attuned compass: a separate item so recipe viewers show the attunements under "uses" of the plain compass
        BOSS_COMPASS_ATTUNED = ITEMS.registerItem("boss_compass_attuned", BossCompassItem::new,
                new Item.Properties().stacksTo(1).rarity(Rarity.EPIC));
        for (int r = 0; r < BagContents.BAGS.length; r++) {
            final int rank = r;
            BAGS.add(ITEMS.registerItem("loot_bag_" + BagContents.BAGS[r].key(), p -> new BagItem(p, rank),
                    new Item.Properties().stacksTo(64).rarity(r >= 3 ? Rarity.EPIC : r >= 2 ? Rarity.RARE : r >= 1 ? Rarity.UNCOMMON : Rarity.COMMON)));
        }
        GAUNTLET = ITEMS.registerItem("demolition_gauntlet", DemolitionGauntletItem::new, new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON));
        SATCHEL = ITEMS.registerItem("leather_satchel", SatchelItem::new, new Item.Properties().stacksTo(1));
        RESPEC = ITEMS.registerItem("respec_tome", RespecItem::new, new Item.Properties().stacksTo(16).rarity(Rarity.EPIC));
        RESET = ITEMS.registerItem("tier_reset", TierResetItem::new,
                new Item.Properties().stacksTo(1).fireResistant().rarity(Rarity.EPIC));
        // boss hearts: rarity by tier, edible (buffs + debuffs), data generated from bosses.json
        for (BossHeartItem.Def def : BossHeartIds.DEFS) {
            BOSS_HEART_ITEMS.add(ITEMS.registerItem(def.id(), p -> new BossHeartItem(p, def), BossHeartItem.properties(def)));
        }
    }

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatableWithFallback("itemGroup.comamigos_balance", "Heartforge"))
            .icon(() -> new ItemStack(TIER_HEARTS.get(2).get()))
            .displayItems((params, out) -> {
                for (int t = 2; t <= TierData.MAX; t++) out.accept(TIER_HEARTS.get(t).get());
                for (DeferredItem<BossHeartItem> i : BOSS_HEART_ITEMS) out.accept(i.get());
                for (DeferredItem<ElixirItem> i : ELIXIRS) out.accept(i.get());
                out.accept(dev.porting.balance.guardian.Wake.LAMP.get());
                for (String who : dev.porting.balance.guardian.Wake.NAMES) out.accept(dev.porting.balance.guardian.Wake.lamp(who));
                for (String who : dev.porting.balance.guardian.Wake.NAMES) {
                    out.accept(dev.porting.balance.guardian.Wake.flask(who));
                    out.accept(dev.porting.balance.guardian.Wake.bucket(who));
                }
                for (var egg : dev.porting.balance.guardian.Guardians.EGGS) out.accept(egg.get());
                out.accept(BOSS_COMPASS.get());
                for (DeferredItem<BagItem> i : BAGS) out.accept(i.get());
                out.accept(SATCHEL.get());
                out.accept(GAUNTLET.get());
                out.accept(RESPEC.get());
                out.accept(RESET.get());
                for (DeferredItem<? extends Item> i : Lair.GOODS) out.accept(i.get());
                dev.porting.balance.statue.BossStatue.fillTab(out);
                AncientSaplings.fillTab(out);
            })
            .build());

    public static final DeferredRegister<net.minecraft.world.effect.MobEffect> EFFECTS =
            DeferredRegister.create(Registries.MOB_EFFECT, ComamigosBalance.MOD_ID);
    public static final DeferredHolder<net.minecraft.world.effect.MobEffect, NetherHeatEffect> NETHER_HEAT =
            EFFECTS.register("nether_heat", NetherHeatEffect::new);
    public static final DeferredHolder<net.minecraft.world.effect.MobEffect, HeavyWeaponEffect> HEAVY_WEAPON =
            EFFECTS.register("heavy_weapon", HeavyWeaponEffect::new);
    public static final DeferredHolder<net.minecraft.world.effect.MobEffect, InexperienceEffect> INEXPERIENCE =
            EFFECTS.register("inexperience", InexperienceEffect::new);
    public static final DeferredHolder<net.minecraft.world.effect.MobEffect, ShakyAimEffect> SHAKY_AIM =
            EFFECTS.register("shaky_aim", ShakyAimEffect::new);
    /** Automaton core status (indicators only; the speed itself is handled by AutomatonCore). */
    public static final DeferredHolder<net.minecraft.world.effect.MobEffect, CoreStateEffect> CORE_OPEN =
            EFFECTS.register("core_open", () -> new CoreStateEffect(net.minecraft.world.effect.MobEffectCategory.BENEFICIAL, 0x3FC8E8));
    public static final DeferredHolder<net.minecraft.world.effect.MobEffect, CoreStateEffect> CORE_OVERLOAD =
            EFFECTS.register("core_overload", () -> new CoreStateEffect(net.minecraft.world.effect.MobEffectCategory.HARMFUL, 0xD23C2E));

    static {
        Curses.register(EFFECTS);
    }

    public static void register(IEventBus modBus) {
        ITEMS.register(modBus);
        TABS.register(modBus);
        EFFECTS.register(modBus);
    }
}
