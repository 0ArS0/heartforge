package dev.porting.balance.tier;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;

/** "Elixir Purificador" level L (I..VII): drinking it removes the curses of the Tier Hearts II .. L+1. */
public class ElixirItem extends Item {
    private final int level;

    public ElixirItem(Properties props, int level) {
        super(props);
        this.level = level;
    }

    /** I..VII. */
    public int tier() {
        return level;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        return ItemUtils.startUsingInstantly(level, player, hand);
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return UseAnim.DRINK;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity entity) {
        return 40;
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level world, LivingEntity entity) {
        if (entity instanceof ServerPlayer sp) {
            int removed = Curses.cure(sp, level);
            Msg.chat(sp, removed > 0
                    ? Component.translatableWithFallback("comamigos_balance.elixir.cured", "O elixir queima por dentro... e as maldições se desfazem.")
                            .withStyle(ChatFormatting.AQUA)
                    : Component.translatableWithFallback("comamigos_balance.elixir.nothing", "O elixir não encontrou nenhuma maldição que possa curar.")
                            .withStyle(ChatFormatting.GRAY));
            if (removed > 0) world.playSound(null, sp.blockPosition(), SoundEvents.BEACON_POWER_SELECT, SoundSource.PLAYERS, 0.8f, 1.4f);
            if (!sp.getAbilities().instabuild) {
                stack.shrink(1);
                ItemStack bottle = new ItemStack(Items.GLASS_BOTTLE);
                if (stack.isEmpty()) return bottle;
                if (!sp.getInventory().add(bottle)) sp.drop(bottle, false);
            }
        }
        return stack;
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return level >= 4;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(level == 1
                ? Component.translatableWithFallback("comamigos_balance.elixir.tooltip_one",
                "Cura a maldição do Coração do %s", Tiers.name(2)).withStyle(ChatFormatting.AQUA)
                : Component.translatableWithFallback("comamigos_balance.elixir.tooltip",
                "Cura as maldições dos Corações do Tier II ao %s", Tiers.name(level + 1)).withStyle(ChatFormatting.AQUA));
        tooltip.add(Component.literal("Preparo no Suporte de Poções: ").append(ElixirBrewing.recipeText(level)).withStyle(ChatFormatting.GRAY));
        if (level < 7) {
            tooltip.add(Component.translatableWithFallback("comamigos_balance.elixir.tooltip_next",
                    "Para o próximo: este elixir + %s = Elixir Purificador %s", ElixirBrewing.ingredientFor(level + 1).getDescription(),
                    Tiers.ROMAN[level + 1]).withStyle(ChatFormatting.DARK_GRAY));
        }
    }
}
