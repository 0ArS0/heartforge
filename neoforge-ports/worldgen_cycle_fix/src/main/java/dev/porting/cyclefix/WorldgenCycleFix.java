package dev.porting.cyclefix;

import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.AddPackFindersEvent;

/**
 * Terralith 2.6.2 and Oh The Biomes We've Gone 2.6.3 order their vegetation features in a way that forms a
 * cycle across windswept_savanna, sunflower_plains, skylands_spring, coconino_meadow and sakura_grove
 * ("Feature order cycle found"), so no chunk can be decorated and world loading hangs at 0%.
 * This mod ships an always-on, top-priority data pack that overrides biomeswevegone:coconino_meadow with
 * patch_sunflower placed before patch_grass_normal, which breaks the cycle (verified against all 203
 * overworld biomes of the pack).
 */
@Mod(WorldgenCycleFix.MOD_ID)
public class WorldgenCycleFix {
    public static final String MOD_ID = "worldgen_cycle_fix";

    public WorldgenCycleFix(IEventBus modBus) {
        modBus.addListener(AddPackFindersEvent.class, event -> {
            if (event.getPackType() == PackType.SERVER_DATA) {
                event.addPackFinders(
                        ResourceLocation.fromNamespaceAndPath(MOD_ID, "resourcepacks/cyclefix"),
                        PackType.SERVER_DATA,
                        Component.literal("Worldgen cycle fix (Terralith + BWG)"),
                        PackSource.BUILT_IN,
                        true,
                        Pack.Position.TOP);
            }
        });
    }
}
