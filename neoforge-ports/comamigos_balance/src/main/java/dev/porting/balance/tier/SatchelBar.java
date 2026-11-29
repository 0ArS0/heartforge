package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import io.netty.buffer.ByteBuf;
import java.util.ArrayList;
import java.util.List;
import java.util.function.BiConsumer;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.ItemContainerContents;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * The satchel as a second hotbar. Worn (its own Curios slot) or simply carried in the inventory, its nine slots show
 * as a brown bar under the hotbar in every screen that has the hotbar (client.SatchelBarClient), and Shift+B trades the
 * whole hotbar with the bag so its things can be used at once. All of it happens here, on the server.
 */
public final class SatchelBar {
    private SatchelBar() {}

    private static final String BAR_TAG = "hf_bar";

    /** Client -> server: a click on slot {@code slot} of the bar (button 0 left, 1 right), with or without Shift. */
    public record Click(int slot, int button, boolean shift) implements CustomPacketPayload {
        public static final Type<Click> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "satchel_click"));
        public static final StreamCodec<ByteBuf, Click> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Click::slot, ByteBufCodecs.VAR_INT, Click::button, ByteBufCodecs.BOOL, Click::shift, Click::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** Client -> server: trade the hotbar with the bag. */
    public record Swap() implements CustomPacketPayload {
        public static final Type<Swap> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "satchel_swap"));
        public static final StreamCodec<ByteBuf, Swap> CODEC = StreamCodec.unit(new Swap());

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1")
                .playToServer(Click.TYPE, Click.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                    if (ctx.player() instanceof ServerPlayer sp) click(sp, p.slot(), p.button(), p.shift());
                }))
                .playToServer(Swap.TYPE, Swap.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                    if (ctx.player() instanceof ServerPlayer sp) swap(sp);
                })));
    }

    /** The satchel that feeds the bar: the worn one first, else the first one in the inventory (not the hands' cursor). */
    public static ItemStack find(Player p) {
        if (ModList.get().isLoaded("curios")) {
            ItemStack worn = CuriosCompat.satchel(p);
            if (!worn.isEmpty()) return worn;
        }
        Inventory inv = p.getInventory();
        for (int i = 0; i < inv.items.size(); i++) {
            if (inv.items.get(i).getItem() instanceof SatchelItem) return inv.items.get(i);
        }
        return ItemStack.EMPTY;
    }

    public static NonNullList<ItemStack> read(ItemStack bag) {
        NonNullList<ItemStack> l = NonNullList.withSize(SatchelItem.SIZE, ItemStack.EMPTY);
        ItemContainerContents c = bag.get(DataComponents.CONTAINER);
        if (c != null) c.copyInto(l);
        return l;
    }

    private static void write(ItemStack bag, NonNullList<ItemStack> l) {
        bag.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(l));
    }

    /** The hotbar is showing the bag's things (set by Shift+B, cleared by the next one): the HUD frames it in leather. */
    public static boolean barUp(ItemStack bag) {
        CustomData d = bag.get(DataComponents.CUSTOM_DATA);
        return d != null && d.contains(BAR_TAG);
    }

    /** A bag whose own screen is open keeps its things in that screen: the bar stays out of it. */
    private static boolean busy(ServerPlayer sp, ItemStack bag) {
        return sp.containerMenu instanceof SatchelItem.SatchelMenu m && m.bag == bag;
    }

    static void click(ServerPlayer sp, int slot, int button, boolean shift) {
        if (slot < 0 || slot >= SatchelItem.SIZE) return;
        ItemStack bag = find(sp);
        if (bag.isEmpty() || busy(sp, bag)) return;
        NonNullList<ItemStack> l = read(bag);
        ItemStack in = l.get(slot);
        ItemStack hand = sp.containerMenu.getCarried();
        if (shift) {
            if (in.isEmpty()) return;
            sp.getInventory().add(in);                       // what doesn't fit stays in the bag
            l.set(slot, in.isEmpty() ? ItemStack.EMPTY : in);
        } else if (button == 1) {
            if (hand.isEmpty()) {
                if (in.isEmpty()) return;
                int take = (in.getCount() + 1) / 2;
                sp.containerMenu.setCarried(in.split(take));
                l.set(slot, in.isEmpty() ? ItemStack.EMPTY : in);
            } else {
                if (!SatchelItem.allowed(hand)) return;
                if (in.isEmpty()) l.set(slot, hand.split(1));
                else if (ItemStack.isSameItemSameComponents(in, hand) && in.getCount() < in.getMaxStackSize()) {
                    in.grow(1);
                    hand.shrink(1);
                } else return;
                sp.containerMenu.setCarried(hand.isEmpty() ? ItemStack.EMPTY : hand);
            }
        } else {
            if (hand.isEmpty()) {
                if (in.isEmpty()) return;
                sp.containerMenu.setCarried(in);
                l.set(slot, ItemStack.EMPTY);
            } else {
                if (!SatchelItem.allowed(hand)) return;
                if (in.isEmpty()) {
                    l.set(slot, hand);
                    sp.containerMenu.setCarried(ItemStack.EMPTY);
                } else if (ItemStack.isSameItemSameComponents(in, hand)) {
                    int move = Math.min(hand.getCount(), in.getMaxStackSize() - in.getCount());
                    if (move <= 0) return;
                    in.grow(move);
                    hand.shrink(move);
                    sp.containerMenu.setCarried(hand.isEmpty() ? ItemStack.EMPTY : hand);
                } else {
                    l.set(slot, hand);
                    sp.containerMenu.setCarried(in);
                }
            }
        }
        write(bag, l);
        sp.containerMenu.broadcastChanges();
    }

    /** Hotbar and bag trade places, slot by slot. The bag itself and things it refuses stay where they are. */
    static void swap(ServerPlayer sp) {
        ItemStack bag = find(sp);
        if (bag.isEmpty() || busy(sp, bag)) return;
        NonNullList<ItemStack> l = read(bag);
        Inventory inv = sp.getInventory();
        for (int i = 0; i < SatchelItem.SIZE; i++) {
            ItemStack h = inv.getItem(i);
            if (h == bag || (!h.isEmpty() && !SatchelItem.allowed(h))) continue;
            inv.setItem(i, l.get(i));
            l.set(i, h);
        }
        write(bag, l);
        boolean up = !barUp(bag);
        CustomData.update(DataComponents.CUSTOM_DATA, bag, t -> {
            if (up) t.putBoolean(BAR_TAG, true);
            else t.remove(BAR_TAG);
        });
        sp.level().playSound(null, sp.blockPosition(), SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS, 0.5f, up ? 1.3f : 0.95f);
        sp.inventoryMenu.broadcastChanges();
        sp.containerMenu.broadcastChanges();
    }

    // ------------------------------------------------------------------------------------------------ self test
    static List<String> selfTest(ServerLevel level) {
        List<String> out = new ArrayList<>();
        int[] fails = {0};
        BiConsumer<String, Boolean> check = (name, ok) -> {
            out.add("[satchel] " + (ok ? "ok   " : "FAIL ") + "bar: " + name);
            if (!ok) fails[0]++;
        };
        try {
            FakePlayer fp = FakePlayerFactory.getMinecraft(level);
            Inventory inv = fp.getInventory();
            inv.clearContent();
            fp.containerMenu.setCarried(ItemStack.EMPTY);
            check.accept("no bag, nothing happens", find(fp).isEmpty());
            click(fp, 0, 0, false);
            swap(fp);

            ItemStack bag = new ItemStack(ModItems.SATCHEL.get());
            inv.setItem(20, bag);
            check.accept("a bag in the inventory feeds the bar", find(fp) == bag);

            fp.containerMenu.setCarried(new ItemStack(Items.TORCH, 16));
            click(fp, 2, 0, false);
            check.accept("left click puts the held stack in", read(bag).get(2).is(Items.TORCH) && read(bag).get(2).getCount() == 16
                    && fp.containerMenu.getCarried().isEmpty());
            click(fp, 2, 1, false);
            check.accept("right click takes half", fp.containerMenu.getCarried().getCount() == 8 && read(bag).get(2).getCount() == 8);
            click(fp, 3, 1, false);
            check.accept("right click drops one", read(bag).get(3).getCount() == 1 && fp.containerMenu.getCarried().getCount() == 7);
            click(fp, 2, 0, false);
            check.accept("left click merges equal stacks", read(bag).get(2).getCount() == 15 && fp.containerMenu.getCarried().isEmpty());
            fp.containerMenu.setCarried(new ItemStack(Items.BREAD, 3));
            click(fp, 2, 0, false);
            check.accept("left click trades different stacks", read(bag).get(2).is(Items.BREAD) && fp.containerMenu.getCarried().is(Items.TORCH)
                    && fp.containerMenu.getCarried().getCount() == 15);
            fp.containerMenu.setCarried(new ItemStack(ModItems.SATCHEL.get()));
            click(fp, 5, 0, false);
            check.accept("another satchel is refused", read(bag).get(5).isEmpty() && fp.containerMenu.getCarried().getItem() instanceof SatchelItem);
            fp.containerMenu.setCarried(new ItemStack(Items.SHULKER_BOX));
            click(fp, 5, 0, false);
            click(fp, 2, 0, false);
            check.accept("a shulker box is refused, even as a trade", read(bag).get(5).isEmpty() && read(bag).get(2).is(Items.BREAD));
            fp.containerMenu.setCarried(ItemStack.EMPTY);
            click(fp, 2, 0, true);
            check.accept("shift-click sends a stack to the inventory", read(bag).get(2).isEmpty() && inv.countItem(Items.BREAD) == 3);
            click(fp, 40, 0, false);
            click(fp, -1, 0, false);

            // Shift+B
            inv.clearContent();
            bag = new ItemStack(ModItems.SATCHEL.get());
            inv.setItem(1, bag);                                             // the bag sits in the hotbar itself
            inv.setItem(0, new ItemStack(Items.IRON_SWORD));
            inv.setItem(2, new ItemStack(Items.SHULKER_BOX));
            NonNullList<ItemStack> l = read(bag);
            l.set(0, new ItemStack(Items.BOW));
            l.set(1, new ItemStack(Items.ARROW, 32));
            l.set(2, new ItemStack(Items.APPLE, 4));
            write(bag, l);
            swap(fp);
            check.accept("Shift+B brings the bag's things to the hotbar", inv.getItem(0).is(Items.BOW) && read(bag).get(0).is(Items.IRON_SWORD));
            check.accept("the bag never goes inside itself", inv.getItem(1) == bag && read(bag).get(1).is(Items.ARROW));
            check.accept("a refused thing stays in the hotbar", inv.getItem(2).is(Items.SHULKER_BOX) && read(bag).get(2).is(Items.APPLE));
            check.accept("the bag is marked as up", barUp(bag));
            swap(fp);
            check.accept("Shift+B again puts everything back", inv.getItem(0).is(Items.IRON_SWORD) && read(bag).get(0).is(Items.BOW) && !barUp(bag)
                    && bag.get(DataComponents.CUSTOM_DATA) == null);
            int total = 0;
            for (ItemStack s : read(bag)) total += s.getCount();
            check.accept("nothing was created or lost", total == 37 && inv.countItem(Items.IRON_SWORD) == 1 && inv.countItem(Items.SHULKER_BOX) == 1);

            // its own screen open: the bar leaves it alone
            SatchelItem.SatchelMenu m = new SatchelItem.SatchelMenu(3, inv, net.minecraft.world.InteractionHand.MAIN_HAND, bag);
            fp.containerMenu = m;
            swap(fp);
            fp.containerMenu.setCarried(new ItemStack(Items.DIRT));
            click(fp, 6, 0, false);
            check.accept("with the bag's own screen open the bar does nothing", inv.getItem(0).is(Items.IRON_SWORD) && read(bag).get(6).isEmpty());
            fp.containerMenu.setCarried(ItemStack.EMPTY);
            fp.containerMenu = fp.inventoryMenu;
            inv.clearContent();
        } catch (Throwable t) {
            out.add("[satchel] FAIL bar exception: " + t);
            fails[0]++;
        }
        out.add("[satchel] bar selftest " + (fails[0] == 0 ? "PASS" : "FAIL (" + fails[0] + ")"));
        return out;
    }
}
