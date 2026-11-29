package dev.porting.balance.tier;

import dev.porting.balance.BalanceConfig;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;

/** "Which tier does this item need" + the shared refusal message. */
public final class TierLocks {
    private TierLocks() {}

    private static final Map<UUID, Long> LAST_MSG = new ConcurrentHashMap<>();

    /** Tier needed to use the stack (1 = always usable). Tags are synced to clients, so this also works client side. */
    public static int required(ItemStack stack) {
        if (stack.isEmpty()) return 1;
        for (int t = TierData.MAX; t >= 2; t--) {
            if (stack.is(Tiers.GEAR[t])) return t;
        }
        CustomData cd = stack.get(DataComponents.CUSTOM_DATA);
        if (cd != null && !cd.isEmpty()) {
            CompoundTag tag = cd.copyTag();
            for (String rule : BalanceConfig.customDataTiers()) {
                int eq = rule.lastIndexOf('=');
                if (eq <= 0) continue;
                if (tag.contains(rule.substring(0, eq).trim())) {
                    try { return Integer.parseInt(rule.substring(eq + 1).trim()); } catch (NumberFormatException ignored) { }
                }
            }
        }
        return 1;
    }

    /** True if the player may NOT use the stack now (server side; creative players are never blocked). */
    public static boolean locked(Player player, ItemStack stack) {
        if (!(player instanceof ServerPlayer sp) || sp.isCreative() || sp.isSpectator()) return false;
        int need = required(stack);
        return need > 1 && need > Tiers.current(sp.server);
    }

    public static void refuse(Player player, ItemStack stack) {
        long now = player.level().getGameTime();
        Long last = LAST_MSG.get(player.getUUID());
        if (last != null && now - last < 30) return;
        LAST_MSG.put(player.getUUID(), now);
        Msg.chat(player, Component.translatableWithFallback("comamigos_balance.lock.item",
                "%s exige o %s", stack.getHoverName(), Tiers.name(required(stack))).withStyle(ChatFormatting.RED));
    }

    private static final Map<UUID, Integer> LAST_GAP = new ConcurrentHashMap<>();
    private static final EquipmentSlot[] ARMOR_SLOTS = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    /** Fraction of armor/toughness kept by gear that is {@code gap} tiers above the server tier. */
    public static double armorKept(int gap) {
        return gap <= 0 ? 1.0 : Math.max(0.0, 1.0 - gap * BalanceConfig.armorPenaltyPerTier());
    }

    /** Fraction of attack damage kept by a weapon that is {@code gap} tiers above the server tier. */
    public static double damageKept(int gap) {
        return gap <= 0 ? 1.0 : Math.max(0.0, 1.0 - gap * BalanceConfig.weaponPenaltyPerTier());
    }

