package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Curses left by eating Tier Hearts (heart N -> curse N). Stored in the player's persistent data, copied on death and
 * re-applied every second, so they survive death, milk and /effect clear. Only the Elixir Purificador removes them.
 */
public final class Curses {
    private Curses() {}

    static final String KEY = "heartforge_curses";

    /** heart tier -> curse effect. */
    public static final Map<Integer, DeferredHolder<MobEffect, HeartCurseEffect>> BY_TIER = new LinkedHashMap<>();

    static void register(DeferredRegister<MobEffect> effects) {
        BY_TIER.put(2, effects.register("curse_indigestion",
                () -> new HeartCurseEffect(HeartCurseEffect.Kind.INDIGESTION, 0x7FD65A)));
        BY_TIER.put(3, effects.register("curse_brass_heart",
                () -> (HeartCurseEffect) new HeartCurseEffect(HeartCurseEffect.Kind.BRASS_HEART, 0xC8A040)
                        .addAttributeModifier(Attributes.MAX_HEALTH, id("curse.brass_heart"), -2.0, AttributeModifier.Operation.ADD_VALUE)));
        BY_TIER.put(4, effects.register("curse_magma_fever",
                () -> new HeartCurseEffect(HeartCurseEffect.Kind.MAGMA_FEVER, 0xFF6A1F)));
        BY_TIER.put(5, effects.register("curse_withering_blood",
                () -> new HeartCurseEffect(HeartCurseEffect.Kind.WITHERING_BLOOD, 0x3A3A40)));
        BY_TIER.put(6, effects.register("curse_dragon_weight",
                () -> (HeartCurseEffect) new HeartCurseEffect(HeartCurseEffect.Kind.DRAGON_WEIGHT, 0xE0303A)
                        .addAttributeModifier(Attributes.MOVEMENT_SPEED, id("curse.dragon_weight"), -0.10, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL)
                        .addAttributeModifier(Attributes.JUMP_STRENGTH, id("curse.dragon_weight_jump"), -0.10, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL)));
        BY_TIER.put(7, effects.register("curse_drowned_lungs",
                () -> (HeartCurseEffect) new HeartCurseEffect(HeartCurseEffect.Kind.DROWNED_LUNGS, 0x2E7BB0)
                        .addAttributeModifier(Attributes.MAX_HEALTH, id("curse.drowned_lungs"), -2.0, AttributeModifier.Operation.ADD_VALUE)));
        BY_TIER.put(8, effects.register("curse_void_within",
                () -> (HeartCurseEffect) new HeartCurseEffect(HeartCurseEffect.Kind.VOID_WITHIN, 0x6A2A9A)
                        .addAttributeModifier(Attributes.MAX_HEALTH, id("curse.void_within"), -4.0, AttributeModifier.Operation.ADD_VALUE)));
    }

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, path);
    }

    static int mask(ServerPlayer p) {
        return p.getPersistentData().getInt(KEY);
    }

    /** Eating heart {@code tier}: this player carries its curse from now on. */
    public static void add(ServerPlayer p, int tier) {
        if (!BY_TIER.containsKey(tier)) return;
        p.getPersistentData().putInt(KEY, mask(p) | (1 << tier));
        apply(p);
        Msg.chat(p, Component.translatableWithFallback("comamigos_balance.curse.gained",
                "O coração pesa no seu corpo: %s", Component.translatable(BY_TIER.get(tier).get().getDescriptionId()))
                .withStyle(ChatFormatting.DARK_RED));
    }

    /** Elixir level L cures the curses of hearts II .. L+1. Returns how many were removed. */
    public static int cure(ServerPlayer p, int elixirLevel) {
        int m = mask(p), removed = 0;
        for (int t = 2; t <= elixirLevel + 1; t++) {
            if ((m & (1 << t)) != 0) {
                m &= ~(1 << t);
                p.removeEffect(BY_TIER.get(t));
                removed++;
            }
        }
        p.getPersistentData().putInt(KEY, m);
        return removed;
    }

    /** Makes sure every carried curse is active (after death, milk, /effect clear...). */
    static void apply(ServerPlayer p) {
        int m = mask(p);
        if (m == 0) return;
        for (var en : BY_TIER.entrySet()) {
            if ((m & (1 << en.getKey())) == 0) continue;
            Holder<MobEffect> h = en.getValue();
            if (!p.hasEffect(h)) p.addEffect(new MobEffectInstance(h, MobEffectInstance.INFINITE_DURATION, 0, false, false, true));
        }
    }

    static boolean has(net.minecraft.world.entity.LivingEntity e, int tier) {
        var h = BY_TIER.get(tier);
        return h != null && e.hasEffect(h);
    }

    public static void registerEvents(IEventBus bus) {
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && sp.tickCount % 20 == 3) apply(sp);
        });
        bus.addListener(PlayerEvent.Clone.class, e -> {
            int m = e.getOriginal().getPersistentData().getInt(KEY);
            if (m != 0) e.getEntity().getPersistentData().putInt(KEY, m);
        });
        // Febre de Magma: +50% fire damage
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (has(e.getEntity(), 4) && e.getSource().is(DamageTypeTags.IS_FIRE)) e.setAmount(e.getAmount() * 1.5f);
        });
        // Sangue Murcho: healing halved. Derretimento (Ar Escaldante VI): healing cut to 25%.
        bus.addListener(LivingHealEvent.class, e -> {
            if (has(e.getEntity(), 5)) e.setAmount(e.getAmount() * 0.5f);
            var heat = e.getEntity().getEffect(ModItems.NETHER_HEAT);
            if (heat != null && heat.getAmplifier() >= NetherHeatEffect.MELTDOWN) e.setAmount(e.getAmount() * 0.25f);
        });
    }
}
