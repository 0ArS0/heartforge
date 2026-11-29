package dev.porting.balance.client;

import dev.porting.balance.tier.ModItems;
import net.minecraft.client.renderer.item.CompassItemPropertyFunction;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.component.LodestoneTracker;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

/** The Bússola da Forja needle: vanilla compass angle function, aimed at the target written by the server. */
public final class CompassClient {
    private CompassClient() {}

    public static void register(IEventBus modBus) {
        modBus.addListener(FMLClientSetupEvent.class, e -> e.enqueueWork(() -> {
            for (var item : java.util.List.of(ModItems.BOSS_COMPASS.get(), ModItems.BOSS_COMPASS_ATTUNED.get())) {
                ItemProperties.register(item, ResourceLocation.withDefaultNamespace("angle"),
                        new CompassItemPropertyFunction((level, stack, entity) -> {
                            LodestoneTracker t = stack.get(DataComponents.LODESTONE_TRACKER);
                            return t != null ? t.target().orElse(null) : null;
                        }));
            }
        }));
    }
}
