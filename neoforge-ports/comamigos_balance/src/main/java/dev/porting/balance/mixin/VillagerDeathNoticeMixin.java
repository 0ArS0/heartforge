package dev.porting.balance.mixin;

import java.lang.reflect.Method;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.players.PlayerList;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.npc.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * The villager reputation mod tells the whole server of every villager's death: a raid on a village nobody knows floods the chat
 * (owner, 2026-12-30). Now only those who would care hear of it: whoever that villager trusts (or better), hired, or was walking with.
 * If that mod changes and these can't be read, everyone hears, as before.
 */
@Pseudo
@Mixin(targets = "com.jvn.villagerretaliation.event.VillagerRetaliationEvents", remap = false)
public abstract class VillagerDeathNoticeMixin {
    private static Method hf$level, hf$trust, hf$hirer, hf$leader;
    private static int hf$enough;
    private static boolean hf$missing;

    @Redirect(method = "broadcastVillagerDeathMessage", require = 0, at = @At(value = "INVOKE", remap = false,
            target = "Lnet/minecraft/server/players/PlayerList;broadcastSystemMessage(Lnet/minecraft/network/chat/Component;Z)V"))
    private static void hf$onlyWhoCares(PlayerList all, Component text, boolean overlay, Villager dead, DamageSource source) {
        for (ServerPlayer p : all.getPlayers()) if (hf$cares(p, dead)) p.sendSystemMessage(text, overlay);
    }

    private static boolean hf$cares(ServerPlayer p, Villager dead) {
        if (hf$missing) return true;
        try {
            if (hf$leader == null) {
                String base = "com.jvn.villagerretaliation.";
                Class<?> levels = Class.forName(base + "reputation.VillagerReputationLevel");
                hf$level = Class.forName(base + "reputation.VillagerReputationManager").getMethod("getReputationLevel", ServerLevel.class, AbstractVillager.class, UUID.class);
                hf$trust = levels.getMethod("trustRank");
                hf$enough = (int) hf$trust.invoke(levels.getField("TRUSTED").get(null));
                hf$hirer = Class.forName(base + "interaction.HiredVillagerContractService").getMethod("currentContractHirer", Villager.class);
                hf$leader = Class.forName(base + "interaction.VillagerRecruitmentService").getMethod("followingPlayerId", Villager.class);
            }
            UUID id = p.getUUID();
            return (int) hf$trust.invoke(hf$level.invoke(null, (ServerLevel) dead.level(), dead, id)) >= hf$enough
                    || hf$hirer.invoke(null, dead) instanceof Optional<?> h && h.filter(id::equals).isPresent()
                    || hf$leader.invoke(null, dead) instanceof Optional<?> l && l.filter(id::equals).isPresent();
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            hf$missing = true;
            com.mojang.logging.LogUtils.getLogger().warn("Villager deaths go to everyone again: the reputation could not be read", e);
            return true;
        }
    }
}
