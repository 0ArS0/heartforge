package dev.porting.balance.tier;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * The horse mod's kicks and charges scale up to 30 damage: a wild mustang killed a full-diamond player in two kicks
 * (owner, 2026-12-02). A kick still hurts and still knocks back, but against a person it lands for at most 6 (three
 * hearts). Horses fighting mobs keep their full strength.
 */
public final class HorseKick {
    private HorseKick() {}

    static final float MAX_ON_PLAYER = 6f;

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.LOW, LivingIncomingDamageEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer)) return;
            boolean horseType = e.getSource().typeHolder().unwrapKey()
                    .map(k -> k.location().getNamespace().equals("icys-better-horses")).orElse(false);
            if (!horseType && !(e.getSource().getEntity() instanceof AbstractHorse)) return;
            if (e.getAmount() > MAX_ON_PLAYER) e.setAmount(MAX_ON_PLAYER);
        });
    }
}
