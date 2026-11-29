package dev.porting.balance.tier;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Óleos de Magma, the body side: lava holds the Demônio the way water holds anyone else. He can dive and swim in it
 * (the lava itself is told so in LavaSwimMixin) and wades through it at the pace of someone striding through water in
 * the best boots, instead of crawling. Nothing here protects from the heat: that is the race's own fire immunity.
 */
public final class LavaSwim {
    private LavaSwim() {}

    public static boolean swims(Entity e) {
        if (!(e instanceof Player p)) return false;
        if (p instanceof ServerPlayer sp) return FiendSync.serverHas(sp, FiendSync.MAGMA);
        return p.isLocalPlayer() && FiendSync.clientHas(FiendSync.MAGMA);
    }

    public static void register(IEventBus bus) {
        // Skin made of fire does not catch fire: lava, flames and burning blows leave no flames on the Demônio. The only
        // time he burns is when he lights himself (Ignição Infernal), and that fire is his own.
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || sp.getRemainingFireTicks() <= 0) return;
            if (!OriginsCompat.race(sp).endsWith(":fiend") || InfernalIgnition.active(sp)) return;
            sp.clearFire();
            sp.setSharedFlagOnFire(false);
        });
        bus.addListener(PlayerTickEvent.Pre.class, e -> {
            Player p = e.getEntity();
            if (!p.isInLava() || p.getAbilities().flying || p.isPassenger() || !swims(p)) return;
            // lava lets a body push with 0.02 a tick; water with the best boots lets it push with its whole walking pace
            float extra = (float) p.getAttributeValue(Attributes.MOVEMENT_SPEED) * (p.isSprinting() ? 1.3f : 1f) - 0.02f;
            if (extra > 0f) p.moveRelative(extra, new Vec3(p.xxa, p.yya, p.zza));
            // up and down: lava drags twice as hard as water, so the kick that lifts a swimmer has to be that much stronger
            double lift = 0;
            if (((dev.porting.balance.mixin.LivingJumpAccessor) p).hf$jumping()) lift += 0.13;
            if (p.isShiftKeyDown()) lift -= 0.13;
            // swimming stretched out, he goes where he looks, like in water
            if (p.isSwimming() && p.zza > 0) lift += p.getLookAngle().y * 0.16;
            if (lift != 0) p.setDeltaMovement(p.getDeltaMovement().add(0, lift, 0));
        });
    }
}
