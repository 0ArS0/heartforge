package dev.porting.balance.tier;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.BiConsumer;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Bornal de Couro: a cheap stopgap for the rare backpacks. One row (9 slots), contents kept on the item.
 * One click opens it: the flap takes OPEN_TICKS to swing up (client.SatchelClient), then the inventory shows.
 * Satchels, backpacks and shulker boxes can't go inside, and the satchel being used can't be moved while open.
 * While it is opening or open the stack carries a marker, so everybody sees the bag open in the holder's hand.
 */
public class SatchelItem extends Item {
    public static final int SIZE = 9;
    /** Ticks of the opening motion (bag raised, flap swinging up) before the inventory shows. */
    public static final int OPEN_TICKS = 10;
    private static final String OPEN_TAG = "hf_open";
    /** Set by the client: the local player clicked to open the satchel in that hand (starts the animation). */
    public static BiConsumer<Player, InteractionHand> clientUse = (p, h) -> { };

    private static final class Pending {
        final ServerPlayer player;
        final InteractionHand hand;
        final ItemStack bag;
        int ticks = OPEN_TICKS;

        Pending(ServerPlayer player, InteractionHand hand, ItemStack bag) {
            this.player = player;
            this.hand = hand;
            this.bag = bag;
        }
    }

    private static final Map<UUID, Pending> PENDING = new HashMap<>();

    public SatchelItem(Properties p) { super(p); }

    public static boolean allowed(ItemStack s) {
        if (s.getItem() instanceof SatchelItem) return false;
        String id = BuiltInRegistries.ITEM.getKey(s.getItem()).toString();
        if (id.equals("supplementaries:lunch_basket")) return true;      // a handful of meals, not a store room (it carries the container mark once it has been set down as a block)
        if (s.get(DataComponents.CONTAINER) != null) return false;
        return !id.startsWith("sophisticatedbackpacks:") && !id.contains("shulker_box");
    }

    /** Opening or open in somebody's hand (drives the flap for everyone who sees it). */
    public static boolean isOpen(ItemStack s) {
        CustomData d = s.get(DataComponents.CUSTOM_DATA);
        return d != null && d.contains(OPEN_TAG);
    }

    private static void setOpen(ItemStack s, boolean open) {
        if (open == isOpen(s)) return;
        CustomData.update(DataComponents.CUSTOM_DATA, s, t -> {
            if (open) t.putBoolean(OPEN_TAG, true);
            else t.remove(OPEN_TAG);
        });
    }

