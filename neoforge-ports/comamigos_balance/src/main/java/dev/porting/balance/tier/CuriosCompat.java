package dev.porting.balance.tier;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.event.CurioCanEquipEvent;
import top.theillusivec4.curios.api.type.inventory.IDynamicStackHandler;

/** Only loaded when Curios is installed. Locked artifacts/rings/spellbooks can't be equipped and are taken off. */
public final class CuriosCompat {
    private CuriosCompat() {}

    /** The satchel worn in a Curios slot, or empty. */
    public static ItemStack satchel(Player p) {
        return CuriosApi.getCuriosInventory(p).flatMap(inv -> inv.findFirstCurio(s -> s.getItem() instanceof SatchelItem))
                .map(r -> r.stack()).orElse(ItemStack.EMPTY);
    }

    /**
     * Puts the stack in the first empty accessory slot that takes it; true if it was worn. Used by the corpse's
     * "take all", which otherwise drops accessories in the bag while it dresses the armour. Respects the slot rules,
     * the item's own canEquip and our tier locks. Curios sees the new stack on its next tick and runs onEquip.
     */
    public static boolean tryWear(ServerPlayer p, ItemStack stack) {
        if (stack.isEmpty() || TierLocks.locked(p, stack)) return false;
        var slots = CuriosApi.getItemStackSlots(stack, p);
        if (slots.isEmpty()) return false;
        var inv = CuriosApi.getCuriosInventory(p).orElse(null);
        if (inv == null) return false;
        for (String id : slots.keySet()) {
            var handler = inv.getStacksHandler(id).orElse(null);
            if (handler == null) continue;
            IDynamicStackHandler stacks = handler.getStacks();
            for (int i = 0; i < stacks.getSlots(); i++) {
                if (!stacks.getStackInSlot(i).isEmpty()) continue;
                var renders = handler.getRenders();
                var ctx = new top.theillusivec4.curios.api.SlotContext(id, p, i, false,
                        i < renders.size() ? renders.get(i) : true);
                if (!CuriosApi.isStackValid(ctx, stack)) continue;
                if (!CuriosApi.getCurio(stack).map(c -> c.canEquip(ctx)).orElse(true)) continue;
                stacks.setStackInSlot(i, stack.copyWithCount(1));
                stack.shrink(1);
                if (stack.isEmpty()) return true;
            }
        }
        return false;
    }

    public static void register(IEventBus bus) {
        bus.addListener(CurioCanEquipEvent.class, e -> {
            if (e.getEntity() instanceof Player p && TierLocks.locked(p, e.getStack())) {
                e.setEquipResult(TriState.FALSE);   // silent: Curios and other mods ask this all the time, not only on equip
            }
        });
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || sp.tickCount % 20 != 10) return;
            CuriosApi.getCuriosInventory(sp).ifPresent(inv -> inv.getCurios().forEach((slotId, handler) -> {
                IDynamicStackHandler stacks = handler.getStacks();
                for (int i = 0; i < stacks.getSlots(); i++) {
                    ItemStack s = stacks.getStackInSlot(i);
                    if (s.isEmpty() || !TierLocks.locked(sp, s)) continue;
                    ItemStack copy = s.copy();
                    stacks.setStackInSlot(i, ItemStack.EMPTY);
                    TierLocks.refuse(sp, copy); // before giveOrDrop: adding to the inventory empties the stack
                    TierLocks.giveOrDrop(sp, copy);
                }
            }));
        });
    }
}
