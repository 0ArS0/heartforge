package dev.porting.balance.tier;

import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.animal.Bee;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;

/**
 * Realistic Bees gives companions to every bee it sees for the first time. It means to leave out bees let out of a
 * bottle or an egg, but only asks how a bee came to be when it is born in the wild, so one bottled bee became four, again
 * and again. Here every bee that did not come from the wild gets the mark by which that mod leaves a bee alone. Without
 * that mod the mark means nothing.
 */
public final class LoneBees {
    private LoneBees() {}

    public static void register(IEventBus bus) {
        bus.addListener(FinalizeSpawnEvent.class, e -> {
            if (!(e.getEntity() instanceof Bee bee)) return;
            MobSpawnType how = e.getSpawnType();
            if (how != MobSpawnType.NATURAL && how != MobSpawnType.CHUNK_GENERATION) bee.addTag("realisticbees.ignorebee");
        });
    }
}