    public static void register(IEventBus bus) {
        bus.addListener(ServerTickEvent.Post.class, e -> tickPending());
        bus.addListener(RegisterCommandsEvent.class, e -> e.getDispatcher().register(Commands.literal("heartforge")
                .then(Commands.literal("selftest_satchel").requires(s -> s.hasPermission(4)).executes(c -> {
                    List<String> lines = new ArrayList<>(SatchelBar.selfTest(c.getSource().getLevel()));
                    lines.addAll(selfTest(c.getSource().getLevel()));
                    for (String l : lines) c.getSource().sendSuccess(() -> Component.literal(l), false);
                    return lines.get(lines.size() - 1).contains("PASS") ? 1 : 0;
                }))));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack bag = player.getItemInHand(hand);
        if (level.isClientSide) {
            clientUse.accept(player, hand);
        } else if (player instanceof ServerPlayer sp && !PENDING.containsKey(sp.getUUID()) && !(sp.containerMenu instanceof SatchelMenu)) {
            PENDING.put(sp.getUUID(), new Pending(sp, hand, bag));
            setOpen(bag, true);
            level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS, 0.6f, 1.25f);
        }
        return InteractionResultHolder.consume(bag);
    }

    /** The flap needs its time: the inventory shows OPEN_TICKS after the click, if the bag is still in that hand. */
    static void tickPending() {
        if (PENDING.isEmpty()) return;
        for (Iterator<Pending> it = PENDING.values().iterator(); it.hasNext(); ) {
            Pending p = it.next();
            ServerPlayer sp = p.player;
            if (sp.isRemoved() || sp.hasDisconnected() || !sp.isAlive() || sp.getItemInHand(p.hand) != p.bag) {
                setOpen(p.bag, false);
                it.remove();
                continue;
            }
            if (--p.ticks > 0) continue;
            it.remove();
            sp.level().playSound(null, sp.blockPosition(), SoundEvents.BUNDLE_DROP_CONTENTS, SoundSource.PLAYERS, 0.5f, 1.3f);
            sp.openMenu(new SimpleMenuProvider((id, inv, pl) -> new SatchelMenu(id, inv, p.hand, p.bag), p.bag.getHoverName()));
            if (!(sp.containerMenu instanceof SatchelMenu)) setOpen(p.bag, false);
        }
    }

    /** Storing things changes the stack; that must not make the hand put the bag away and draw it again. */
    @Override
    public boolean shouldCauseReequipAnimation(ItemStack oldStack, ItemStack newStack, boolean slotChanged) {
        return slotChanged || oldStack.getItem() != newStack.getItem();
    }

    /** A bag left marked as open (dropped on death, a crash...) closes by itself. */
    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
        if (level.isClientSide || !isOpen(stack)) return;
        if (entity instanceof ServerPlayer sp) {
            Pending p = PENDING.get(sp.getUUID());
            if (p != null && p.bag == stack) return;
            if (sp.containerMenu instanceof SatchelMenu m && m.bag == stack) return;
        }
        setOpen(stack, false);
    }

    /** The bag's nine slots as a container that writes itself back to the stack on every change. */
    private static SimpleContainer contents(ItemStack bag) {
        NonNullList<ItemStack> l = NonNullList.withSize(SIZE, ItemStack.EMPTY);
        ItemContainerContents c = bag.get(DataComponents.CONTAINER);
        if (c != null) c.copyInto(l);
        return new SimpleContainer(l.toArray(new ItemStack[0])) {
            @Override public boolean canPlaceItem(int i, ItemStack s) { return allowed(s); }

            @Override
            public void setChanged() {
                super.setChanged();
                NonNullList<ItemStack> now = NonNullList.withSize(SIZE, ItemStack.EMPTY);
                for (int i = 0; i < SIZE; i++) now.set(i, getItem(i));
                bag.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(now));
            }
        };
    }

    public static final class SatchelMenu extends ChestMenu {
        private final InteractionHand hand;
        final ItemStack bag;
        private final Inventory inv;
        /** Inventory slot of the bag itself: it can't be clicked or swapped while its own screen is open. */
        private final int locked;

        SatchelMenu(int id, Inventory inv, InteractionHand hand, ItemStack bag) {
            super(MenuType.GENERIC_9x1, id, inv, contents(bag), 1);
            this.hand = hand;
            this.bag = bag;
            this.inv = inv;
            this.locked = hand == InteractionHand.MAIN_HAND ? inv.selected : Inventory.SLOT_OFFHAND;
            for (int i = 0; i < SIZE; i++) {                  // the bag's own slots refuse bags inside bags, however they are put in
                Slot old = slots.get(i);
                Slot s = new Slot(old.container, old.getContainerSlot(), old.x, old.y) {
                    @Override public boolean mayPlace(ItemStack st) { return allowed(st); }
                };
                s.index = i;
                slots.set(i, s);
            }
        }

        @Override
        public void clicked(int slot, int button, ClickType type, Player pl) {
            if (type == ClickType.SWAP && button == locked) return;
            if (slot >= 0 && slot < slots.size()) {
                Slot s = slots.get(slot);
                if (s.container == inv && s.getContainerSlot() == locked) return;
            }
            super.clicked(slot, button, type, pl);
        }

        @Override
        public ItemStack quickMoveStack(Player pl, int index) {
            if (index >= SIZE && !allowed(slots.get(index).getItem())) return ItemStack.EMPTY;
            return super.quickMoveStack(pl, index);
        }

        @Override
        public boolean stillValid(Player pl) {
            return pl.getItemInHand(hand) == bag;
        }

        @Override
        public void removed(Player pl) {
            super.removed(pl);
            if (pl instanceof ServerPlayer) {
                setOpen(bag, false);
                pl.level().playSound(pl, pl.blockPosition(), SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS, 0.45f, 0.85f);
            }
        }
    }

    @Override
    public void appendHoverText(ItemStack s, TooltipContext ctx, List<Component> tip, TooltipFlag flag) {
        ItemContainerContents c = s.get(DataComponents.CONTAINER);
        long used = c == null ? 0 : c.nonEmptyStream().count();
        tip.add(Component.literal("Um bornal de couro cru, com espaço para " + SIZE + " coisas (" + used + " ocupadas).").withStyle(ChatFormatting.GRAY));
        tip.add(Component.literal("Remendo de viagem até achar uma mochila de verdade.").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
    }

    // ------------------------------------------------------------------------------------------------ self test
    private static List<ItemStack> stored(ItemStack bag) {
        NonNullList<ItemStack> l = NonNullList.withSize(SIZE, ItemStack.EMPTY);
        ItemContainerContents c = bag.get(DataComponents.CONTAINER);
        if (c != null) c.copyInto(l);
        return l;
    }

    private static int slotOf(SatchelMenu m, Inventory inv, int invSlot) {
        for (Slot s : m.slots) if (s.container == inv && s.getContainerSlot() == invSlot) return s.index;
        return -1;
    }

    /** Exercises the whole server side with a stand-in player: /heartforge selftest_satchel (the last line says PASS or FAIL). */
    static List<String> selfTest(ServerLevel level) {
        List<String> out = new ArrayList<>();
        int[] fails = {0};
        BiConsumer<String, Boolean> check = (name, ok) -> {
            out.add("[satchel] " + (ok ? "ok   " : "FAIL ") + name);
            if (!ok) fails[0]++;
        };
        try {
            FakePlayer fp = FakePlayerFactory.getMinecraft(level);
            Inventory inv = fp.getInventory();
            inv.clearContent();
            PENDING.remove(fp.getUUID());
            inv.selected = 0;
            ItemStack bag = new ItemStack(ModItems.SATCHEL.get());
            fp.setItemInHand(InteractionHand.MAIN_HAND, bag);

            bag.use(level, fp, InteractionHand.MAIN_HAND);
            check.accept("one click arms the opening and marks the bag open", PENDING.containsKey(fp.getUUID()) && isOpen(bag));
            bag.use(level, fp, InteractionHand.MAIN_HAND);
            check.accept("clicking again while it opens changes nothing", PENDING.get(fp.getUUID()).ticks == OPEN_TICKS);
            for (int i = 0; i < OPEN_TICKS - 1; i++) tickPending();
            check.accept("still opening one tick before the end", PENDING.containsKey(fp.getUUID()));
            tickPending();
            check.accept("the opening fires after " + OPEN_TICKS + " ticks", !PENDING.containsKey(fp.getUUID()));
            check.accept("a screen that could not open leaves no marker", fp.containerMenu instanceof SatchelMenu || !isOpen(bag));

            bag.use(level, fp, InteractionHand.MAIN_HAND);
            fp.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
            tickPending();
            check.accept("putting the bag away cancels the opening", !PENDING.containsKey(fp.getUUID()) && !isOpen(bag));
            fp.setItemInHand(InteractionHand.MAIN_HAND, bag);

            SatchelMenu m = new SatchelMenu(1, inv, InteractionHand.MAIN_HAND, bag);
            check.accept("takes ordinary things", m.getSlot(0).mayPlace(new ItemStack(Items.DIRT)));
            check.accept("refuses another satchel", !m.getSlot(0).mayPlace(new ItemStack(ModItems.SATCHEL.get())));
            check.accept("refuses a shulker box", !m.getSlot(0).mayPlace(new ItemStack(Items.SHULKER_BOX)));
            m.getSlot(0).set(new ItemStack(Items.DIRT, 5));
            check.accept("what is put in is written on the bag", stored(bag).get(0).is(Items.DIRT) && stored(bag).get(0).getCount() == 5);

            inv.setItem(10, new ItemStack(Items.COBBLESTONE, 64));
            m.quickMoveStack(fp, slotOf(m, inv, 10));
            boolean moved = inv.getItem(10).isEmpty() && stored(bag).stream().anyMatch(s -> s.is(Items.COBBLESTONE) && s.getCount() == 64);
            check.accept("shift-click moves a stack into the bag", moved);
            inv.setItem(11, new ItemStack(ModItems.SATCHEL.get()));
            m.quickMoveStack(fp, slotOf(m, inv, 11));
            check.accept("shift-click does not put a satchel inside", inv.getItem(11).getItem() instanceof SatchelItem
                    && stored(bag).stream().noneMatch(s -> s.getItem() instanceof SatchelItem));
            inv.setItem(11, ItemStack.EMPTY);

            m.clicked(slotOf(m, inv, 0), 0, ClickType.PICKUP, fp);
            check.accept("the bag itself can't be picked up while open", m.getCarried().isEmpty() && fp.getMainHandItem() == bag);
            m.clicked(0, 0, ClickType.SWAP, fp);
            check.accept("number key can't swap the bag into itself", fp.getMainHandItem() == bag && stored(bag).get(0).is(Items.DIRT));
            m.setCarried(new ItemStack(ModItems.SATCHEL.get()));
            m.clicked(3, 0, ClickType.PICKUP, fp);
            check.accept("a satchel on the cursor can't be dropped into a slot", m.getSlot(3).getItem().isEmpty() && m.getCarried().getItem() instanceof SatchelItem);
            m.setCarried(new ItemStack(Items.TORCH, 16));
            m.clicked(3, 0, ClickType.PICKUP, fp);
            check.accept("an ordinary stack on the cursor goes in", m.getSlot(3).getItem().is(Items.TORCH) && m.getCarried().isEmpty()
                    && stored(bag).get(3).getCount() == 16);

            check.accept("the screen stays while the bag is in hand", m.stillValid(fp));
            fp.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
            check.accept("the screen closes when the bag leaves the hand", !m.stillValid(fp));
            fp.setItemInHand(InteractionHand.MAIN_HAND, bag);
            setOpen(bag, true);
            m.removed(fp);
            check.accept("closing the screen clears the marker", !isOpen(bag));

            SatchelMenu m2 = new SatchelMenu(2, inv, InteractionHand.MAIN_HAND, bag);
            check.accept("contents are there when it is opened again", m2.getSlot(0).getItem().is(Items.DIRT) && m2.getSlot(0).getItem().getCount() == 5
                    && m2.getSlot(3).getItem().is(Items.TORCH));
            m2.quickMoveStack(fp, 0);
            check.accept("shift-click takes a stack out", stored(bag).get(0).isEmpty() && inv.countItem(Items.DIRT) == 5);
            m2.removed(fp);

            setOpen(bag, true);
            bag.getItem().inventoryTick(bag, level, fp, 0, true);
            check.accept("a stale open marker clears itself", !isOpen(bag));
            check.accept("the marker leaves no data behind", bag.get(DataComponents.CUSTOM_DATA) == null);
            inv.clearContent();
        } catch (Throwable t) {
            out.add("[satchel] FAIL exception: " + t);
            fails[0]++;
        }
        out.add("[satchel] selftest " + (fails[0] == 0 ? "PASS" : "FAIL (" + fails[0] + ")"));
        return out;
    }
}
