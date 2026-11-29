package dev.porting.balance.tier;

import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.level.BlockEvent;

/**
 * Remembers, per dimension, where the company itself has put blocks down, so that taking their own work apart with the
 * building tool asks for nothing (see {@link AreaBreak}). Only what was placed by a player's hand or tool counts, from
 * the day this started being written down; a spot is forgotten when its block is broken.
 */
public final class PlacedBlocks extends SavedData {
    private static final String NAME = "comamigos_placed_blocks";
    private final LongOpenHashSet spots = new LongOpenHashSet();

    public static void register(IEventBus bus) {
        bus.addListener(BlockEvent.EntityPlaceEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || !(e.getLevel() instanceof ServerLevel l)) return;
            mark(l, e.getPos());
            if (e instanceof BlockEvent.EntityMultiPlaceEvent many) {
                for (var snap : many.getReplacedBlockSnapshots()) mark(l, snap.getPos());
            }
        });
        bus.addListener(BlockEvent.BreakEvent.class, e -> {
            if (e.getLevel() instanceof ServerLevel l) forget(l, e.getPos());
        });
    }

    private static PlacedBlocks of(ServerLevel l) {
        return l.getDataStorage().computeIfAbsent(new SavedData.Factory<>(PlacedBlocks::new, PlacedBlocks::load, null), NAME);
    }

    public static void mark(ServerLevel l, BlockPos pos) {
        PlacedBlocks p = of(l);
        if (p.spots.add(pos.asLong())) p.setDirty();
    }

    public static void forget(ServerLevel l, BlockPos pos) {
        PlacedBlocks p = of(l);
        if (p.spots.remove(pos.asLong())) p.setDirty();
    }

    public static boolean has(ServerLevel l, BlockPos pos) {
        return of(l).spots.contains(pos.asLong());
    }

    private static PlacedBlocks load(CompoundTag tag, HolderLookup.Provider r) {
        PlacedBlocks p = new PlacedBlocks();
        for (long v : tag.getLongArray("spots")) p.spots.add(v);
        return p;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider r) {
        tag.putLongArray("spots", spots.toLongArray());
        return tag;
    }
}
