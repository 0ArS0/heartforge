package dev.porting.balance.tier;

import io.redspace.ironsspellbooks.api.magic.MagicData;
import io.redspace.ironsspellbooks.network.SyncManaPacket;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.PacketDistributor;

/** Iron's Spells side of the Arco Arcano: only loaded when irons_spellbooks is present. */
final class ArcaneBowMana {
    private ArcaneBowMana() {}

    /** Takes {@code cost} mana if the player has it all; false (and nothing taken) otherwise. */
    static boolean spend(ServerPlayer sp, float cost) {
        MagicData data = MagicData.getPlayerMagicData(sp);
        if (data == null || data.getMana() < cost) return false;
        data.setMana(data.getMana() - cost);
        PacketDistributor.sendToPlayer(sp, new SyncManaPacket(data));
        return true;
    }
}