    /**
     * The item attributes themselves are scaled (ItemAttributeModifierEvent, see TierEvents), so the tooltip shows the
     * real values. Here only the Slowness for armor above the tier is applied, from the biggest gap. Once a second.
     */
    public static void applyArmorPenalty(ServerPlayer player) {
        int current = Tiers.current(player.server);
        int maxGap = 0;
        if (!player.isCreative() && !player.isSpectator()) {
            for (EquipmentSlot slot : ARMOR_SLOTS) {
                ItemStack s = player.getItemBySlot(slot);
                if (!s.isEmpty()) maxGap = Math.max(maxGap, required(s) - current);
            }
        }
        int slow = Math.min(5, Math.max(0, maxGap) * BalanceConfig.slownessPerTier());
        if (slow > 0) {
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, slow - 1, true, false, true));
        }
        Integer last = LAST_GAP.put(player.getUUID(), maxGap);
        if (maxGap > 0 && (last == null || last != maxGap)) {
            int pct = (int) Math.round((1.0 - armorKept(maxGap)) * 100);
            Msg.chat(player, Component.translatableWithFallback("comamigos_balance.lock.armor",
                    "Armadura acima do seu tier (+%s): até -%s%% de proteção e Lentidão %s",
                    maxGap, pct, Tiers.ROMAN[Math.max(1, slow)]).withStyle(ChatFormatting.GOLD));
        }
    }

    /** How many tiers the item is above the server tier (0 = fine; creative/spectator/client always 0). */
    public static int gap(Player player, ItemStack stack) {
        if (!(player instanceof ServerPlayer sp) || sp.isCreative() || sp.isSpectator() || stack.isEmpty()) return 0;
        return Math.max(0, required(stack) - Tiers.current(sp.server));
    }

    /** Gap usable on both sides (client uses the synced tier); creative/spectator = 0. */
    public static int gapAnySide(Player player, ItemStack stack) {
        if (player.isCreative() || player.isSpectator() || stack.isEmpty()) return 0;
        return Math.max(0, required(stack) - TierSync.known());
    }

    /** Pickaxes, axes, shovels, hoes and multi-tools (anything that can dig with a tool ability). */
    public static boolean isTool(ItemStack stack) {
        if (stack.isEmpty()) return false;
        return stack.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.PICKAXE_DIG)
                || stack.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.AXE_DIG)
                || stack.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.SHOVEL_DIG)
                || stack.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.HOE_DIG);
    }

    /** Bows, crossbows and tridents (vanilla classes and modded subclasses): their projectiles remember the weapon. */
    public static boolean isRanged(ItemStack stack) {
        if (stack.isEmpty()) return false;
        return stack.getItem() instanceof net.minecraft.world.item.ProjectileWeaponItem
                || stack.getItem() instanceof net.minecraft.world.item.TridentItem;
    }

    /** Chance that an arrow shot with a bow above the tier shatters when it hits a block (30% per tier, max 90%). */
    public static double arrowBreakChance(int gap) {
        return Math.min(0.9, 0.3 * Math.max(0, gap));
    }

    /** Fraction of the draw/charge ticks that are lost (gap I 20%, II 40%, III+ 60%). */
    public static double drawPenalty(int gap) {
        return Math.min(0.6, 0.2 * Math.max(0, gap));
    }

    /** Inexperience level for a tool gap (capped at IV = -80% mining speed, so the tool is never fully useless). */
    public static int inexperienceLevel(int gap) {
        return Math.min(4, Math.max(0, gap));
    }

    /** Has attack damage when held in the main hand (swords, axes, maces, modded melee weapons). */
    public static boolean isMeleeWeapon(ItemStack stack) {
        if (stack.isEmpty()) return false;
        double[] dmg = {0};
        // read as if awake: a weapon far above the tier has its damage cut to nothing, and it is still a weapon
        boolean was = TierEvents.RAW_VALUES.get();
        TierEvents.RAW_VALUES.set(true);
        try {
            stack.forEachModifier(EquipmentSlot.MAINHAND, (attr, mod) -> {
                if (attr.is(Attributes.ATTACK_DAMAGE) && mod.operation() == AttributeModifier.Operation.ADD_VALUE) dmg[0] += mod.amount();
            });
        } finally {
            TierEvents.RAW_VALUES.set(was);
        }
        return dmg[0] > 0;
    }

    /** Durability damage multiplier for gear above the tier: base^gap (2 -> x2, x4, x8...). */
    public static int durabilityMultiplier(ServerPlayer player, ItemStack stack) {
        int g = gap(player, stack);
        if (g <= 0) return 1;
        return (int) Math.min(64, Math.round(Math.pow(BalanceConfig.durabilityBase(), g)));
    }

    private static final Map<UUID, Integer> LAST_HELD_GAP = new ConcurrentHashMap<>();

    /**
     * "Arma Pesada" only while a melee weapon above the tier is in the main hand (short effect, refreshed). It is our
     * own effect, so origins/classes immune to Weakness (e.g. the Warrior's Iron Will) do not cancel it.
     */
    public static void applyHeldPenalty(ServerPlayer player) {
        ItemStack held = player.getMainHandItem();
        if (isRanged(held)) {
            int rg = gap(player, held);
            int lvl = Math.min(5, rg);
            if (lvl > 0) player.addEffect(new MobEffectInstance(ModItems.SHAKY_AIM, 25, lvl - 1, false, false, true));
            Integer lastR = LAST_HELD_GAP.put(player.getUUID(), 100 + rg);
            if (rg > 0 && (lastR == null || lastR != 100 + rg)) {
                Msg.chat(player, Component.translatableWithFallback("comamigos_balance.lock.ranged",
                        "Arma de disparo acima do seu tier (+%s): Mira Trêmula %s, -%s%% de dano, recarga lenta e desgaste x%s",
                        rg, Tiers.ROMAN[Math.max(1, lvl)], Math.round((1 - damageKept(rg)) * 100), durabilityMultiplier(player, held))
                        .withStyle(ChatFormatting.GOLD));
            }
            return;
        }
        if (isTool(held)) {
            int tg = gap(player, held);
            int lvl = inexperienceLevel(tg);
            if (lvl > 0) player.addEffect(new MobEffectInstance(ModItems.INEXPERIENCE, 25, lvl - 1, false, false, true));
            Integer lastT = LAST_HELD_GAP.put(player.getUUID(), -tg);
            if (tg > 0 && (lastT == null || lastT != -tg)) {
                Msg.chat(player, Component.translatableWithFallback("comamigos_balance.lock.tool",
                        "Ferramenta acima do seu tier (+%s): Inexperiência %s, cansaço ao minerar e desgaste x%s",
                        tg, Tiers.ROMAN[lvl], durabilityMultiplier(player, held)).withStyle(ChatFormatting.GOLD));
            }
            return;
        }
        int g = isMeleeWeapon(held) ? gap(player, held) : 0;
        int weak = Math.min(5, g * BalanceConfig.weaknessPerTier());
        if (weak > 0) player.addEffect(new MobEffectInstance(ModItems.HEAVY_WEAPON, 25, weak - 1, false, false, true));
        Integer last = LAST_HELD_GAP.put(player.getUUID(), g);
        if (g > 0 && (last == null || last != g)) {
            int pct = (int) Math.round((1.0 - damageKept(g)) * 100);
            Msg.chat(player, Component.translatableWithFallback("comamigos_balance.lock.weapon",
                    "Arma acima do seu tier (+%s): -%s%% de dano, Arma Pesada %s e desgaste x%s",
                    g, pct, Tiers.ROMAN[Math.max(1, weak)], durabilityMultiplier(player, held)).withStyle(ChatFormatting.GOLD));
        }
    }

    /** Worn in an armor slot (helmet/chestplate/leggings/boots, including modded armor and elytra-like items). */
    public static boolean isArmor(net.minecraft.world.entity.LivingEntity entity, ItemStack stack) {
        if (stack.isEmpty()) return false;
        EquipmentSlot slot = entity.getEquipmentSlotForItem(stack);
        return slot.getType() == EquipmentSlot.Type.HUMANOID_ARMOR;
    }

    public static void giveOrDrop(ServerPlayer player, ItemStack stack) {
        if (!player.getInventory().add(stack)) player.drop(stack, false);
    }

    static boolean isServer(Level level) {
        return level != null && !level.isClientSide;
    }
}
