package dev.porting.balance.tier;

import io.redspace.ironsspellbooks.api.events.ModifySpellLevelEvent;
import io.redspace.ironsspellbooks.api.events.SpellDamageEvent;
import io.redspace.ironsspellbooks.api.events.SpellOnCastEvent;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import io.redspace.ironsspellbooks.api.spells.AbstractSpell;
import io.redspace.ironsspellbooks.api.spells.SpellRarity;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.neoforged.bus.api.IEventBus;

/**
 * Only loaded when Iron's Spells is installed. Spells above the group's tier are not blocked: they can be cast, but
 * the flame is too small for them. The gap g = (tier the rarity needs) - (current tier), 1..5, scales everything:
 *  - the spell acts at a lower level (shorter, weaker effects, smaller heals/shields): LEVEL_KEEP[g];
 *  - its damage is cut again: DAMAGE_KEEP[g] (combined with the level loss, a legendary at Tier I does almost nothing);
 *  - it costs more mana: MANA_MULT[g];
 *  - the caster gets a "headache" (nausea) of 4 + 4g seconds, stacking up to 40 s.
 */
public final class IssCompat {
    private IssCompat() {}

    /** Common I, Uncommon II, Rare III, Epic V, Legendary VI. */
    public static int tierFor(SpellRarity r) {
        return switch (r) {
            case COMMON -> 1;
            case UNCOMMON -> 2;
            case RARE -> 3;
            case EPIC -> 5;
            case LEGENDARY -> 6;
        };
    }

    //                                  g:  0     1      2      3      4      5
    static final float[] LEVEL_KEEP = {1f, 0.75f, 0.55f, 0.4f, 0.25f, 0.1f};
    static final float[] DAMAGE_KEEP = {1f, 0.8f, 0.6f, 0.4f, 0.25f, 0.1f};
    static final float[] MANA_MULT = {1f, 1.3f, 1.6f, 2f, 2.5f, 3f};
    static final int NAUSEA_CAP = 800;

    /** Damage multiplier of each caster's spells, from their last cast of that spell (projectiles land later). */
    private static final Map<String, Float> DAMAGE = new HashMap<>();

    static int gap(ServerPlayer sp, AbstractSpell spell, int level) {
        if (sp.isCreative() || spell == null || level < 1) return 0;
        return Math.max(0, Math.min(5, tierFor(spell.getRarity(level)) - Tiers.current(sp.server)));
    }

    public static void register(IEventBus bus) {
        // the spell acts at a lower level
        // arriving players (LoginGrace) cannot cast either
        bus.addListener(net.neoforged.bus.api.EventPriority.HIGHEST, io.redspace.ironsspellbooks.api.events.SpellPreCastEvent.class, e -> {
            if (LoginGrace.active(e.getEntity())) e.setCanceled(true);
        });
        bus.addListener(ModifySpellLevelEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            int g = gap(sp, e.getSpell(), e.getBaseLevel());
            if (g > 0) e.setLevel(Math.max(1, Math.min(e.getLevel(), Math.round(e.getLevel() * LEVEL_KEEP[g]))));
        });
        // mana, headache and the damage factor of this cast
        bus.addListener(SpellOnCastEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            AbstractSpell spell = SpellRegistry.getSpell(e.getSpellId());
            int g = gap(sp, spell, e.getOriginalSpellLevel());
            DAMAGE.put(sp.getUUID() + "|" + e.getSpellId(), DAMAGE_KEEP[g]);
            if (g == 0) return;
            e.setManaCost(Math.round(e.getManaCost() * MANA_MULT[g]));
            MobEffectInstance cur = sp.getEffect(MobEffects.CONFUSION);
            int dur = Math.min(NAUSEA_CAP, (cur == null ? 0 : cur.getDuration()) + 80 + 80 * g);
            sp.addEffect(new MobEffectInstance(MobEffects.CONFUSION, dur, 0, false, false, true));
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.lock.spell",
                    "Esta magia é grande demais para a sua chama: ela sai fraca, custa caro e a cabeça lateja.")
                    .withStyle(ChatFormatting.RED));
        });
        bus.addListener(SpellDamageEvent.class, e -> {
            var src = e.getSpellDamageSource();
            if (src == null || src.spell() == null || !(src.getEntity() instanceof ServerPlayer sp)) return;
            Float k = DAMAGE.get(sp.getUUID() + "|" + src.spell().getSpellId());
            if (k != null && k < 1f) e.setAmount(e.getAmount() * k);
        });
    }
}
