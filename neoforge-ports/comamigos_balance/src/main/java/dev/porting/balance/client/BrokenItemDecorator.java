package dev.porting.balance.client;

import dev.porting.balance.tier.Durability;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.IItemDecorator;
import net.neoforged.neoforge.client.event.RegisterItemDecorationsEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/** Broken ("partido") gear: cracks drawn over the item icon in every slot, and a line in the tooltip. */
public final class BrokenItemDecorator {
    private BrokenItemDecorator() {}

    // a jagged crack, top-left to bottom-right, with a small branch (pixel coordinates inside the 16x16 icon)
    private static final int[][] CRACK = {
            {3, 1}, {4, 2}, {4, 3}, {5, 4}, {6, 4}, {7, 5}, {7, 6}, {8, 7}, {9, 8}, {9, 9}, {10, 10}, {11, 11}, {12, 12}, {12, 13}, {13, 14},
            {7, 6}, {6, 7}, {5, 8}, {5, 9}, {4, 10},          // branch to the left
            {9, 8}, {10, 7}, {11, 7}, {12, 6}};               // branch to the right
    private static final IItemDecorator CRACKS = (g, font, stack, x, y) -> {
        if (!Durability.isBroken(stack)) return false;
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        g.fill(x, y, x + 16, y + 16, 0x30401010);                  // a dull, darker tint
        for (int[] p : CRACK) {
            g.fill(x + p[0], y + p[1], x + p[0] + 1, y + p[1] + 1, 0xE0180C0C);
            g.fill(x + p[0] + 1, y + p[1], x + p[0] + 2, y + p[1] + 1, 0x50FFFFFF);   // a thin pale edge
        }
        g.pose().popPose();
        return false;
    };

    public static void register(IEventBus modBus, IEventBus gameBus) {
        modBus.addListener(RegisterItemDecorationsEvent.class, e -> {
            for (Item item : BuiltInRegistries.ITEM) {
                if (new ItemStack(item).isDamageableItem()) e.register(item, CRACKS);
            }
        });
        gameBus.addListener(ItemTooltipEvent.class, e -> {
            if (Durability.isBroken(e.getItemStack())) {
                e.getToolTip().add(1, Component.literal("Partido: não serve para nada até ser consertado numa bigorna.")
                        .withStyle(ChatFormatting.RED, ChatFormatting.ITALIC));
            }
        });
    }
}
