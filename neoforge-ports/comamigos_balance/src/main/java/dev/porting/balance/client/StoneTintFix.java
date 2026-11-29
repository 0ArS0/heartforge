package dev.porting.balance.client;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.level.block.Block;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/**
 * Waystones tints its dyed stones (portstones, sharestones) with a handler that casts whatever block it is handed to
 * its own class. The distant-terrain renderer (Voxy, through Roxy) probes tint handlers with other blocks while baking
 * its models, the cast fails and the game goes down the moment such a stone is in the area being baked. The same
 * colours are registered here by a handler that answers "no tint" for a block it does not know; registered last, it
 * replaces the fragile one.
 */
public final class StoneTintFix {
    private StoneTintFix() {}

    public static void register(IEventBus modBus) {
        if (!ModList.get().isLoaded("waystones")) return;
        modBus.addListener(EventPriority.LOWEST, RegisterColorHandlersEvent.Block.class, e -> {
            Map<Block, Integer> colors = new IdentityHashMap<>();
            for (Block b : BuiltInRegistries.BLOCK) {
                if (!"waystones".equals(BuiltInRegistries.BLOCK.getKey(b).getNamespace())) continue;
                try {
                    if (b.getClass().getMethod("getColor").invoke(b) instanceof DyeColor c) colors.put(b, c.getTextColor() | 0xFF000000);
                } catch (ReflectiveOperationException | RuntimeException ignored) {
                    // not one of the dyed stones
                }
            }
            if (colors.isEmpty()) return;
            List<Block> blocks = new ArrayList<>(colors.keySet());
            e.register((state, level, pos, tint) -> colors.getOrDefault(state.getBlock(), -1), blocks.toArray(Block[]::new));
        });
    }
}
