package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

public final class DragonRoars {
    private static final String MEMORY = "hf_roar_sequence";
    private static final DeferredRegister<SoundEvent> SOUNDS =
            DeferredRegister.create(Registries.SOUND_EVENT, ComamigosBalance.MOD_ID);
    private static final List<Supplier<SoundEvent>> CLIPS = new ArrayList<>();

    public static void register(IEventBus bus) {
        for (int tier = 1; tier <= 8; tier++) {
            for (int take = 1; take <= 3; take++) {
                CLIPS.add(SOUNDS.register("dragon.roar." + tier + "." + take,
                        id -> SoundEvent.createVariableRangeEvent(id)));
            }
        }
        SOUNDS.register(bus);
    }

    // Each group of three is a permutation. Carry the previous take across groups.
    static int choose(int last, int pending, int roll) {
        if (pending != 0) return pending;
        if (last == 0) return 1 + roll;
        return 1 + (last + roll) % 3;
    }

    static void play(ServerPlayer player) {
        int tier = Math.clamp(TierData.get(player.server).tier(), 1, 8);
        var tag = player.getPersistentData().getCompound(MEMORY);
        if (tag.getInt("tier") != tier) tag = new net.minecraft.nbt.CompoundTag();
        int last = tag.getInt("last");
        int pending = tag.getInt("pending");
        int take = choose(last, pending, player.getRandom().nextInt(last == 0 ? 3 : 2));
        tag.putInt("tier", tier);
        tag.putInt("last", take);
        tag.putInt("pending", tag.getBoolean("first") ? 6 - last - take : 0);
        tag.putBoolean("first", !tag.getBoolean("first") && pending == 0);
        player.getPersistentData().put(MEMORY, tag);
        player.serverLevel().playSound(null, player.blockPosition(),
                CLIPS.get((tier - 1) * 3 + take - 1).get(), SoundSource.PLAYERS, 1.2f, 1f);
    }
}
