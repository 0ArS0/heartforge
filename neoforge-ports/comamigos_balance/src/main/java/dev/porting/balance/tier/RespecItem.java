package dev.porting.balance.tier;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.neoforged.fml.ModList;

/** Tomo do Esquecimento: unlearns every talent of the "Talentos" tree and refunds all spent points. Rare (loot bags). */
public class RespecItem extends Item {
    public RespecItem(Properties props) {
        super(props);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer sp)) return InteractionResultHolder.sidedSuccess(stack, true);
        if (!ModList.get().isLoaded("puffish_skills")) return InteractionResultHolder.fail(stack);
        if (!sp.isShiftKeyDown()) {
            sp.displayClientMessage(Component.translatable("comamigos_balance.respec.sneak").withStyle(ChatFormatting.GOLD), true);
            return InteractionResultHolder.pass(stack);
        }
        SkillPoints.respec(sp);
        if (!sp.getAbilities().instabuild) stack.shrink(1);
        level.playSound(null, sp.blockPosition(), SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.PLAYERS, 1f, 0.6f);
        level.playSound(null, sp.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1f, 0.8f);
        sp.displayClientMessage(Component.translatable("comamigos_balance.respec.done").withStyle(ChatFormatting.LIGHT_PURPLE), true);
        return InteractionResultHolder.consume(stack);
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("comamigos_balance.respec.tooltip").withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("comamigos_balance.respec.how").withStyle(ChatFormatting.DARK_GRAY));
    }
}
