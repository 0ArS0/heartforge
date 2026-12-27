package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.attachment.OriginAttachments;
import com.cyberday1.neoorigins.evolution.EssenceEvolutionManager;
import com.cyberday1.neoorigins.network.NeoOriginsNetwork;
import dev.porting.balance.tier.LineageMemories;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Lineages that evolve by memories (LineageMemories) are not offered an evolution for their kills, nor may they take it by
 * command. The kills are still counted, so turning the game rule off gives the old way back with nothing lost.
 */
@Mixin(value = EssenceEvolutionManager.class, remap = false)
public abstract class EssenceEvolutionMixin {
    @Inject(method = "onMobKill", at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$countOnly(ServerPlayer player, CallbackInfo ci) {
        if (!LineageMemories.rules(player)) return;
        player.getData(OriginAttachments.originData()).incrementEssenceKills();
        NeoOriginsNetwork.syncEvolutionProgressToPlayer(player);
        ci.cancel();
    }

    @Inject(method = {"acceptEvolution", "declineEvolution"}, at = @At("HEAD"), cancellable = true, require = 0)
    private static void hf$notByKills(ServerPlayer player, CallbackInfo ci) {
        if (LineageMemories.rules(player)) ci.cancel();
    }
}
