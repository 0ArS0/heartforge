package dev.porting.balance.tier;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Biome Blends repaint the biome of a small area. That is meant for looks, but a biome also decides what is born in
 * it, so outside the Overworld a blend would be a way to switch off the Nether or the End around a base. The blends
 * for biomes that would be shortcuts in the Overworld itself (no monsters at all, other dimensions) have no recipe:
 * see the removed recipes in the balance datapack, under data/minecraft/recipe/blend_type.
 */
public final class BlendRules {
    private BlendRules() {}

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("biomeblends")) return;
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.RightClickBlock.class, e -> {
            if (e.getLevel().dimension() == Level.OVERWORLD) return;
            if (!"biomeblends".equals(BuiltInRegistries.ITEM.getKey(e.getItemStack().getItem()).getNamespace())) return;
            e.setCanceled(true);
            e.setCancellationResult(InteractionResult.FAIL);
            if (!e.getLevel().isClientSide) {
                e.getEntity().displayClientMessage(Component.translatableWithFallback("comamigos_balance.blend.wrong_world",
                        "Esta terra não aceita a mistura: ela só pega no mundo de onde veio.").withStyle(ChatFormatting.GRAY), true);
            }
        });
    }
}
