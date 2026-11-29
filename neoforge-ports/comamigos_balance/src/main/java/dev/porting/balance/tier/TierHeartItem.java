package dev.porting.balance.tier;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

/** Eating the heart of tier N moves the whole server from tier N-1 to N. Out of order it is not consumed. */
public class TierHeartItem extends Item {
    private final int tier;

    public TierHeartItem(Properties props, int tier) {
        super(props);
        this.tier = tier;
    }

    public int tier() {
        return tier;
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (!(entity instanceof ServerPlayer player)) return stack; // client: the server decides
        int current = Tiers.current(player.server);
        if (current != tier - 1) {
            Component msg = current >= tier
                    ? Component.translatableWithFallback("comamigos_balance.heart.already", "O grupo já alcançou o %s.", Tiers.name(tier))
                    : Component.translatableWithFallback("comamigos_balance.heart.too_early",
                    "Ainda não: o grupo precisa estar no %s para comer este coração.", Tiers.name(tier - 1));
            Msg.chat(player, msg.copy().withStyle(ChatFormatting.RED));
            player.inventoryMenu.sendAllDataToRemote();
            return stack;
        }
        ItemStack result = super.finishUsingItem(stack, level, entity);
        Tiers.advance(player.server, tier, true);
        Curses.add(player, tier);
        return result;
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatableWithFallback("comamigos_balance.heart.tooltip",
                "Coma para levar o grupo ao %s", Tiers.name(tier)).withStyle(ChatFormatting.GOLD));
        tooltip.add(Component.translatableWithFallback("comamigos_balance.heart.tooltip2",
                "Só funciona com o grupo no %s", Tiers.name(tier - 1)).withStyle(ChatFormatting.GRAY));
        var curse = Curses.BY_TIER.get(tier);
        if (curse != null) {
            tooltip.add(Component.translatableWithFallback("comamigos_balance.heart.curse", "Quem comer carrega: %s",
                    Component.translatable(curse.get().getDescriptionId())).withStyle(ChatFormatting.DARK_RED));
            tooltip.add(Component.translatable(curse.get().getDescriptionId() + ".description").withStyle(ChatFormatting.DARK_GRAY));
        }
    }
}
