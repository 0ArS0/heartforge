package dev.porting.balance.mixin;

import java.lang.reflect.Method;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.AbstractVillager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Races that frighten animals (the Dracônico) also make villagers run. A villager who reveres the player, or crowns
 * them as royalty, knows who they are and stays put (owner, 2026-12-02). Standing comes from the villager reputation
 * mod, read by reflection; without that mod nothing changes.
 */
@Pseudo
@Mixin(targets = "com.cyberday1.neoorigins.power.builtin.ScareEntitiesPower", remap = false)
public abstract class ScareVillagerStandingMixin {
    private static Method hf$level;
    private static boolean hf$missing;

    @Inject(method = "fleeMob", at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$knownFace(ServerPlayer player, Mob mob, CallbackInfo ci) {
        if (mob instanceof AbstractVillager v && hf$revered(player, v)) ci.cancel();
    }

    private static boolean hf$revered(ServerPlayer player, AbstractVillager v) {
        if (hf$missing) return false;
        try {
            if (hf$level == null) hf$level = Class.forName("com.jvn.villagerretaliation.reputation.VillagerReputationManager")
                    .getMethod("getReputationLevel", net.minecraft.server.level.ServerLevel.class, AbstractVillager.class, java.util.UUID.class);
            Object lvl = hf$level.invoke(null, player.serverLevel(), v, player.getUUID());
            String n = lvl == null ? "" : ((Enum<?>) lvl).name();
            return n.equals("ROYALTY") || n.equals("REVERED");
        } catch (ReflectiveOperationException | ClassCastException | LinkageError e) {
            hf$missing = true;
            return false;
        }
    }
}
