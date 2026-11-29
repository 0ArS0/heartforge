package dev.porting.balance.client;

import dev.porting.balance.ComamigosBalance;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/**
 * Client only: armour pieces show how heavy they are, right under the name. The weight classes are the item tags
 * comamigos_balance:elfo_peso/* (the same ones the elven "Passos Leves" burden reads), so the list lives in one place.
 */
public final class WeightTooltip {
    private WeightTooltip() {}

    private record Weight(TagKey<Item> tag, String key, String fallback, ChatFormatting color) {}

    private static final Weight[] WEIGHTS = {
            // heaviest first: if a piece ever lands in two tags, the heavier one wins
            weight("muito_pesada", "Muito pesada", ChatFormatting.RED),
            weight("pesada", "Pesada", ChatFormatting.GOLD),
            weight("media", "Média", ChatFormatting.YELLOW),
            weight("leve", "Leve", ChatFormatting.GREEN),
    };

    private static Weight weight(String path, String name, ChatFormatting color) {
        return new Weight(TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "elfo_peso/" + path)),
                "comamigos_balance.weight." + path, name, color);
    }

    public static void register(IEventBus bus) {
        bus.addListener(ItemTooltipEvent.class, e -> {
            ItemStack stack = e.getItemStack();
            if (stack.isEmpty()) return;
            for (Weight w : WEIGHTS) {
                if (!stack.is(w.tag())) continue;
                Component line = Component.literal("⚖ ")
                        .append(Component.translatableWithFallback("comamigos_balance.weight", "Peso: %s",
                                Component.translatableWithFallback(w.key(), w.fallback())))
                        .withStyle(w.color());
                var tip = e.getToolTip();
                tip.add(Math.min(1, tip.size()), line);   // right under the item name
                return;
            }
        });
    }
}
