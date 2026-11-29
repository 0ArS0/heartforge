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
