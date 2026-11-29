package dev.porting.balance.tier;

import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;

/** Server-wide progression tier (1..8), stored with the overworld. One tier for the whole group. */
public final class TierData extends SavedData {
    public static final int MIN = 1, MAX = 8;
    private static final String NAME = "comamigos_tier";

    private int tier = MIN;
    private boolean victory;

    public static TierData get(MinecraftServer server) {
        TierData d = server.overworld().getDataStorage().computeIfAbsent(
                new SavedData.Factory<>(TierData::new, TierData::load, null), NAME);
        TierSync.serverTier = d.tier;
        return d;
    }

    private static TierData load(CompoundTag tag, HolderLookup.Provider registries) {
        TierData d = new TierData();
        d.tier = Math.max(MIN, Math.min(MAX, tag.getInt("tier")));
        d.victory = tag.getBoolean("victory");
        TierSync.serverTier = d.tier;
        return d;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt("tier", tier);
        tag.putBoolean("victory", victory);
        return tag;
    }

    public int tier() {
        return tier;
    }

    public void setTier(int t) {
        tier = Math.max(MIN, Math.min(MAX, t));
        TierSync.serverTier = tier;
        setDirty();
    }

    public boolean victory() {
        return victory;
    }

    public void setVictory(boolean v) {
        victory = v;
        setDirty();
    }
}
