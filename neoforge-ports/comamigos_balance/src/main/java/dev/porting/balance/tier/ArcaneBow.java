package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Arco Arcano (Elf + Warmage): an arrow from a bow that holds its own magic (item tags comamigos_balance:elfo_arco/*)
 * is followed, half a second later, by a hit of that school of Iron's Spells magic. Half a second so the arrow's
 * invulnerability window is over and both hits count; a target immune to that magic just takes the arrow.
 * Strength follows the race stage (power elfo_arco_arcano / _2 / _3, swapped by the elf's tier_powers) and is higher
 * under the full moon. At most one magic hit per second per player, and each one costs mana (MANA_COST): without
 * enough mana the arrow hits alone.
 */
public final class ArcaneBow {
    private ArcaneBow() {}

    static final String WARMAGE = "origins_classes_iss:warmage";
    static final int DELAY = 11, COOLDOWN = 20;
    /** [normal, full moon] extra magic damage per stage (2 = one heart). */
    static final float[][] DAMAGE = {{2f, 3f}, {3f, 4.5f}, {4f, 6f}};
    /** Mana each magic hit costs, per stage. Not enough mana: the arrow hits alone. */
    static final float[] MANA_COST = {15f, 20f, 25f};   // about a cheap spell: firing non-stop empties 100 mana in ~6-7 hits
    static final ResourceLocation[] STAGES = {
            rl("elfo_arco_arcano"), rl("elfo_arco_arcano_2"), rl("elfo_arco_arcano_3")};

    private record School(TagKey<Item> bows, ResourceKey<DamageType> damage) {}

    private static final List<School> SCHOOLS = List.of(
            school("gelo", "ice_magic"), school("natureza", "nature_magic"), school("ender", "ender_magic"),
            school("eldritch", "eldritch_magic"), school("sagrado", "holy_magic"), school("sangue", "blood_magic"));

    private record Pending(ServerLevel level, UUID target, UUID owner, ResourceKey<DamageType> damage, float amount, long due) {}

    private static final List<Pending> PENDING = new ArrayList<>();
    private static final Map<UUID, Long> READY_AT = new HashMap<>();

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, path);
    }

    private static School school(String tag, String damage) {
        return new School(TagKey.create(Registries.ITEM, rl("elfo_arco/" + tag)),
                ResourceKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath("irons_spellbooks", damage)));
    }

    public static void register(IEventBus bus) {
        bus.addListener(LivingDamageEvent.Post.class, e -> {
            if (!(e.getSource().getDirectEntity() instanceof AbstractArrow arrow)) return;
            if (!(e.getSource().getEntity() instanceof ServerPlayer sp) || !(sp.level() instanceof ServerLevel lv)) return;
            LivingEntity target = e.getEntity();
            if (target == sp || e.getNewDamage() <= 0) return;
            int stage = stage(sp);
            if (stage < 0 || !WARMAGE.equals(OriginsCompat.playerClass(sp))) return;
            ItemStack bow = arrow.getWeaponItem();
            if (bow == null || bow.isEmpty()) bow = sp.getMainHandItem();
            School school = null;
            for (School s : SCHOOLS) if (bow.is(s.bows())) { school = s; break; }
            if (school == null) return;
            long now = lv.getGameTime();
            if (now < READY_AT.getOrDefault(sp.getUUID(), 0L)) return;
            if (!ModList.get().isLoaded("irons_spellbooks") || !ArcaneBowMana.spend(sp, MANA_COST[stage])) return;
            READY_AT.put(sp.getUUID(), now + COOLDOWN);
            boolean fullMoon = !lv.isDay() && lv.getMoonPhase() == 0;
            float amount = DAMAGE[stage][fullMoon ? 1 : 0];
            PENDING.add(new Pending(lv, target.getUUID(), sp.getUUID(), school.damage(), amount, now + DELAY));
        });

        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (PENDING.isEmpty()) return;
            for (Iterator<Pending> it = PENDING.iterator(); it.hasNext(); ) {
                Pending p = it.next();
                if (p.level().getGameTime() < p.due()) continue;
                it.remove();
                if (!(p.level().getEntity(p.target()) instanceof LivingEntity target) || !target.isAlive()) continue;
                var type = p.level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolder(p.damage());
                if (type.isEmpty()) continue;   // Iron's Spells missing: no magic hit
                ServerPlayer owner = p.level().getServer().getPlayerList().getPlayer(p.owner());
                // Bows like the Cursed Bow fire several phantom arrows that ignore the hurt cooldown, so the target can
                // be invulnerable again by now: the magic hit (once a second, paid in mana) goes through anyway.
                target.invulnerableTime = 0;
                target.hurt(new DamageSource(type.get(), owner, owner), p.amount());
            }
        });
    }

    /** 0, 1, 2 for Arco Arcano I/II/III, -1 if the player has none. */
    private static int stage(ServerPlayer sp) {
        for (int i = STAGES.length - 1; i >= 0; i--) if (OriginsCompat.hasPower(sp, STAGES[i])) return i;
        return -1;
    }
}
