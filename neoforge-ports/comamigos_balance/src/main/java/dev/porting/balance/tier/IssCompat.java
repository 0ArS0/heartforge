package dev.porting.balance.tier;

import io.redspace.ironsspellbooks.api.events.ModifySpellLevelEvent;
import io.redspace.ironsspellbooks.api.events.SpellPreCastEvent;
import io.redspace.ironsspellbooks.api.magic.MagicData;
import io.redspace.ironsspellbooks.api.magic.SpellSelectionManager;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import io.redspace.ironsspellbooks.api.spells.AbstractSpell;
import io.redspace.ironsspellbooks.api.spells.CastSource;
import io.redspace.ironsspellbooks.api.spells.IPresetSpellContainer;
import io.redspace.ironsspellbooks.api.spells.ISpellContainer;
import io.redspace.ironsspellbooks.api.spells.SpellRarity;
import io.redspace.ironsspellbooks.capabilities.magic.RecastInstance;
import io.redspace.ironsspellbooks.capabilities.magic.RecastResult;
import io.redspace.ironsspellbooks.item.Scroll;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import top.theillusivec4.curios.api.CuriosApi;

/**
 * Only loaded when Iron's Spells is installed. A spell above the group's era is not cast at all: no mana, no effect, no
 * cooldown, whatever the path (book, quick cast, staff, imbued piece, scroll). Until 2027-01 it was cast weaker, with
 * mana and nausea on top, and what it left behind (swords that follow, steeds, walls, buffs) was still worth the price.
 *  - the era comes from the rarity of the level WRITTEN on the book/scroll/piece ({@link #tierFor}), before affinity
 *    rings: a bonus level never takes a spell away from who could cast it;
 *  - a piece that is asleep does not lend the spells it holds;
 *  - the spell a unique piece is born with answers with the piece, at a level the era can bear (LEVEL_KEEP);
 *  - spells given by lineages and by commands are not touched;
 *  - summons and open recasts that were not cast by the rules above are dismissed.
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

    /** Level kept by the spell a unique, awake piece is born with, by eras above the group's: 0..5. */
    static final float[] LEVEL_KEEP = {1f, 0.75f, 0.55f, 0.4f, 0.25f, 0.1f};
    /** Spells this player was allowed to leave running: {spell id: level}. Saved, so it survives a relog. */
    private static final String ALLOWED = "heartforge_spells_allowed";

    /** The level written on the item, from the last getLevelFor of each player (every item path calls it just before). */
    private record Written(AbstractSpell spell, int base, int level, long time) {}
    private static final Map<UUID, Written> WRITTEN = new ConcurrentHashMap<>();

    private static boolean free(ServerPlayer sp) {
        return sp.isCreative() || sp.isSpectator();
    }

    static int gap(ServerPlayer sp, AbstractSpell spell, int level) {
        if (free(sp) || spell == null || level < 1) return 0;
        return Math.max(0, Math.min(5, tierFor(spell.getRarity(level)) - Tiers.current(sp.server)));
    }

    /** The worn or held piece that offers this spell, or EMPTY (lineage powers, commands). */
    private static ItemStack pieceWith(ServerPlayer sp, AbstractSpell spell) {
        for (var option : new SpellSelectionManager(sp).getAllSpells()) {
            if (option.spellData.getSpell() != spell) continue;
            for (EquipmentSlot s : EquipmentSlot.values()) {
                if (s.getName().equals(option.slot)) return sp.getItemBySlot(s);
            }
            return CuriosApi.getCuriosInventory(sp).flatMap(inv -> inv.findFirstCurio(st -> ISpellContainer.isSpellContainer(st)
                    && ISpellContainer.get(st).getIndexForSpell(spell) >= 0)).map(r -> r.stack()).orElse(ItemStack.EMPTY);
        }
        return ItemStack.EMPTY;
    }

    /** True if the piece is awake and was born with this spell (not written on it later at an anvil). */
    private static boolean bornWith(ServerPlayer sp, ItemStack piece, AbstractSpell spell) {
        if (piece.isEmpty() || TierLocks.locked(sp, piece) || !(piece.getItem() instanceof IPresetSpellContainer preset)) return false;
        ItemStack fresh = new ItemStack(piece.getItem());
        preset.initializeSpellContainer(fresh);
        return ISpellContainer.isSpellContainer(fresh) && ISpellContainer.get(fresh).getIndexForSpell(spell) >= 0;
    }

    /** May this cast start? Tells the player why not. */
    private static boolean allowed(ServerPlayer sp, AbstractSpell spell, int level, CastSource source) {
        if (free(sp) || source == CastSource.NONE || source == CastSource.COMMAND || source == CastSource.MOB) return true;
        Written w = WRITTEN.get(sp.getUUID());
        int base = w != null && w.spell == spell && w.level == level && w.time == sp.level().getGameTime() ? w.base : level;
        ItemStack piece = source == CastSource.SCROLL ? ItemStack.EMPTY : pieceWith(sp, spell);
        if (TierLocks.locked(sp, piece)) {
            TierLocks.refuse(sp, piece);
            return false;
        }
        if (gap(sp, spell, base) > 0 && !bornWith(sp, piece, spell)) {
            Msg.screen(sp, Component.translatable("comamigos_balance.lock.spell",
                    Tiers.ROMAN[tierFor(spell.getRarity(base))]).withStyle(ChatFormatting.RED));
            return false;
        }
        // a running recast keeps the entry of the cast that opened it
        CompoundTag ok = sp.getPersistentData().getCompound(ALLOWED);
        ok.putInt(spell.getSpellId(), level);
        sp.getPersistentData().put(ALLOWED, ok);
        return true;
    }

    /** Once a second: summons and open recasts above the era that were not cast by the rules (old ones, creative) end. */
    private static void dismiss(ServerPlayer sp) {
        var recasts = MagicData.getPlayerMagicData(sp).getPlayerRecasts();
        if (free(sp) || !recasts.hasRecastsActive()) return;
        CompoundTag ok = sp.getPersistentData().getCompound(ALLOWED);
        for (RecastInstance r : recasts.getActiveRecasts()) {
            if (r.getCastSource() == CastSource.COMMAND || r.getCastSource() == CastSource.NONE) continue;
            AbstractSpell spell = SpellRegistry.getSpell(r.getSpellId());
            if (gap(sp, spell, r.getSpellLevel()) == 0 || ok.getInt(r.getSpellId()) >= r.getSpellLevel()) continue;
            recasts.removeRecast(r, RecastResult.USER_CANCEL);
            Msg.screen(sp, Component.translatable("comamigos_balance.lock.spell_dismissed").withStyle(ChatFormatting.RED));
        }
    }

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.HIGHEST, SpellPreCastEvent.class, e -> {
            if (LoginGrace.active(e.getEntity())) {   // arriving players cannot cast either
                e.setCanceled(true);
                return;
            }
            if (e.getEntity() instanceof ServerPlayer sp
                    && !allowed(sp, SpellRegistry.getSpell(e.getSpellId()), e.getSpellLevel(), e.getCastSource())) e.setCanceled(true);
        });
        bus.addListener(EventPriority.LOWEST, ModifySpellLevelEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            int g = gap(sp, e.getSpell(), e.getBaseLevel());
            if (g > 0 && bornWith(sp, pieceWith(sp, e.getSpell()), e.getSpell()))
                e.setLevel(Math.max(1, Math.min(e.getLevel(), Math.round(e.getLevel() * LEVEL_KEEP[g]))));
            WRITTEN.put(sp.getUUID(), new Written(e.getSpell(), e.getBaseLevel(), e.getLevel(), sp.level().getGameTime()));
        });
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && sp.tickCount % 20 == 10) dismiss(sp);
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> WRITTEN.remove(e.getEntity().getUUID()));
        // a scroll says on itself that it will not answer yet
        bus.addListener(ItemTooltipEvent.class, e -> {
            Player p = e.getEntity();
            if (p == null || !(e.getItemStack().getItem() instanceof Scroll) || !ISpellContainer.isSpellContainer(e.getItemStack())) return;
            var data = ISpellContainer.get(e.getItemStack()).getSpellAtIndex(0);
            if (data.getSpell() == null || data.getLevel() < 1) return;
            int need = tierFor(data.getSpell().getRarity(data.getLevel()));
            if (need > TierSync.known()) e.getToolTip().add(Component.translatable("comamigos_balance.lock.spell_tooltip", Tiers.ROMAN[need])
                    .withStyle(ChatFormatting.DARK_PURPLE, ChatFormatting.ITALIC));
        });
        bus.addListener(RegisterCommandsEvent.class, e -> e.getDispatcher().register(Commands.literal("heartforge")
                .then(Commands.literal("auditspells").requires(s -> s.hasPermission(4)).executes(c -> audit(c.getSource())))));
    }

    /** spell_audit.csv: every registered spell, its cast type and the era of each level (feeds docs/BALANCEAMENTO.md). */
    private static int audit(net.minecraft.commands.CommandSourceStack src) {
        List<String> rows = new ArrayList<>();
        for (AbstractSpell s : SpellRegistry.REGISTRY) {
            if (s == SpellRegistry.none()) continue;
            StringBuilder eras = new StringBuilder();
            for (int l = 1; l <= s.getMaxLevel(); l++) eras.append(l > 1 ? "," : "").append(tierFor(s.getRarity(l)));
            rows.add(String.join(";", s.getSpellId(), s.getSchoolType().getId().getPath(), s.getCastType().name(),
                    String.valueOf(s.isEnabled()), eras, Component.translatable(s.getComponentId()).getString()));
        }
        java.util.Collections.sort(rows);
        try {
            Files.write(Path.of("spell_audit.csv"), rows);
        } catch (java.io.IOException ex) {
            src.sendFailure(Component.literal(ex.toString()));
            return 0;
        }
        src.sendSuccess(() -> Component.literal("audited spells " + rows.size()), true);
        return rows.size();
    }
}
