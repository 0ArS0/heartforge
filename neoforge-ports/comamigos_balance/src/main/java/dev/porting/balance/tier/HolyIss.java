package dev.porting.balance.tier;

import io.redspace.ironsspellbooks.api.events.SpellHealEvent;
import io.redspace.ironsspellbooks.api.events.SpellPreCastEvent;
import io.redspace.ironsspellbooks.api.registry.SchoolRegistry;
import io.redspace.ironsspellbooks.damage.DamageSources;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.ChatFormatting;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Profano, the Iron's Spells part (only loaded when irons_spellbooks is present):
 *  - holy heals (Heal, Greater Heal, Blessing of Life, Healing Circle, Cloud of Regeneration... every SpellHealEvent of
 *    the holy school) reaching a fiend are cancelled (LivingHealEvent right after) and deal the same amount as
 *    holy_magic damage, scaled by ISS's holy resist (his -50% makes it ~1.5x);
 *  - holy areas (healing_aoe = Healing Circle, sunbeam): once per second a fiend inside is pushed out (AREA_PUSH) and
 *    burned for AREA_DAMAGE holy_magic (~3 with his resist). A heal from the area he stands in is only cancelled,
 *    the area's own damage already counts.
 *  - a fiend cannot cast holy spells at all: SpellPreCastEvent (posted by AbstractSpell#attemptInitiateCast, which
 *    spellbooks, the cast keys AND Scroll#use all go through) is cancelled with an actionbar message.
 */
final class HolyIss {
    private HolyIss() {}

    static final Set<ResourceLocation> AREAS = Set.of(
            ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "healing_aoe"),
            ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "sunbeam"));
    static final float AREA_DAMAGE = 2f;               // per second inside a holy area (before his holy resist)
    static final double AREA_PUSH = 0.5, AREA_LIFT = 0.1;

    private record Pending(float amount, LivingEntity caster, long tick) {}

    private static final Map<UUID, Pending> PENDING = new HashMap<>();
    private static final Set<UUID> IN_AREA = new HashSet<>();

    static void register(IEventBus bus) {
        bus.addListener(EventPriority.HIGH, SpellPreCastEvent.class, HolyIss::blockHolyCast);
        bus.addListener(SpellHealEvent.class, e -> {
            if (e.getTargetEntity() instanceof ServerPlayer sp && e.getSchoolType() == SchoolRegistry.HOLY.get()
                    && HolyWeakness.isProfane(sp)) {
                PENDING.put(sp.getUUID(), new Pending(e.getHealAmount(), e.getEntity(), sp.level().getGameTime()));
            }
        });
        // ISS posts SpellHealEvent and then calls heal(): that heal is the one cancelled here
        bus.addListener(EventPriority.HIGHEST, LivingHealEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            Pending p = PENDING.remove(sp.getUUID());
            if (p == null || sp.level().getGameTime() - p.tick() > 1) return;
            e.setCanceled(true);
            if (!IN_AREA.contains(sp.getUUID())) hurtHoly(sp, p.amount(), p.caster(), null);
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (e.getServer().getTickCount() % 20 != 0) return;
            IN_AREA.clear();
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                if (!sp.isAlive() || sp.isSpectator() || sp.isCreative() || !HolyWeakness.isProfane(sp)) continue;
                for (Entity area : sp.level().getEntities(sp, sp.getBoundingBox().inflate(8.0),
                        en -> AREAS.contains(BuiltInRegistries.ENTITY_TYPE.getKey(en.getType())))) {
                    if (!area.getBoundingBox().intersects(sp.getBoundingBox())) continue;
                    IN_AREA.add(sp.getUUID());
                    HolyWeakness.repel(sp, area.position(), AREA_PUSH, AREA_LIFT);
                    HolyWeakness.quietRepel = true;    // the area pushes gently, not with the 1.0 holy repulsion
                    try {
                        hurtHoly(sp, AREA_DAMAGE, null, area.position());
                    } finally {
                        HolyWeakness.quietRepel = false;
                    }
                    break;                             // one burn per second, however many areas overlap
                }
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            PENDING.remove(e.getEntity().getUUID());
            IN_AREA.remove(e.getEntity().getUUID());
        });
    }

    /** The holy school refuses the fiend: any holy spell he starts (book, cast key or scroll) is cancelled. */
    private static void blockHolyCast(SpellPreCastEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer sp) || e.getSchoolType() != SchoolRegistry.HOLY.get()) return;
        if (!HolyWeakness.isProfane(sp)) return;
        e.setCanceled(true);
        sp.displayClientMessage(Component.translatable("comamigos_balance.fiend.holy_cast_blocked").withStyle(ChatFormatting.RED), true);
    }

    /** holy_magic damage scaled like an ISS holy spell (DamageSources.getResist = 2 - holy resist). */
    private static void hurtHoly(ServerPlayer sp, float amount, LivingEntity caster, Vec3 at) {
        var type = sp.level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolder(HolyWeakness.HOLY_MAGIC);
        if (type.isEmpty() || amount <= 0) return;
        Holder<DamageType> holder = type.get();
        DamageSource src = caster != null ? new DamageSource(holder, caster, caster)
                : at != null ? new DamageSource(holder, at) : new DamageSource(holder);
        sp.hurt(src, amount * DamageSources.getResist(sp, SchoolRegistry.HOLY.get()));
    }
}
