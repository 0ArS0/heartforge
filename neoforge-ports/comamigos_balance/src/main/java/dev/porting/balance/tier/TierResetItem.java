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

/**
 * "Coração do Recomeço": creative/admin tool. Sneak + use resets the server to tier I (victory cleared, tier
 * advancements revoked) and removes the heart curses of every online player. No recipe; only works in creative or for ops.
 */
public class TierResetItem extends Item {
    public TierResetItem(Properties props) {
        super(props);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer sp)) return InteractionResultHolder.sidedSuccess(stack, true);
        if (!sp.isCreative() && !sp.hasPermissions(2)) {
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.reset.denied",
                    "Só um administrador ou alguém no modo criativo pode usar isto.").withStyle(ChatFormatting.RED));
            return InteractionResultHolder.fail(stack);
        }
        if (!sp.isShiftKeyDown()) {
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.reset.sneak",
                    "Agache e use para recomeçar a progressão do servidor.").withStyle(ChatFormatting.GOLD));
            return InteractionResultHolder.pass(stack);
        }
        Tiers.reset(sp.server);
        level.playSound(null, sp.blockPosition(), SoundEvents.BEACON_DEACTIVATE, SoundSource.PLAYERS, 1f, 0.7f);
        return InteractionResultHolder.success(stack);
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatableWithFallback("comamigos_balance.reset.tooltip",
                "Agache + usar: o servidor volta ao %s", Tiers.name(1)).withStyle(ChatFormatting.GOLD));
        tooltip.add(Component.translatableWithFallback("comamigos_balance.reset.tooltip2",
                "Limpa vitória, conquistas de tier e maldições dos jogadores online").withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatableWithFallback("comamigos_balance.reset.tooltip3",
                "Item de administrador (criativo/op)").withStyle(ChatFormatting.DARK_PURPLE));
    }
}
