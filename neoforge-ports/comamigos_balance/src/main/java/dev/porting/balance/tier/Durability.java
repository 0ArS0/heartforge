package dev.porting.balance.tier;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Gear never breaks for good: at its last point of durability it is "partido" (broken) instead (see
 * mixin.ItemStackDurabilityMixin). Broken gear does nothing: armour doesn't protect, weapons hit like a fist, tools dig
 * like a bare hand, bows/shields/staffs can't be used. Repairing it the usual ways (anvil, crafting, mending) brings it back.
 * The client draws cracks over broken items (client.BrokenItemDecorator) and adds a tooltip line.
 */
public final class Durability {
    private Durability() {}

    /** Supplies, not gear: nothing mends them, so they are used up to the last (sand paper, glue). */
    private static final TagKey<Item> USED_UP = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "gasta_ate_o_fim"));

    /** Damageable and down to its last point. */
    public static boolean isBroken(ItemStack s) {
        return !s.isEmpty() && s.isDamageableItem() && s.getMaxDamage() > 1 && s.getDamageValue() >= s.getMaxDamage() - 1 && !s.is(USED_UP);
    }

    /** Caps a durability hit so the item stops at 1 left instead of breaking. */
    public static int cap(ItemStack s, int amount) {
        if (amount <= 0 || !s.isDamageableItem() || s.getMaxDamage() <= 1 || s.is(USED_UP)) return amount;
        return Math.max(0, Math.min(amount, s.getMaxDamage() - 1 - s.getDamageValue()));
    }

    /** Called when an item reached its last point: narrative note + the breaking sound. */
    public static void justBroke(ServerPlayer p, ItemStack s) {
        p.level().playSound(null, p.blockPosition(), SoundEvents.ITEM_BREAK, SoundSource.PLAYERS, 0.9f, 0.9f);
        p.displayClientMessage(Component.empty()
                .append(s.getHoverName().copy().withStyle(ChatFormatting.GOLD))
                .append(Component.literal(" se partiu nas suas mãos. Ainda dá para consertar numa bigorna.").withStyle(ChatFormatting.GRAY)), false);
    }

    public static void register(IEventBus bus) {
        // broken: no attribute at all (armour, toughness, attack damage/speed, any bonus)
        bus.addListener(EventPriority.LOWEST, ItemAttributeModifierEvent.class, e -> {
            if (isBroken(e.getItemStack())) e.clearModifiers();
        });
        // a broken weapon hits like a fist (enchantments included)
        bus.addListener(EventPriority.LOW, LivingIncomingDamageEvent.class, e -> {
            if (e.getSource().getDirectEntity() instanceof LivingEntity att && e.getSource().getEntity() == att
                    && isBroken(att.getMainHandItem())) {
                e.setAmount(Math.min(e.getAmount(), 1f));
            }
        });
        // a broken tool digs like a bare hand and harvests nothing that needs a tool
        bus.addListener(PlayerEvent.BreakSpeed.class, e -> {
            if (isBroken(e.getEntity().getMainHandItem())) e.setNewSpeed(Math.min(e.getNewSpeed(), 1f));
        });
        bus.addListener(PlayerEvent.HarvestCheck.class, e -> {
            if (isBroken(e.getEntity().getMainHandItem()) && e.getTargetBlock().requiresCorrectToolForDrops()) e.setCanHarvest(false);
        });
        // broken bows, shields, staffs, flint and steel, hoes...: can't be used
        bus.addListener(PlayerInteractEvent.RightClickItem.class, e -> {
            if (isBroken(e.getItemStack())) {
                e.setCanceled(true);
                e.setCancellationResult(InteractionResult.FAIL);
                note(e.getEntity(), e.getItemStack());
            }
        });
        bus.addListener(PlayerInteractEvent.RightClickBlock.class, e -> {
            if (isBroken(e.getItemStack())) e.setUseItem(TriState.FALSE);
        });
        bus.addListener(LivingEntityUseItemEvent.Start.class, e -> {
            if (isBroken(e.getItem())) e.setCanceled(true);
        });
    }

    private static void note(Player p, ItemStack s) {
        if (p instanceof ServerPlayer sp) {
            Msg.chat(sp, "broken_item", Component.empty()
                    .append(s.getHoverName().copy().withStyle(ChatFormatting.GOLD))
                    .append(Component.literal(" está partido. Leve a uma bigorna antes de usar de novo.").withStyle(ChatFormatting.GRAY)), 60);
        }
    }
}
