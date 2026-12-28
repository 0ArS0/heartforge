package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * What being at home does, second by second, for the lineages whose strength is not a glandful of fire. The measure is always that of the
 * lair (Lair.pace, cost, sheltered): from level I on 10% faster, from II on 20%; from III on the price is 15% lower; from IV on the burden sleeps.
 * Demon   rest of the Pacto and of the Ignição · price of the Pacto · storms
 * Elf     the body tires later · one arrow in seven comes back · loud blasts and Fragilidade
 * Ent     sap (EntRace) · price of the roots · thirst
 * Fallen  rest of the Vazio · price of the Vazio · Falsa Cura
 */
final class LairRest {
    private LairRest() {}

    private static final Map<UUID, Float> TIRED = new HashMap<>();

    static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> TIRED.remove(e.getEntity().getUUID()));
        bus.addListener(EntityJoinLevelEvent.class, e -> {                             // the Elf's price is his arrow
            if (e.getLevel().isClientSide() || e.loadedFromDisk() || !(e.getEntity() instanceof AbstractArrow a) || a.pickup != AbstractArrow.Pickup.ALLOWED) return;
            if (!(a.getOwner() instanceof ServerPlayer p) || Lair.level(p) < 3 || Kin.of(p) != Kin.ELF || p.getRandom().nextFloat() >= 0.15f) return;
            net.minecraft.world.item.ItemStack back = a.getPickupItemStackOrigin().copyWithCount(1);
            if (back.isEmpty() || back.isDamageableItem()) return;                    // a thrown trident is not an arrow
            a.pickup = AbstractArrow.Pickup.DISALLOWED;
            p.getInventory().placeItemBackInInventory(back);
        });
    }

    /** Once a second, only while he is in it. */
    static void second(ServerPlayer p, Kin kin) {
        int rest = Math.round(20 * (Lair.pace(p) - 1));                               // ticks of rest won in this second
        switch (kin) {
            case DEMON -> {
                Signatures.rest(p, rest);
                InfernalIgnition.rest(p, rest);
            }
            case FALLEN -> FallenHeart.rest(p, rest);
            case ELF -> {
                var food = p.getFoodData();
                float now = food.getExhaustionLevel(), was = TIRED.getOrDefault(p.getUUID(), now);
                if (now > was) food.setExhaustion(now = was + (now - was) / Lair.pace(p));
                TIRED.put(p.getUUID(), now);
                if (moonlit(p)) LairPiece.heat(p, kin);
            }
            default -> {}
        }
    }

    /** His feet in the water, the moon over him: not under a roof, not in the rain, not with a new moon. */
    private static boolean moonlit(ServerPlayer p) {
        Level l = p.level();
        long hour = l.getDayTime() % 24000;
        return p.isInWater() && !p.isUnderWater() && hour >= 13000 && hour < 23000 && l.dimensionType().hasSkyLight() && !l.dimensionType().hasCeiling()
                && l.getMoonPhase() != 4 && !l.isRaining() && l.canSeeSky(net.minecraft.core.BlockPos.containing(p.getEyePosition()));
    }
}
