package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.Optional;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Ancient saplings: they grow the giant trees of Oh The Biomes We've Gone's Overgrowth Woodlands, the same features
 * worldgen places there (woodlands_tree_large2 = yellow birch, woodlands_tree_large1 = birch, woodlands_tree1 = the big
 * oak with buttress roots, glow berries and shelf fungi).
 * Plain vanilla saplings otherwise (growth speed, bone meal). Obtained from the leaves of those giants, inside that
 * biome (global loot modifiers in data/comamigos_balance/loot_modifiers, 0.08% per leaf), or crafted from 9 common
 * saplings of the same tree (data/comamigos_balance/recipe/ancient_saplings), anywhere. No BWG classes are referenced: without the mod
 * the feature id is missing and the sapling simply never grows.
 */
public final class AncientSaplings {
    private AncientSaplings() {}

    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ComamigosBalance.MOD_ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ComamigosBalance.MOD_ID);

    public static final DeferredBlock<SaplingBlock> YELLOW_BIRCH = sapling("ancient_yellow_birch_sapling", "woodlands_tree_large2", Blocks.BIRCH_SAPLING);
    public static final DeferredBlock<SaplingBlock> BIRCH = sapling("ancient_birch_sapling", "woodlands_tree_large1", Blocks.BIRCH_SAPLING);
    public static final DeferredBlock<SaplingBlock> OAK = sapling("ancient_oak_sapling", "woodlands_tree1", Blocks.OAK_SAPLING);
    public static final DeferredItem<BlockItem> YELLOW_BIRCH_ITEM = ITEMS.registerSimpleBlockItem(YELLOW_BIRCH);
    public static final DeferredItem<BlockItem> BIRCH_ITEM = ITEMS.registerSimpleBlockItem(BIRCH);
    public static final DeferredItem<BlockItem> OAK_ITEM = ITEMS.registerSimpleBlockItem(OAK);

    private static DeferredBlock<SaplingBlock> sapling(String id, String bwgFeature, net.minecraft.world.level.block.Block base) {
        return BLOCKS.register(id, () -> new SaplingBlock(
                new TreeGrower(ComamigosBalance.MOD_ID + ":" + id, Optional.empty(),
                        Optional.of(ResourceKey.create(Registries.CONFIGURED_FEATURE,
                                ResourceLocation.fromNamespaceAndPath("biomeswevegone", bwgFeature))),
                        Optional.empty()),
                BlockBehaviour.Properties.ofFullCopy(base)));
    }

    public static void register(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
    }

    public static void fillTab(CreativeModeTab.Output out) {
        out.accept(YELLOW_BIRCH_ITEM.get());
        out.accept(BIRCH_ITEM.get());
        out.accept(OAK_ITEM.get());
    }
}
