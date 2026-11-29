package dev.porting.balance.tier;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.level.BlockGrowFeatureEvent;

/**
 * Oh The Biomes We've Gone: the (red) zelkova sapling rolls its 6 trees with equal weight (3 red + 3 brown = 50/50,
 * BWGTreeGrowers.ZELKOVA). Here it grows red 90% / brown 10% instead. BWGTreeGrower extends the vanilla TreeGrower and
 * only overrides getConfiguredFeature, so vanilla growTree fires NeoForge's BlockGrowFeatureEvent before the sapling is
 * replaced: the feature is re-rolled there. The brown zelkova sapling (always brown) is untouched. No BWG classes are
 * referenced; only registered when biomeswevegone is loaded.
 */
public final class ZelkovaOdds {
    private ZelkovaOdds() {}

    static final float ZELKOVA_BROWN_CHANCE = 0.10f;
    static final ResourceLocation SAPLING = ResourceLocation.fromNamespaceAndPath("biomeswevegone", "zelkova_sapling");

    public static void register(IEventBus bus) {
        bus.addListener(BlockGrowFeatureEvent.class, ZelkovaOdds::onGrow);
    }

    private static void onGrow(BlockGrowFeatureEvent e) {
        if (!(e.getLevel() instanceof ServerLevel l) || e.getFeature() == null) return;   // null: another mod stopped the tree
        if (!SAPLING.equals(BuiltInRegistries.BLOCK.getKey(l.getBlockState(e.getPos()).getBlock()))) return;
        String path = e.getFeature().unwrapKey().map(k -> k.location().getPath()).orElse("");
        if (!path.startsWith("zelkova_tree") && !path.startsWith("brown_zelkova_tree")) return;   // someone else's tree: leave it
        boolean brown = e.getRandom().nextFloat() < ZELKOVA_BROWN_CHANCE;
        int n = 1 + e.getRandom().nextInt(3);
        ResourceKey<ConfiguredFeature<?, ?>> key = ResourceKey.create(Registries.CONFIGURED_FEATURE,
                ResourceLocation.fromNamespaceAndPath("biomeswevegone", (brown ? "brown_zelkova_tree" : "zelkova_tree") + n));
        java.util.Optional<Holder.Reference<ConfiguredFeature<?, ?>>> h =
                l.registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE).getHolder(key);
        if (h.isPresent()) e.setFeature(h.get());          // missing id (renamed by BWG): keep BWG's own roll
    }
}
