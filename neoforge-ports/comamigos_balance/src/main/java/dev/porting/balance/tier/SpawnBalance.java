package dev.porting.balance.tier;

import dev.porting.balance.BalanceConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.MobSpawnEvent;

/**
 * Natural spawning only (structures, spawners, eggs, commands and events are untouched):
 * <ul>
 * <li>per-mod chance ("vampirism=0.1"...) or per-creature chance ("vampirism:vampire=0.015"), everywhere;</li>
 * <li>overworld hostiles: an extra chance that grows with the server tier, and a local density cap (hostiles near the
 * spawn position) that grows with the tier and is lower close to the world spawn, so the start of the game is calmer.</li>
 * <li>cave trolls: their own mod keeps them 2500 blocks away from the world spawn, farther than most companies live.
 * Here they start at {@link #TROLLS_FROM}; the dark and the ten blocks of stone overhead are still asked for.</li>
 * </ul>
 */
public final class SpawnBalance {
    private SpawnBalance() {}

    static final int TROLLS_FROM = 1000;
    private static final net.minecraft.resources.ResourceLocation TROLL = net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("iceandfire", "troll");

    public static void register(IEventBus bus) {
        bus.addListener(MobSpawnEvent.SpawnPlacementCheck.class, e -> {
            if (e.getDefaultResult() || e.getSpawnType() != MobSpawnType.NATURAL || !EntityType.getKey(e.getEntityType()).equals(TROLL)) return;
            BlockPos at = e.getPos(), spawn = e.getLevel().getLevel().getSharedSpawnPos();
            double dx = at.getX() - spawn.getX(), dz = at.getZ() - spawn.getZ();
            if (dx * dx + dz * dz < (double) TROLLS_FROM * TROLLS_FROM || e.getLevel().getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) return;
            if (net.minecraft.world.entity.monster.Monster.isDarkEnoughToSpawn(e.getLevel(), at, e.getRandom())
                    && e.getLevel().getBlockState(at.below()).isValidSpawn(e.getLevel(), at.below(), e.getEntityType()))
                e.setResult(MobSpawnEvent.SpawnPlacementCheck.Result.SUCCEED);
        });
        bus.addListener(MobSpawnEvent.PositionCheck.class, e -> {
            if (e.getSpawnType() != MobSpawnType.NATURAL) return;
            Mob mob = e.getEntity();
            double chance = BalanceConfig.naturalSpawnChance(EntityType.getKey(mob.getType()));
            if (mob.getType().getCategory() == MobCategory.MONSTER && e.getLevel() instanceof ServerLevel level
                    && level.dimension() == Level.OVERWORLD) {
                int tier = Tiers.current(level.getServer());
                chance *= BalanceConfig.monsterChance(tier);
                if (chance > 0 && tooCrowded(level, BlockPos.containing(e.getX(), e.getY(), e.getZ()), tier)) chance = 0;
            }
            if (chance < 1.0 && mob.getRandom().nextDouble() >= chance) {
                e.setResult(MobSpawnEvent.PositionCheck.Result.FAIL);
            }
        });
    }

    /** Max hostiles allowed around a position: grows with the tier, scaled down near the world spawn. */
    public static int cap(ServerLevel level, BlockPos pos, int tier) {
        double cap = BalanceConfig.monsterCapTier1() + BalanceConfig.monsterCapPerTier() * (tier - 1);
        int safe = BalanceConfig.spawnCalmRadius();
        if (safe > 0) {
            BlockPos spawn = level.getSharedSpawnPos();
            double dx = pos.getX() - spawn.getX(), dz = pos.getZ() - spawn.getZ();
            double t = Math.min(1.0, Math.sqrt(dx * dx + dz * dz) / safe);
            double near = BalanceConfig.spawnCalmFactor();
            cap *= near + (1.0 - near) * t;
        }
        return Math.max(2, (int) Math.round(cap));
    }

    private static boolean tooCrowded(ServerLevel level, BlockPos pos, int tier) {
        int r = BalanceConfig.monsterCapRadius();
        if (r <= 0) return false;
        int cap = cap(level, pos, tier);
        AABB box = new AABB(pos).inflate(r, r * 0.75, r);
        return level.getEntitiesOfClass(Mob.class, box, m -> m.isAlive() && m.getType().getCategory() == MobCategory.MONSTER).size() >= cap;
    }
}
