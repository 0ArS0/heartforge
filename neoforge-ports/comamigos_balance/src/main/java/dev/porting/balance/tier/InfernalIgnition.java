package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Demônio: "Ignição Infernal" (comamigos_balance:fiend_infernal_ignition, every tier), active on SNEAK + G (the race key
 * of DragonBreathClient; plain G stays "Pacto Infernal", the fiend's signature). For DURATION_TICKS:
 *  1. Em chamas      - the fiend burns visibly without harm (fire damage is cancelled here, on top of
 *                      origins_fantasy:fire_reduction).
 *  2. Aura de brasas - every second, monsters (Enemy) and mobs targeting him within AURA_RADIUS are set on fire and take
 *                      AURA_DAMAGE fire damage. Never players, pets or other neutral mobs.
 *  3. Espinhos       - whoever hits him in melee burns THORNS_BURN_SECONDS and takes THORNS_DAMAGE.
 *  4. Pele endurecida pelo calor - +ARMOR_BONUS armor and +TOUGHNESS_BONUS armor toughness (transient modifiers): the
 *                      ability's only damage resistance.
 *  5. Degelo (Ápice, power comamigos_balance:fiend_ignition_thaw from tier_powers 3) - snow and ice inside the aura
 *                      melt, THAW_SAMPLES random positions per tick.
 * COOLDOWN_TICKS counts from activation and is kept in the player's persistent data (survives relogging). Water ends
 * the ignition at once (also DousedEmber); logout, death and dimension change end it silently.
 */
public final class InfernalIgnition {
    private InfernalIgnition() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_infernal_ignition");
    public static final ResourceLocation THAW_POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_ignition_thaw");
    static final ResourceLocation ARMOR_ID = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "infernal_ignition_armor");
    static final ResourceLocation TOUGHNESS_ID = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "infernal_ignition_toughness");
    static final String CD_TAG = "comamigos_balance.infernal_ignition_ready";
    static final TagKey<Block> C_ICE = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath("c", "ices"));
    static final TagKey<Block> C_SNOW = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath("c", "snows"));

    static final int DURATION_TICKS = 240;             // 12 s
    static final int COOLDOWN_TICKS = 1200;            // 60 s, from activation
    static final float BURN_PER_SECOND = 1.35f;        // exhaustion each second while lit (~16 over the 12 s, before x1.5): like the dragon breath, paid while it burns
    static final int MIN_FOOD = 6;                     // too hungry (3 drumsticks or less): the ember won't catch
    static final double AURA_RADIUS = 5.0;
    static final float AURA_DAMAGE = 2.0f;             // per second
    static final int AURA_BURN_SECONDS = 3;
    static final int THORNS_BURN_SECONDS = 4;
    static final float THORNS_DAMAGE = 1.0f;
    static final double ARMOR_BONUS = 4.0, TOUGHNESS_BONUS = 2.0;
    static final int THAW_SAMPLES = 40;                // positions tried per tick in the sphere (spread over the 12 s)

    private static final Map<UUID, Long> ACTIVE = new HashMap<>();   // player -> end (overworld game time)
    private static boolean thorns;                     // re-entrancy guard

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (ACTIVE.isEmpty()) return;
            long now = e.getServer().overworld().getGameTime();
            for (Iterator<Map.Entry<UUID, Long>> it = ACTIVE.entrySet().iterator(); it.hasNext(); ) {
                Map.Entry<UUID, Long> en = it.next();
                ServerPlayer sp = e.getServer().getPlayerList().getPlayer(en.getKey());
                if (sp == null) {
                    it.remove();
                    continue;
                }
                if (!sp.isAlive() || now >= en.getValue() || sp.isInWaterOrBubble()) {
                    it.remove();
                    if (sp.isAlive() && !sp.isInWaterOrBubble()) LineageTrials.burnt(sp);
                    finish(sp, sp.isInWaterOrBubble() ? "comamigos_balance.ignition.doused" : "comamigos_balance.ignition.end");
                    continue;
                }
                tick(sp, en.getValue() - now);
            }
        });
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && active(sp)) {
                DamageSource src = e.getSource();
                if (src.is(DamageTypeTags.IS_FIRE)) {
                    e.setCanceled(true);                   // burning is the point, not a wound
                } else if (!thorns && src.getEntity() instanceof LivingEntity att && src.getDirectEntity() == att && att != sp) {
                    thorns = true;                         // melee only: the hitter is the direct source
                    try {
                        att.igniteForSeconds(THORNS_BURN_SECONDS);
                        att.hurt(fire(sp), THORNS_DAMAGE);
                    } finally {
                        thorns = false;
                    }
                }
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) stop(sp, null);
        });
        bus.addListener(PlayerEvent.PlayerChangedDimensionEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) stop(sp, null);
        });
        bus.addListener(LivingDeathEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) stop(sp, null);
        });
    }

    /** Race key (G) from DragonBreath's payload. True when the press was the ignition's (sneaking fiend). */
    public static boolean onKey(ServerPlayer sp, boolean down) {
        if (!ModList.get().isLoaded("neoorigins") || !sp.isShiftKeyDown() || !OriginsCompat.hasPower(sp, POWER)) return false;
        if (down) activate(sp);
        return true;
    }

    public static boolean active(ServerPlayer sp) {
        return ACTIVE.containsKey(sp.getUUID());
    }

    /** At his altar the ignition's rest runs faster. */
    static void rest(ServerPlayer sp, int ticks) {
        long ready = sp.getPersistentData().getLong(CD_TAG);
        if (!active(sp) && ready > sp.server.overworld().getGameTime()) sp.getPersistentData().putLong(CD_TAG, ready - ticks);
    }

    /** Ends an active ignition (message key, or null for silent). The cooldown keeps running. */
    public static void stop(ServerPlayer sp, String msg) {
        if (ACTIVE.remove(sp.getUUID()) != null) finish(sp, msg);
    }

    private static void activate(ServerPlayer sp) {
        if (active(sp)) return;
        if (sp.isInWaterOrBubble()) {
            say(sp, Component.translatable("comamigos_balance.ignition.wet"), ChatFormatting.AQUA);
            return;
        }
        long now = sp.server.overworld().getGameTime();
        long ready = sp.getPersistentData().getLong(CD_TAG);
        if (ready > now && ready - now <= COOLDOWN_TICKS) {   // (a bigger gap means the world time was reset)
            say(sp, Component.translatable("comamigos_balance.ignition.cooldown", (ready - now) / 20 + 1), ChatFormatting.GRAY);
            return;
        }
        if (sp.getFoodData().getFoodLevel() <= MIN_FOOD) {
            say(sp, Component.translatable("comamigos_balance.ignition.hungry"), ChatFormatting.GOLD);
            return;
        }
        sp.getPersistentData().putLong(CD_TAG, now + COOLDOWN_TICKS);
        ACTIVE.put(sp.getUUID(), now + DURATION_TICKS);
        modifier(sp.getAttribute(Attributes.ARMOR), ARMOR_ID, ARMOR_BONUS);
        modifier(sp.getAttribute(Attributes.ARMOR_TOUGHNESS), TOUGHNESS_ID, TOUGHNESS_BONUS);
        sp.setRemainingFireTicks(Math.max(sp.getRemainingFireTicks(), 40));
        ServerLevel l = sp.serverLevel();
        l.sendParticles(ParticleTypes.FLAME, sp.getX(), sp.getY() + 1.0, sp.getZ(), 40, 0.5, 0.8, 0.5, 0.05);
        l.playSound(null, sp.getX(), sp.getY(), sp.getZ(), SoundEvents.BLAZE_SHOOT, SoundSource.PLAYERS, 1f, 0.7f);
        say(sp, Component.translatable("comamigos_balance.ignition.start"), ChatFormatting.GOLD);
    }

    private static void finish(ServerPlayer sp, String msg) {
        AttributeInstance a = sp.getAttribute(Attributes.ARMOR);
        if (a != null) a.removeModifier(ARMOR_ID);
        AttributeInstance t = sp.getAttribute(Attributes.ARMOR_TOUGHNESS);
        if (t != null) t.removeModifier(TOUGHNESS_ID);
        sp.clearFire();
        if (msg != null) say(sp, Component.translatable(msg), ChatFormatting.GRAY);
    }

    private static void tick(ServerPlayer sp, long left) {
        if (left % 20 == 0 && !sp.isCreative()) {
            if (sp.getFoodData().getFoodLevel() <= MIN_FOOD) {     // nothing left to burn: the ember goes out
                stop(sp, "comamigos_balance.ignition.starved");
                return;
            }
            sp.causeFoodExhaustion(BURN_PER_SECOND);
        }
        sp.setRemainingFireTicks(Math.max(sp.getRemainingFireTicks(), 40));   // keep burning to the end
        ServerLevel l = sp.serverLevel();
        if (left % 20 == 0) aura(sp, l);
        if (left % 4 == 0) l.sendParticles(ParticleTypes.FLAME, sp.getX(), sp.getY() + 1.0, sp.getZ(), 4, 0.4, 0.7, 0.4, 0.01);
        if (OriginsCompat.hasPower(sp, THAW_POWER)) thaw(sp, l);
    }

    /** Embers: monsters and whoever is hunting him, never players or pets. */
    private static void aura(ServerPlayer sp, ServerLevel l) {
        double r2 = AURA_RADIUS * AURA_RADIUS;
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(AURA_RADIUS))) {
            if (e == sp || !e.isAlive() || e instanceof Player || e.distanceToSqr(sp) > r2) continue;
            if (e instanceof OwnableEntity o && o.getOwnerUUID() != null) continue;
            boolean hostile = e instanceof Enemy || (e instanceof Mob m && m.getTarget() == sp);
            if (!hostile) continue;
            e.igniteForSeconds(AURA_BURN_SECONDS);
            e.hurt(fire(sp), AURA_DAMAGE);
            l.sendParticles(ParticleTypes.FLAME, e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 5, 0.2, 0.3, 0.2, 0.01);
        }
    }

    /** Ápice: snow -> air, ice -> water (air in ultra-warm dimensions), a few random spots of the sphere per tick. */
    private static void thaw(ServerPlayer sp, ServerLevel l) {
        if (!sp.mayBuild()) return;
        RandomSource rnd = sp.getRandom();
        BlockPos c = sp.blockPosition();
        int r = (int) Math.ceil(AURA_RADIUS);
        for (int i = 0; i < THAW_SAMPLES; i++) {
            BlockPos pos = c.offset(rnd.nextInt(2 * r + 1) - r, rnd.nextInt(2 * r + 1) - r, rnd.nextInt(2 * r + 1) - r);
            if (pos.distSqr(c) > AURA_RADIUS * AURA_RADIUS) continue;
            BlockState st = l.getBlockState(pos);
            boolean snow = st.is(BlockTags.SNOW) || st.is(Blocks.SNOW) || st.is(Blocks.SNOW_BLOCK) || st.is(Blocks.POWDER_SNOW) || st.is(C_SNOW);
            boolean ice = !snow && (st.is(BlockTags.ICE) || st.is(C_ICE));
            if (!snow && !ice) continue;
            if (!l.mayInteract(sp, pos) || !sp.mayUseItemAt(pos, Direction.UP, ItemStack.EMPTY)) continue;
            if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(l, pos, st, sp)).isCanceled()) continue;   // claims/protection
            boolean hot = l.dimensionType().ultraWarm();
            l.setBlockAndUpdate(pos, ice && !hot ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState());
            l.sendParticles(ParticleTypes.CLOUD, pos.getX() + 0.5, pos.getY() + 0.6, pos.getZ() + 0.5, 3, 0.3, 0.2, 0.3, 0.01);
            if (hot || rnd.nextInt(4) == 0) {
                l.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.4f, 1.4f + rnd.nextFloat() * 0.4f);
            }
        }
    }

    private static DamageSource fire(ServerPlayer sp) {
        return new DamageSource(sp.level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DamageTypes.IN_FIRE), sp);
    }

    private static void modifier(AttributeInstance a, ResourceLocation id, double amount) {
        if (a != null && !a.hasModifier(id)) a.addTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_VALUE));
    }

    private static void say(ServerPlayer sp, Component c, ChatFormatting color) {
        sp.displayClientMessage(c.copy().withStyle(color), true);
    }
}
