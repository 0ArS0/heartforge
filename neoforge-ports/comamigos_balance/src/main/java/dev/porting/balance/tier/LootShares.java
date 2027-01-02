package dev.porting.balance.tier;

import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.Container;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.level.BlockEvent;

/**
 * Lootr gives every player their own copy of a structure container. To keep that from multiplying the loot by the
 * group size, only the FIRST player to open a given container gets the full roll; everyone after them finds about 70%
 * of theirs (stacks shrink by ~30%, single items have a 30% chance to be missing): "the leftovers of the plunder".
 * Tracked per Lootr container id in world SavedData. Lootr is accessed by reflection (no compile dependency).
 */
public final class LootShares extends SavedData {
    private LootShares() {}

    static final float LATER_SHARE = 0.7f;
    private static final String NAME = "comamigos_loot_shares";
    private static final String INV_IFACE = "noobanidus.mods.lootr.common.api.data.inventory.ILootrInventory";

    /** container id -> players who already opened it (first entry = the first looter). */
    private final Map<UUID, Set<UUID>> opened = new HashMap<>();

    private static final TagKey<Block> CONTAINERS = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath("lootr", "containers"));

    private static Method getInfo, getInfoUUID;

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("lootr")) return;
        bus.addListener(PlayerContainerEvent.Open.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) onOpen(sp, e.getContainer().slots);
        });
        // Breaking one is a choice (sneak): it takes the loot from whoever has not been there. Lootr asks for the same
        // (with disable_break = false in lootr-common.toml), but says it in two chat lines; here it is one, on screen.
        bus.addListener(EventPriority.HIGHEST, BlockEvent.BreakEvent.class, e -> {
            if (e.getPlayer() instanceof ServerPlayer sp && !sp.isFakePlayer() && !sp.isShiftKeyDown() && e.getState().is(CONTAINERS)) {
                e.setCanceled(true);
                Msg.screen(sp, Component.translatable("comamigos_balance.loot_break").withStyle(ChatFormatting.GOLD));
            }
        });
    }

    static LootShares get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(
                new SavedData.Factory<>(LootShares::new, LootShares::load, null), NAME);
    }

    private static void onOpen(ServerPlayer sp, java.util.List<Slot> slots) {
        Container lootr = null;
        for (Slot s : slots) {
            if (s.container != sp.getInventory() && isLootr(s.container)) {
                lootr = s.container;
                break;
            }
        }
        if (lootr == null) return;
        UUID id = containerId(lootr);
        if (id == null) return;
        LootShares data = get(sp.server);
        Set<UUID> who = data.opened.computeIfAbsent(id, k -> new HashSet<>());
        if (who.contains(sp.getUUID())) return;          // already took (or was dealt) their share
        boolean first = who.isEmpty();
        who.add(sp.getUUID());
        data.setDirty();
        if (first) return;

        var rand = sp.getRandom();
        for (int i = 0; i < lootr.getContainerSize(); i++) {
            ItemStack st = lootr.getItem(i);
            if (st.isEmpty()) continue;
            float exact = st.getCount() * LATER_SHARE;
            int keep = (int) exact + (rand.nextFloat() < exact - (int) exact ? 1 : 0);
            if (keep <= 0) lootr.setItem(i, ItemStack.EMPTY);
            else if (keep < st.getCount()) st.setCount(keep);
        }
        lootr.setChanged();
        sp.displayClientMessage(Component.translatableWithFallback("comamigos_balance.loot_leftovers",
                "Alguém já passou por aqui antes de você: só restaram as sobras do saque.").withStyle(ChatFormatting.GRAY), true);
    }

    private static boolean isLootr(Container c) {
        for (Class<?> k = c.getClass(); k != null; k = k.getSuperclass())
            for (Class<?> i : k.getInterfaces())
                if (i.getName().equals(INV_IFACE)) return true;
        return false;
    }

    private static UUID containerId(Container c) {
        try {
            if (getInfo == null) {
                Class<?> inv = Class.forName(INV_IFACE, false, c.getClass().getClassLoader());
                getInfo = inv.getMethod("getInfo");
                getInfoUUID = getInfo.getReturnType().getMethod("getInfoUUID");
            }
            Object info = getInfo.invoke(c);
            return info == null ? null : (UUID) getInfoUUID.invoke(info);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return null;
        }
    }

    private static LootShares load(CompoundTag tag, HolderLookup.Provider registries) {
        LootShares d = new LootShares();
        CompoundTag all = tag.getCompound("opened");
        for (String k : all.getAllKeys()) {
            Set<UUID> set = new HashSet<>();
            for (Tag t : all.getList(k, Tag.TAG_INT_ARRAY)) set.add(NbtUtils.loadUUID(t));
            try {
                d.opened.put(UUID.fromString(k), set);
            } catch (IllegalArgumentException ignored) {
            }
        }
        return d;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        CompoundTag all = new CompoundTag();
        opened.forEach((id, set) -> {
            ListTag l = new ListTag();
            for (UUID u : set) l.add(NbtUtils.createUUID(u));
            all.put(id.toString(), l);
        });
        tag.put("opened", all);
        return tag;
    }
}
