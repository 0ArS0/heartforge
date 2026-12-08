package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.ThrownTrident;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;

/**
 * Bow balance that the bows' own mods have no config for (the rest is data and configs, from gen_arcos.py).
 * <ul>
 * <li>Arrow damage multipliers for bows of other mods that sat below their era's window.</li>
 * <li>Too Many Bows accessories count on every other bow too (vanilla, Simply Bows, other mods): bow damage multiplier,
 * crit chance (x1.5, like TMB does it), draw speed, and the Fletcher's Talisman's 25% chance to spare durability.
 * TMB's own bows already read them, so they are skipped. Only the arrow is affected: the abilities of Simply Bows
 * (fields, spikes, bubbles) keep their own damage.</li>
 * </ul>
 * Simply Bows frames and strings on TMB bows are not done: TMB bows never read Simply Bows upgrades.
 */
public final class BowBalance {
    private BowBalance() {}

    /** Same numbers as JAVA_MULT in gen_arcos.py (the java= column of its bow table): keep them in step. */
    private static final Map<ResourceLocation, Double> ARROW_MULT = Map.of(
            ResourceLocation.parse("aquaculture:neptunium_bow"), 1.4,
            ResourceLocation.parse("botania:crystal_bow"), 1.15,
            ResourceLocation.parse("iceandfire:dragonbone_bow"), 1.5,
            ResourceLocation.parse("cataclysm:cursed_bow"), 1.3);

    private static final String TMB = "too_many_bows";
    private static final ResourceLocation DAMAGE = ResourceLocation.fromNamespaceAndPath(TMB, "bow_damage");
    private static final ResourceLocation CRIT = ResourceLocation.fromNamespaceAndPath(TMB, "bow_crit_chance");
    private static final ResourceLocation DRAW = ResourceLocation.fromNamespaceAndPath(TMB, "bow_draw_speed");
    private static final String TALISMAN_TAG = "too_many_bows:fletchers_talisman_equipped";
    private static final Map<ResourceLocation, Optional<Holder.Reference<Attribute>>> HOLDERS = new HashMap<>();
    /** Game time of the last durability spared per player: a shot with several arrows spares at most one point. */
    private static final Map<UUID, Long> SPARED = new HashMap<>();

    public static void register(IEventBus bus) {
        boolean tmb = ModList.get().isLoaded(TMB);
        bus.addListener(EntityJoinLevelEvent.class, e -> onArrow(e, tmb));
        if (tmb) bus.addListener(LivingEntityUseItemEvent.Tick.class, BowBalance::onDraw);
    }

    private static void onArrow(EntityJoinLevelEvent e, boolean tmb) {
        if (e.getLevel().isClientSide() || e.loadedFromDisk()) return;
        if (!(e.getEntity() instanceof AbstractArrow arrow) || arrow instanceof ThrownTrident) return;
        ItemStack weapon = arrow.getWeaponItem();
        if (weapon == null || weapon.isEmpty()) return;
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(weapon.getItem());
        Double mult = ARROW_MULT.get(id);
        if (mult != null) arrow.setBaseDamage(arrow.getBaseDamage() * mult);

        if (!tmb || TMB.equals(id.getNamespace()) || !(weapon.getItem() instanceof BowItem)) return;
        if (!(arrow.getOwner() instanceof Player p)) return;
        double dmg = value(p, DAMAGE, 1.0);
        if (dmg != 1.0) arrow.setBaseDamage(arrow.getBaseDamage() * Math.max(0, Math.min(10, dmg)));
        double crit = value(p, CRIT, 0.0);
        if (crit > 0 && p.getRandom().nextDouble() < crit) arrow.setBaseDamage(arrow.getBaseDamage() * 1.5);
        if (p.getTags().contains(TALISMAN_TAG) && p.getRandom().nextFloat() < 0.25f) spareDurability(p, weapon);
    }

    private static void spareDurability(Player p, ItemStack weapon) {
        long now = p.level().getGameTime();
        Long last = SPARED.put(p.getUUID(), now);
        if (last != null && last == now) return;
        ItemStack held = p.getMainHandItem().is(weapon.getItem()) ? p.getMainHandItem() : p.getOffhandItem();
        if (held.is(weapon.getItem()) && held.isDamageableItem() && held.getDamageValue() > 0)
            held.setDamageValue(held.getDamageValue() - 1);
    }

    /** Faster draw with the TMB draw speed attribute (gloves): on a share of the ticks the bow charges one tick more.
     *  Deterministic and the attribute is synced, so the client animation matches the server (like the era penalty). */
    private static void onDraw(LivingEntityUseItemEvent.Tick e) {
        if (!(e.getEntity() instanceof Player p)) return;
        ItemStack s = e.getItem();
        if (!(s.getItem() instanceof BowItem) || TMB.equals(BuiltInRegistries.ITEM.getKey(s.getItem()).getNamespace())) return;
        double bonus = Math.min(1.0, value(p, DRAW, 1.0) - 1.0);
        if (bonus <= 0) return;
        if (p.tickCount % 10 < Math.round(bonus * 10)) e.setDuration(e.getDuration() - 1);
    }

    private static double value(Player p, ResourceLocation id, double fallback) {
        Optional<Holder.Reference<Attribute>> h = HOLDERS.computeIfAbsent(id, BuiltInRegistries.ATTRIBUTE::getHolder);
        if (h.isEmpty()) return fallback;
        AttributeInstance inst = p.getAttribute(h.get());
        return inst == null ? fallback : inst.getValue();
    }
}
