package dev.porting.balance.tier;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

/** Manopla de Demolição: worn on the other hand, it lets the building tool take down a whole area at once (see {@link AreaBreak}). */
public class DemolitionGauntletItem extends Item {
    public DemolitionGauntletItem(Properties p) {
        super(p);
    }

    @Override
    public void appendHoverText(ItemStack s, TooltipContext ctx, List<Component> tip, TooltipFlag flag) {
        tip.add(Component.literal("Na outra mão, deixa a ferramenta de construção derrubar uma área inteira de uma vez.").withStyle(ChatFormatting.GRAY));
        tip.add(Component.literal("Cada bloco ainda pede a ferramenta certa na mão principal e gasta um uso dela.").withStyle(ChatFormatting.GRAY));
        tip.add(Component.literal("Alcança " + AreaBreak.gauntletReach(TierSync.serverTier) + " blocos por vez; cresce com os corações do grupo.").withStyle(ChatFormatting.GOLD));
        tip.add(Component.literal("Engrenagens de latão que pensam mais rápido que os dedos.").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
    }
}
