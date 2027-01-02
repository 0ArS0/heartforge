package dev.porting.balance.tier;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.AddReloadListenerEvent;
import net.neoforged.neoforge.event.entity.EntityLeaveLevelEvent;
import net.neoforged.neoforge.event.entity.EntityTravelToDimensionEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** Equipment locks, dimension gates, boss hearts and advancement sync. */
public final class TierEvents {
    private TierEvents() {}

    public static final int NETHER_TIER = 4, END_TIER = 7;

    private static void endRefused(ServerPlayer sp) {
        Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.lock.dimension",
                "Esta terra só se abre no %s", Tiers.name(END_TIER)).withStyle(ChatFormatting.DARK_PURPLE));
    }

    /** Heat needed per level of "Ar Escaldante" (I..V). */
    public static final int HEAT_PER_LEVEL = 60;
    private static final String HEAT_KEY = "heartforge_nether_heat";

    /**
     * In the Nether below tier IV the body builds up heat every second (x1 at tier III, x2 at II, x3 at I). Every
     * HEAT_PER_LEVEL heat the "Ar Escaldante" level rises (I..V). Fire resistance protects at I-II, halves at III and
     * is useless from IV on; at V the player catches fire. Outside the Nether the heat cools 3/s.
     */
    private static void netherHeat(ServerPlayer sp) {
        var effect = ModItems.NETHER_HEAT;
        var data = sp.getPersistentData();
        int heat = data.getInt(HEAT_KEY);
        int tier = Tiers.current(sp.server);
        boolean exposed = sp.level().dimension() == Level.NETHER && !sp.isCreative() && !sp.isSpectator() && tier < NETHER_TIER;
        if (!exposed) {
            if (sp.hasEffect(effect)) sp.removeEffect(effect);
            if (tier >= NETHER_TIER) heat = 0;
            else heat = Math.max(0, heat - 3);
            data.putInt(HEAT_KEY, heat);
            return;
        }
        int gap = NETHER_TIER - tier;
        int max = HEAT_PER_LEVEL * 6;
        int before = levelFor(heat);
        heat = Math.min(max, heat + gap);
        data.putInt(HEAT_KEY, heat);
        int level = levelFor(heat);
        sp.addEffect(new MobEffectInstance(effect, 60, level - 1, false, true, true));
        if (level >= 5) sp.igniteForSeconds(2);
        if (level > before) {
            // narrated, one line per stage of the heat; fire-immune races get their own lines until the meltdown
            boolean immune = FireImmunity.raceImmune(sp);
            ChatFormatting color = level >= 6 ? ChatFormatting.DARK_RED : level >= 4 ? ChatFormatting.RED : ChatFormatting.GOLD;
            Component msg;
            if (level >= 6) {
                msg = immune
                        ? Component.translatable("comamigos_balance.nether_heat.6_race", FireImmunity.protector(sp))
                        : Component.translatable("comamigos_balance.nether_heat.6");
            } else if (level == 1) {
                msg = Component.translatable(immune ? "comamigos_balance.nether_heat.1_race" : "comamigos_balance.nether_heat.1",
                        Tiers.name(NETHER_TIER));
            } else {
                msg = immune
                        ? Component.translatable("comamigos_balance.nether_heat." + level + "_race", FireImmunity.protector(sp))
                        : Component.translatable("comamigos_balance.nether_heat." + level);
            }
            Msg.chat(sp, msg.copy().withStyle(level >= 6 ? new ChatFormatting[] {color, ChatFormatting.BOLD} : new ChatFormatting[] {color}));
        }
    }

    /** The piece does not answer this player. Ranged weapons are also refused on the client, so the string never moves. */
    private static boolean asleepInHand(Player p, ItemStack stack) {
        return p.level().isClientSide() ? TierLocks.isRanged(stack) && TierLocks.gapAnySide(p, stack) > 0 : TierLocks.locked(p, stack);
    }

    /** 0 heat = no effect; otherwise level 1..6 (VI = Derretimento). */
    public static int levelFor(int heat) {
        return heat <= 0 ? 0 : Math.min(6, heat / HEAT_PER_LEVEL + 1);
    }

    public static void register(IEventBus bus) {
        bus.addListener(AddReloadListenerEvent.class, e -> e.addListener(new BossHearts()));
        bus.addListener(AddReloadListenerEvent.class, e -> e.addListener(new BossCompass()));

        // --- melee weapons above the tier may be used with less damage; other locked items can't hit at all ---
        bus.addListener(AttackEntityEvent.class, e -> {
            ItemStack w = e.getEntity().getMainHandItem();
            if (TierLocks.locked(e.getEntity(), w) && !TierLocks.isMeleeWeapon(w)) {
                e.setCanceled(true);
                TierLocks.refuse(e.getEntity(), w);
            }
        });
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (!(e.getSource().getEntity() instanceof Player p)) return;
            Entity direct = e.getSource().getDirectEntity();
            ItemStack w = e.getSource().getWeaponItem();
            if (direct instanceof net.minecraft.world.entity.projectile.Projectile) {
                // shot/thrown by a weapon that is asleep (fired on a path the locks below do not see): no damage
                if (w != null && TierLocks.locked(p, w)) e.setCanceled(true);
                return;
            }
            // melee: only fall back to the held item for direct hits (not spells or other indirect damage)
            if ((w == null || w.isEmpty()) && direct == p) w = p.getMainHandItem();
            if (w == null || w.isEmpty()) return;
            int gap = TierLocks.gap(p, w);
            if (gap <= 0) return;
            if (!TierLocks.isMeleeWeapon(w)) {
                e.setCanceled(true);
                TierLocks.refuse(p, w);
            }
            // melee weapons: the damage cut is already in the item's attack damage attribute (ItemAttributeModifierEvent)
        });

        // --- bows/crossbows/guns/tridents above the tier do not shoot at all. The refusal is at the right click below; these
        // are the last doors, for a shot that comes from anywhere else (the weapon that fired it is what counts) ---
        bus.addListener(EventPriority.HIGHEST, net.neoforged.neoforge.event.entity.player.ArrowNockEvent.class, e -> {
            if (asleepInHand(e.getEntity(), e.getBow())) e.setAction(net.minecraft.world.InteractionResultHolder.fail(e.getBow()));
        });
        bus.addListener(EventPriority.HIGHEST, net.neoforged.neoforge.event.entity.player.ArrowLooseEvent.class, e -> {
            if (asleepInHand(e.getEntity(), e.getBow())) e.setCanceled(true);
        });
        bus.addListener(EventPriority.HIGHEST, net.neoforged.neoforge.event.entity.EntityJoinLevelEvent.class, e -> {
            if (e.getLevel().isClientSide() || e.loadedFromDisk()) return;
            // (a thrown trident is the item itself: it is let out, and hits for nothing, so that it is not lost)
            if (!(e.getEntity() instanceof net.minecraft.world.entity.projectile.AbstractArrow arrow)
                    || arrow instanceof net.minecraft.world.entity.projectile.ThrownTrident) return;
            if (!(arrow.getOwner() instanceof ServerPlayer sp)) return;
            ItemStack w = arrow.getWeaponItem();
            if (w != null && TierLocks.isRanged(w) && TierLocks.locked(sp, w)) e.setCanceled(true);
        });

        // --- right click / charge (bows, crossbows, tridents, staffs, shields, spellbooks...) ---
        // First of all listeners: Iron's Spells casts from this same event. On the client too, so nothing is even drawn.
        bus.addListener(EventPriority.HIGHEST, PlayerInteractEvent.RightClickItem.class, e -> {
            // armor may be equipped (it gets a protection penalty + slowness instead of being blocked)
            if (TierLocks.isArmor(e.getEntity(), e.getItemStack())) return;
            if (asleepInHand(e.getEntity(), e.getItemStack())) {
                e.setCanceled(true);
                e.setCancellationResult(InteractionResult.FAIL);
                TierLocks.refuse(e.getEntity(), e.getItemStack());
            }
        });
        bus.addListener(PlayerInteractEvent.RightClickBlock.class, e -> {
            if (asleepInHand(e.getEntity(), e.getItemStack())) e.setUseItem(TriState.FALSE);
        });
        bus.addListener(PlayerInteractEvent.EntityInteract.class, e -> {
            if (TierLocks.locked(e.getEntity(), e.getItemStack())) {
                e.setCanceled(true);
                e.setCancellationResult(InteractionResult.FAIL);
            }
        });
        bus.addListener(EventPriority.HIGHEST, LivingEntityUseItemEvent.Start.class, e -> {
            if (e.getEntity() instanceof Player p && asleepInHand(p, e.getItem())) {
                e.setCanceled(true);
                TierLocks.refuse(p, e.getItem());
            }
        });

        // --- armor above the tier: protection penalty + slowness, once a second ---
        bus.addListener(PlayerTickEvent.Post.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            if (sp.tickCount % 20 == 0) TierLocks.applyArmorPenalty(sp);
            if (sp.tickCount % 10 == 5) TierLocks.applyHeldPenalty(sp);
            if (sp.tickCount % 20 == 15) netherHeat(sp);
            if (sp.isFallFlying()) clumsyWings(sp);
        });

        // --- End gate (the Nether is open, but scorching below tier IV) ---
        bus.addListener(EntityTravelToDimensionEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || sp.isCreative() || sp.isSpectator()) return;
            if (e.getDimension() == Level.END && Tiers.current(sp.server) < END_TIER) {
                e.setCanceled(true);
                endRefused(sp);
            }
        });
        // fallback: whatever path got the player into the End too early, send them back
        bus.addListener(PlayerEvent.PlayerChangedDimensionEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || sp.isCreative() || sp.isSpectator()) return;
            if (e.getTo() == Level.END && Tiers.current(sp.server) < END_TIER) {
                ServerLevel ow = sp.server.overworld();
                BlockPos pos = sp.getRespawnPosition() != null && sp.getRespawnDimension() == Level.OVERWORLD
                        ? sp.getRespawnPosition() : ow.getSharedSpawnPos();
                sp.teleportTo(ow, pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5, sp.getYRot(), sp.getXRot());
                endRefused(sp);
            }
        });

        // --- boss hearts / victory ---
        bus.addListener(EventPriority.LOWEST, false, LivingDeathEvent.class, e -> {
            if (!e.isCanceled()) BossHearts.onBossDeath(e.getEntity(), e.getSource().getEntity());
        });
        bus.addListener(EntityLeaveLevelEvent.class, e -> {
            Entity ent = e.getEntity();
            if (ent instanceof LivingEntity le && !e.getLevel().isClientSide()
                    && ent.getRemovalReason() == Entity.RemovalReason.KILLED) {
                BossHearts.onBossDeath(le, le.getKillCredit());
            }
        });

        // --- advancements + tier sync for players who join ---
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) {
                TierData data = TierData.get(sp.server);
                TierSync.send(sp, data.tier());
                Tiers.grantAdvancements(sp, data);
                Welcome.onLogin(sp, data.tier());
            }
        });
        bus.addListener(net.neoforged.neoforge.event.server.ServerStartedEvent.class, e -> TierData.get(e.getServer()));
        bus.addListener(net.neoforged.neoforge.event.server.ServerStoppedEvent.class, e -> {
            TierSync.serverTier = TierData.MIN;
            TierSync.clientTier = TierData.MIN;
        });

        // --- natural spawn filter for faction mobs (Vampirism / Werewolves are far too common otherwise) ---
        SpawnBalance.register(bus);

        // --- tools above the tier: can't harvest the hardest blocks, and mining tires you out ---
        bus.addListener(PlayerEvent.HarvestCheck.class, e -> {
            if (!e.canHarvest()) return;
            Player p = e.getEntity();
            ItemStack tool = p.getMainHandItem();
            if (!TierLocks.isTool(tool)) return;
            int gap = TierLocks.gapAnySide(p, tool);
            if (gap <= 0) return;
            var st = e.getTargetBlock();
            boolean tooHard = st.is(net.minecraft.tags.BlockTags.NEEDS_DIAMOND_TOOL)
                    || (gap >= 2 && st.is(net.minecraft.tags.BlockTags.NEEDS_IRON_TOOL))
                    || (gap >= 3 && st.is(net.minecraft.tags.BlockTags.NEEDS_STONE_TOOL));
            if (tooHard) {
                e.setCanHarvest(false);
                if (p instanceof ServerPlayer sp) Msg.chat(sp, Component.translatableWithFallback(
                        "comamigos_balance.lock.harvest", "Você ainda não domina esta ferramenta para este bloco")
                        .withStyle(ChatFormatting.RED));
            }
        });
        bus.addListener(net.neoforged.neoforge.event.level.BlockEvent.BreakEvent.class, e -> {
            if (!(e.getPlayer() instanceof ServerPlayer sp)) return;
            ItemStack tool = sp.getMainHandItem();
            if (!TierLocks.isTool(tool)) return;
            int gap = TierLocks.gap(sp, tool);
            if (gap > 0) sp.causeFoodExhaustion(0.4f * gap);
        });

        // --- the item attributes themselves: armor/toughness/attack damage scaled by the tier gap ---
        bus.addListener(net.neoforged.neoforge.event.ItemAttributeModifierEvent.class, e -> {
            ItemStack stack = e.getItemStack();
            int need = TierLocks.required(stack);
            if (need <= 1) return;
            int gap = need - TierSync.known();
            if (gap <= 0 || RAW_VALUES.get()) return;
            double armorKept = TierLocks.armorKept(gap), dmgKept = TierLocks.damageKept(gap);
            for (var entry : java.util.List.copyOf(e.getModifiers())) {
                var mod = entry.modifier();
                if (mod.operation() != net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_VALUE) continue;
                double kept;
                if (entry.attribute().is(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR)
                        || entry.attribute().is(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR_TOUGHNESS)) kept = armorKept;
                else if (entry.attribute().is(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE)) kept = dmgKept;
                else continue;
                e.replaceModifier(entry.attribute(), new net.minecraft.world.entity.ai.attributes.AttributeModifier(
                        mod.id(), mod.amount() * kept, mod.operation()), entry.slot());
            }
        });

        // a staff asleep in the hand lends no spell power, mana or cooldown to the caster (last, after the upgrades are added)
        bus.addListener(EventPriority.LOWEST, net.neoforged.neoforge.event.ItemAttributeModifierEvent.class, e -> {
            if (RAW_VALUES.get() || TierLocks.required(e.getItemStack()) <= TierSync.known()) return;
            for (var entry : java.util.List.copyOf(e.getModifiers())) {
                if (entry.modifier().amount() > 0 && handOnly(entry.slot())
                        && entry.attribute().unwrapKey().filter(k -> k.location().getNamespace().equals("irons_spellbooks")).isPresent())
                    e.removeModifier(entry.attribute(), entry.modifier().id());
            }
        });

        // --- tooltip: which tier the item belongs to and, if above the group's tier, what is being applied ---
        bus.addListener(ItemTooltipEvent.class, e -> {
            ItemStack stack = e.getItemStack();
            int need = TierLocks.required(stack);
            if (need <= 1) return;
            int gap = need - TierSync.known();
            if (gap <= 0) {
                e.getToolTip().add(Tiers.name(need));
                return;
            }
            boolean armor = e.getEntity() != null && TierLocks.isArmor(e.getEntity(), stack);
            boolean ranged = !armor && TierLocks.isRanged(stack);
            boolean tool = !armor && !ranged && TierLocks.isTool(stack);
            boolean melee = !armor && !tool && !ranged && TierLocks.isMeleeWeapon(stack);
            // A mystery, not a spec sheet: no tier names, numbers or "group"; the deeper the gap, the darker the line.
            String far = gap >= 3 ? "3" : String.valueOf(gap);
            String[] farText = {"", "Um poder quase ao seu alcance... mas ainda não te reconhece.",
                    "Esta peça guarda uma força que você ainda não despertou.",
                    "Um eco de eras distantes. Seu toque mal arranha o que ela guarda."};
            // the line stays a mystery, but ends with the era that unlocks the piece, e.g. "(IV)" (owner, 2026-12-02)
            e.getToolTip().add(Component.translatableWithFallback("comamigos_balance.lock.mystery." + far, farText[gap >= 3 ? 3 : gap])
                    .append(Component.literal(" (" + Tiers.ROMAN[Math.min(need, Tiers.ROMAN.length - 1)] + ")"))
                    .withStyle(ChatFormatting.DARK_PURPLE, ChatFormatting.ITALIC));
            String kind, text;
            if (ranged) {
                kind = "ranged";
                text = "Ela não obedece às suas mãos: enquanto dormir, não dispara.";
            } else if (tool) {
                kind = "tool";
                text = "Você ainda não sabe manejá-la: cansa o braço, mal arranha a pedra e se desgasta depressa.";
            } else if (armor) {
                kind = "armor";
                text = "Ainda não aceita o seu corpo: aperta, pesa nos passos e mal protege.";
            } else if (melee) {
                kind = "weapon";
                text = "Pesa nas suas mãos como chumbo: seus golpes saem fracos e o poder dela continua adormecido.";
            } else {
                kind = "other";
                text = "Ela permanece adormecida para você.";
            }
            e.getToolTip().add(Component.translatableWithFallback("comamigos_balance.lock.mystery_" + kind, text)
                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
            // what it will be worth once it wakes, beside what it is worth today
            if (melee && e.getEntity() != null) {
                double base = e.getEntity().getAttributeBaseValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE);
                awake(e, "damage", "Dano de ataque: %s → %s", net.minecraft.world.entity.EquipmentSlot.MAINHAND,
                        net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE, base);
            } else if (armor) {
                net.minecraft.world.entity.EquipmentSlot slot = e.getEntity().getEquipmentSlotForItem(stack);
                awake(e, "armor", "Armadura: %s → %s", slot, net.minecraft.world.entity.ai.attributes.Attributes.ARMOR, 0);
                awake(e, "toughness", "Resistência da armadura: %s → %s", slot,
                        net.minecraft.world.entity.ai.attributes.Attributes.ARMOR_TOUGHNESS, 0);
            }
        });
    }

    private static boolean handOnly(net.minecraft.world.entity.EquipmentSlotGroup g) {
        return g == net.minecraft.world.entity.EquipmentSlotGroup.MAINHAND || g == net.minecraft.world.entity.EquipmentSlotGroup.OFFHAND
                || g == net.minecraft.world.entity.EquipmentSlotGroup.HAND;
    }

    /** While true on this thread, the item attributes are read as they are when the piece is awake (no tier cut). */
    static final ThreadLocal<Boolean> RAW_VALUES = ThreadLocal.withInitial(() -> false);

    private static double total(ItemStack stack, net.minecraft.world.entity.EquipmentSlot slot,
            net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute) {
        double[] sum = {0};
        stack.forEachModifier(slot, (a, m) -> {
            if (a.is(attribute) && m.operation() == net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_VALUE)
                sum[0] += m.amount();
        });
        return sum[0];
    }

    /** One tooltip line "name: awake value → value today", only when the two differ. */
    private static void awake(ItemTooltipEvent e, String key, String fallback, net.minecraft.world.entity.EquipmentSlot slot,
            net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute, double base) {
        ItemStack stack = e.getItemStack();
        double today = total(stack, slot, attribute), whole;
        RAW_VALUES.set(true);
        try {
            whole = total(stack, slot, attribute);
        } finally {
            RAW_VALUES.set(false);
        }
        if (whole <= 0 || Math.abs(whole - today) < 0.005) return;
        java.text.DecimalFormat f = net.minecraft.world.item.component.ItemAttributeModifiers.ATTRIBUTE_MODIFIER_FORMAT;
        e.getToolTip().add(Component.translatableWithFallback("comamigos_balance.lock.awake_" + key, fallback,
                Component.literal(f.format(whole + base)).withStyle(ChatFormatting.GOLD),
                Component.literal(f.format(today + base)).withStyle(ChatFormatting.RED)).withStyle(ChatFormatting.GRAY));
    }

    /**
     * Elytra above the tier: the wearer has no idea how to fly with it. Nausea the whole flight, and every second a
     * chance (bigger the further above the tier) that the wings fold on their own - mid-air.
     */
    private static void clumsyWings(ServerPlayer sp) {
        net.minecraft.world.item.ItemStack wings = sp.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST);
        if (wings.isEmpty() || !wings.canElytraFly(sp)) return;
        int gap = TierLocks.gap(sp, wings);
        if (gap <= 0) return;
        var nausea = sp.getEffect(net.minecraft.world.effect.MobEffects.CONFUSION);
        if (nausea == null || nausea.getDuration() < 60) {
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.CONFUSION, 140, 0, false, false, true));
        }
        if (sp.tickCount % 20 != 0) return;
        double chance = Math.min(0.47, 0.05 + 0.07 * gap);
        if (sp.getRandom().nextDouble() >= chance) return;
        sp.stopFallFlying();
        sp.level().playSound(null, sp.blockPosition(), net.minecraft.sounds.SoundEvents.PHANTOM_FLAP,
                net.minecraft.sounds.SoundSource.PLAYERS, 1.0f, 0.7f);
        sp.displayClientMessage(net.minecraft.network.chat.Component.translatable("comamigos_balance.lock.wings")
                .withStyle(net.minecraft.ChatFormatting.RED), true);
    }
}
