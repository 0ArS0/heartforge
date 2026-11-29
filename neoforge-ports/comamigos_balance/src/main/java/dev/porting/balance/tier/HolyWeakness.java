package dev.porting.balance.tier;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ItemSupplier;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * Dem\u00f4nio: "Profano" (comamigos_balance:fiend_holy_weakness, every tier). Holy things hurt the fiend:
 *  - his own trait (fiend_holy_weakness.json): irons_spellbooks:holy_magic_resist -0.5, so Iron's Spells' resist math
 *    makes every holy spell hit him for ~1.5x (handled by ISS itself, never multiplied again here);
 *  - Vampirism holy water (vampirism:holy_water, not covered by the ISS resist) deals HOLY_WATER_MULT (1.5x);
 *  - holy water splash bottles only hurt vampires/undead in Vampirism: a fiend in the splash now takes holy_water
 *    damage with Vampirism's own non-vampire undead formula (then the 1.5x). Holy water bottles can't be drunk;
 *  - every holy hit (#comamigos_balance:holy) repels him REPEL blocks/tick away from the source, after the damage;
 *  - Iron's Spells priests target fiends on sight (and stay neutral to everyone else);
 *  - holy heals hurt him and holy areas push and burn him: HolyIss (only loaded with Iron's Spells).
 * Vampirism is only touched through events and registry ids (no compile dependency).
 */
public final class HolyWeakness {
    private HolyWeakness() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_holy_weakness");
    static final TagKey<DamageType> HOLY = TagKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "holy"));
    static final ResourceKey<DamageType> HOLY_WATER = ResourceKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath("vampirism", "holy_water"));
    static final ResourceKey<DamageType> HOLY_MAGIC = ResourceKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "holy_magic"));
    static final ResourceLocation PRIEST = ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "priest");

    static final float HOLY_WATER_MULT = 1.5f;         // holy water hurts the fiend 50% more
    static final double REPEL = 1.0, REPEL_LIFT = 0.3;  // holy damage pushes him away
    // Vampirism's splash formula with the pack's config/vampirism-balance.toml values
    static final double SPLASH_DAMAGE = 5;             // holyWaterSplashDamage
    static final double TIER_INC = 2.0;                // holyWaterTierDamageInc (enhanced x2, ultimate x4)
    static boolean quietRepel;                         // set by HolyIss while a holy area burns him (the area pushes on its own)

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && e.getSource().is(HOLY_WATER) && isProfane(sp)) {
                e.setAmount(e.getAmount() * HOLY_WATER_MULT);
            }
        });
        bus.addListener(LivingDamageEvent.Post.class, e -> {
            if (quietRepel || !(e.getEntity() instanceof ServerPlayer sp) || e.getNewDamage() <= 0) return;
            if (e.getSource().is(HOLY) && isProfane(sp)) repel(sp, sourcePos(e.getSource()), REPEL, REPEL_LIFT);
        });
        if (ModList.get().isLoaded("vampirism")) bus.addListener(ProjectileImpactEvent.class, HolyWeakness::holyWaterSplash);
        if (ModList.get().isLoaded("irons_spellbooks")) {
            bus.addListener(EntityJoinLevelEvent.class, HolyWeakness::priestHatesFiends);
            HolyIss.register(bus);
        }
    }

    /** The fiend's own trait (the power), not the race id, so it follows the origin's power list. */
    static boolean isProfane(ServerPlayer sp) {
        return OriginsCompat.hasPower(sp, POWER);
    }

    /** Where holy damage came from: the projectile/direct entity, else the attacker, else the source position. */
    static Vec3 sourcePos(DamageSource s) {
        if (s.getDirectEntity() != null) return s.getDirectEntity().position();
        if (s.getEntity() != null) return s.getEntity().position();
        return s.getSourcePosition();
    }

    /** Horizontal push away from {@code from} (backwards from his look when there is no usable direction). */
    static void repel(ServerPlayer sp, Vec3 from, double strength, double lift) {
        Vec3 dir = from == null ? Vec3.ZERO : new Vec3(sp.getX() - from.x, 0, sp.getZ() - from.z);
        if (dir.lengthSqr() < 1.0E-4) dir = sp.getLookAngle().multiply(-1, 0, -1);
        if (dir.lengthSqr() < 1.0E-4) return;
        dir = dir.normalize().scale(strength);
        sp.push(dir.x, lift, dir.z);
        sp.hurtMarked = true;                          // sends the new velocity to the client
    }

    /** Vampirism holy water splash bottle landing near fiends (Vampirism itself ignores non-vampire players). */
    private static void holyWaterSplash(ProjectileImpactEvent e) {
        Projectile pr = e.getProjectile();
        if (pr.level().isClientSide() || !(pr instanceof ItemSupplier supplier)) return;
        ItemStack bottle = supplier.getItem();
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(bottle.getItem());
        if (!"vampirism".equals(id.getNamespace()) || !id.getPath().startsWith("holy_water_splash_bottle_")) return;
        String tier = id.getPath().substring("holy_water_splash_bottle_".length());
        double tierMult = switch (tier) {
            case "enhanced" -> TIER_INC;
            case "ultimate" -> TIER_INC * TIER_INC;
            default -> 1.0;
        };
        ServerLevel l = (ServerLevel) pr.level();
        var type = l.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolder(HOLY_WATER);
        if (type.isEmpty()) return;
        Entity owner = pr.getOwner();
        Entity direct = e.getRayTraceResult() instanceof EntityHitResult hit ? hit.getEntity() : null;
        for (ServerPlayer sp : l.getEntitiesOfClass(ServerPlayer.class, pr.getBoundingBox().inflate(4.0, 2.0, 4.0))) {
            if (!sp.isAlive() || sp.isSpectator() || !isProfane(sp)) continue;
            if (owner instanceof Player op && op != sp && !op.canHarmPlayer(sp)) continue;   // same PvP rule as Vampirism
            double d = pr.distanceToSqr(sp);
            if (d >= 16.0) continue;
            double affect = sp == direct ? 1.0 : 1.0 - Math.sqrt(d) / 4.0;
            double dmg = affect * 0.5 * SPLASH_DAMAGE * tierMult + 0.5;   // Vampirism: non-vampire undead take half
            sp.hurt(new DamageSource((Holder<DamageType>) type.get(), pr, owner), (float) dmg);
        }
    }

    /** Iron's Spells priests (the only ISS mob casting holy attack spells) attack fiends on sight. */
    private static void priestHatesFiends(EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide() || !(e.getEntity() instanceof PathfinderMob mob)) return;
        if (!PRIEST.equals(BuiltInRegistries.ENTITY_TYPE.getKey(mob.getType()))) return;
        ((dev.porting.balance.mixin.MobTargetSelectorAccessor) mob).comamigos$targetSelector().addGoal(2,
                new NearestAttackableTargetGoal<>(mob, Player.class, 10, true, false,
                        t -> t instanceof ServerPlayer sp && !sp.isCreative() && !sp.isSpectator() && isProfane(sp)));
    }
}
