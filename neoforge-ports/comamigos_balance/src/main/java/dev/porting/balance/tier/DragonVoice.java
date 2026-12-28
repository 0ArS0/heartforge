package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;


import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.HashMap;
import java.util.Map;

/** Temporary fear. No goal replacement, saved changes to creatures or player control. */
public final class DragonVoice {
    private record Flight(Vec3 source, long until) {}
    private static final Map<Monster, Flight> FLEE = new HashMap<>();
    /** Who is holding the exhale key -> ticks held so far. */
    private static final Map<java.util.UUID, Integer> EXHALING = new HashMap<>();
    private static final int WARM_COST = 3, WARM_EVERY = 40;
    private static final String ROAR = "hf_dragon_roar_until", WARM = "hf_dragon_warm_until";

    public static void register(IEventBus bus) {
        bus.addListener(LivingChangeTargetEvent.class, e -> {
            if (!FLEE.isEmpty() && e.getNewAboutToBeSetTarget() != null
                    && e.getEntity() instanceof Monster mob && FLEE.containsKey(mob)) e.setCanceled(true);
        });
        bus.addListener(net.neoforged.neoforge.event.server.ServerStoppedEvent.class, e -> { FLEE.clear(); EXHALING.clear(); });
        bus.addListener(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent.class, e -> EXHALING.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (!EXHALING.isEmpty()) for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) if (EXHALING.containsKey(p.getUUID())) exhaling(p);
            if (FLEE.isEmpty()) return;
            long now = e.getServer().overworld().getGameTime();
            FLEE.entrySet().removeIf(entry -> {
                Monster mob = entry.getKey();
                Flight flight = entry.getValue();
                if (!mob.isAlive() || now >= flight.until) return true;
                if ((flight.until-now)%15 == 0 && mob.getNavigation().isDone()) retreat(mob,flight.source);
                return false;
            });
        });
    }

    /** The exhale key went down or up (DragonBreath.Warmth). */
    static void onExhale(ServerPlayer p, boolean down) {
        if (!down || !p.isAlive() || p.isSpectator()) { EXHALING.remove(p.getUUID()); return; }
        EXHALING.put(p.getUUID(),0);
    }

    /** While the key is held: a short flame leaves the mouth, and whatever is in reach is heated every two seconds. */
    private static void exhaling(ServerPlayer p) {
        long now = p.server.overworld().getGameTime();
        int held = EXHALING.merge(p.getUUID(),1,Integer::sum)-1;
        if (!p.isAlive() || p.isSpectator()) { EXHALING.remove(p.getUUID()); return; }
        if (!DragonBreath.canExhale(p) || DragonBreath.fuel(p)<Lair.cost(p,WARM_COST)) {
            hint(p,DragonBreath.canExhale(p)?"fuel":"air",WARM_COST);
            EXHALING.remove(p.getUUID());                       // press again once there is breath
            return;
        }
        DragonBreath.flameTongue(p,held);
        if (now<p.getPersistentData().getLong(WARM) || held%10!=0) return;
        if (DragonBreath.warm(p)) {
            DragonBreath.spendFuel(p,Lair.cost(p,WARM_COST));
            DragonBreath.flush(p);
            p.getPersistentData().putLong(WARM,now+WARM_EVERY);
        } else if (held==0) hint(p,"target");
    }

    private static void retreat(Monster mob, Vec3 from) {
        Vec3 away = DefaultRandomPos.getPosAway(mob, 7, 3, from);
        if (away != null) mob.getNavigation().moveTo(away.x, away.y, away.z, 1.15);
    }

    public static void commands(CommandDispatcher<CommandSourceStack> d) {
        for (String word : new String[]{"rugido","aquecer"}) {
            d.register(Commands.literal("heartforge").then(Commands.literal(word).executes(c ->
                c.getSource().getEntity() instanceof ServerPlayer sp ? invoke(sp,word.equals("rugido")) : 0)));
        }
    }

    private static int hint(ServerPlayer p, String key, Object... args) {
        p.displayClientMessage(Component.translatable("comamigos_balance.dragon."+key,args),true);
        return 0;
    }

    private static int invoke(ServerPlayer p, boolean roar) {
        if (!p.isAlive() || p.isSpectator() || !DragonBreath.has(p)) return 0;
        String key = roar ? ROAR : WARM;
        long now = p.server.overworld().getGameTime();
        long wait = p.getPersistentData().getLong(key)-now;
        if (wait>0) return hint(p,"wait",(wait+19)/20);
        if (!DragonBreath.canExhale(p)) return hint(p,"air");
        float cost = Lair.cost(p,roar ? 15 : WARM_COST);
        if (DragonBreath.fuel(p)<cost) return hint(p,"fuel",(int) Math.ceil(cost));
        if (!roar && !DragonBreath.warm(p)) return hint(p,"target");
        DragonBreath.spendFuel(p,cost);
        DragonBreath.flush(p);
        p.getPersistentData().putLong(key,now+(roar?1200:WARM_EVERY));
        if (!roar) { for (int i=0;i<4;i++) DragonBreath.flameTongue(p,i); return 1; }

        var level = p.serverLevel();
        DragonRoars.play(p);
        Vec3 mouth = p.getEyePosition().add(p.getLookAngle().scale(.8));
        level.sendParticles(ParticleTypes.GUST,mouth.x,mouth.y,mouth.z,3,.15,.12,.15,.02);
        int affected = 0;
        for (Monster mob : level.getEntitiesOfClass(Monster.class,p.getBoundingBox().inflate(16))) {
            if (!mob.isAlive() || mob.isNoAi() || mob instanceof OwnableEntity || mob.isPassenger()
                    || mob.isVehicle() || mob.distanceToSqr(p)>256 || mob.getAttributeBaseValue(Attributes.MAX_HEALTH)>40
                    || Signatures.isBoss(mob) || p.isAlliedTo(mob) || !p.hasLineOfSight(mob)) continue;
            mob.setTarget(null);
            FLEE.put(mob,new Flight(p.position(),now+60));
            retreat(mob,p.position());
            if (++affected==8) break;
        }
        hint(p,"roar",affected);
        return 1;
    }
}
