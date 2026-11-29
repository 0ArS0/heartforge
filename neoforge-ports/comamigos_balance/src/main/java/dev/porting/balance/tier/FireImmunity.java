package dev.porting.balance.tier;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.fml.ModList;

/** Race-based fire immunity (NeoOrigins) without a hard dependency. */
public final class FireImmunity {
    private FireImmunity() {}

    private static final boolean ORIGINS = ModList.get().isLoaded("neoorigins");

    public static boolean raceImmune(LivingEntity e) {
        return ORIGINS && e instanceof ServerPlayer sp && OriginsCompat.fireImmune(sp);
    }

    public static Component protector(ServerPlayer sp) {
        return ORIGINS ? OriginsCompat.protector(sp) : Component.translatable("comamigos_balance.nether_heat.race.generic");
    }
}
