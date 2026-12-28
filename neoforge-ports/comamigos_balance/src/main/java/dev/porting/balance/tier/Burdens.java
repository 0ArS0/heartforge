package dev.porting.balance.tier;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Cat;
import net.minecraft.world.entity.animal.Fox;
import net.minecraft.world.entity.animal.Ocelot;
import net.minecraft.world.entity.monster.EnderMan;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.EffectCures;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingKnockBackEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * "Fardo da Raça": one creative weakness for the races that had (almost) none. Marker powers
 * comamigos_balance:fardo_<id> are written by gen_races.py (texts there must match the numbers here).
 */
public final class Burdens {
    private Burdens() {}

    static final String[] IDS = {"arachnid", "asura", "automaton", "avian", "breeze", "dwarf", "enderian", "fantasy_dwarf",
            "fantasy_elf", "fantasy_goblin", "fantasy_hag", "feline", "golden_body", "golem", "gorgon", "inchling", "iron_monk",
            "qi_cultivator", "shulk", "slime", "stoneguard", "sword_immortal", "sylvan", "umbral", "verdant", "voidwalker",
            "windwalker", "wraith"};
    private static final ResourceLocation RUST = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fardo/rust");
    private static final ResourceLocation SINK = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fardo/sink");

    static final class B {
        String id = "";
        int sprint, wet, dry, cramped;
        long lastHit = -1;
        boolean rusty;
    }

    private static final Map<UUID, B> STATES = new HashMap<>();

    static B b(ServerPlayer sp) {
        return STATES.computeIfAbsent(sp.getUUID(), u -> new B());
    }

    static boolean has(Player p, String id) {
        if (!(p instanceof ServerPlayer sp)) return false;
        B b = STATES.get(sp.getUUID());
        return b != null && id.equals(b.id);
    }

    private static void refresh(ServerPlayer sp, B b) {
        String found = "";
        for (String id : IDS) {
            if (OriginsCompat.hasPower(sp, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fardo_" + id))) {
                found = id;
                break;
            }
        }
        if (!found.equals(b.id)) {
            clearMods(sp);
            b.rusty = false;
            b.lastHit = -1;
        }
        b.id = found;
    }

    private static void clearMods(ServerPlayer sp) {
        AttributeInstance armor = sp.getAttribute(Attributes.ARMOR);
        if (armor != null) armor.removeModifier(RUST);
        AttributeInstance grav = sp.getAttribute(Attributes.GRAVITY);
        if (grav != null) grav.removeModifier(SINK);
    }

    /** A status the burden keeps on while its condition lasts (no particles, icon shown). */
    private static void keep(LivingEntity e, Holder<MobEffect> eff, int amp) {
        MobEffectInstance cur = e.getEffect(eff);
        if (cur != null && (cur.getAmplifier() > amp || cur.getDuration() > 30)) return;
        e.addEffect(new MobEffectInstance(eff, 50, amp, true, false, true));
    }

    private static void nausea(LivingEntity e, int ticks) {
        MobEffectInstance cur = e.getEffect(MobEffects.CONFUSION);
        if (cur == null || cur.getDuration() < 40) e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, ticks, 0, true, false, true));
    }

    private static void say(ServerPlayer sp, String text) {
        sp.displayClientMessage(Component.literal(text).withStyle(ChatFormatting.DARK_RED), true);
    }

    private static boolean cold(ServerPlayer sp) {
        BlockPos pos = sp.blockPosition();
        return sp.serverLevel().getBiome(pos).value().coldEnoughToSnow(pos);
    }

    // ------------------------------------------------------------------ registration
    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> STATES.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            long t = e.getServer().overworld().getGameTime();
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                B b = b(sp);
                if (t % 20 == (sp.getId() + 10) % 20) refresh(sp, b);
                if (!b.id.isEmpty() && sp.isAlive() && !sp.isSpectator()) tick(sp, b, t);
            }
        });
        bus.addListener(LivingIncomingDamageEvent.class, Burdens::onIncoming);
        bus.addListener(LivingDamageEvent.Post.class, Burdens::onHurt);
        bus.addListener(LivingHealEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && has(sp, "golden_body")) e.setAmount(e.getAmount() * 0.7f);
        });
        bus.addListener(LivingKnockBackEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && has(sp, "windwalker")) e.setStrength(e.getStrength() * 1.5f);
        });
        bus.addListener(LivingEvent.LivingJumpEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && has(sp, "stoneguard")) {
                Vec3 v = sp.getDeltaMovement();
                sp.setDeltaMovement(v.x, v.y * 0.92, v.z);   // ~1.07 blocks: still clears one block, never more
            }
        });
        bus.addListener(LivingEntityUseItemEvent.Start.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && has(sp, "wraith") && e.getItem().canPerformAction(ItemAbilities.SHIELD_BLOCK)) {
                e.setCanceled(true);
                say(sp, "Etéreo: o escudo atravessa as suas mãos.");
            }
        });
        bus.addListener(LivingEntityUseItemEvent.Finish.class, Burdens::onConsume);
        bus.addListener(MobEffectEvent.Remove.class, e -> {
            if (e.getCure() == EffectCures.MILK && e.getEntity() instanceof ServerPlayer sp && has(sp, "fantasy_hag")) e.setCanceled(true);
        });
        bus.addListener(ExplosionEvent.Detonate.class, e -> {
            if (!(e.getLevel() instanceof ServerLevel l)) return;
            Vec3 c = e.getExplosion().center();
            for (ServerPlayer sp : l.players()) {
                if (has(sp, "fantasy_elf") && sp.distanceToSqr(c) <= 100 && !Lair.sheltered(sp)) {
                    nausea(sp, 80);
                    sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1, false, false, true));
                    say(sp, "Ouvido Sensível: o estrondo te atordoa.");
                }
            }
        });
    }

    // ------------------------------------------------------------------ tick
    private static void tick(ServerPlayer sp, B b, long t) {
        ServerLevel l = sp.serverLevel();
        switch (b.id) {
            case "shulk" -> {            // every tick: a long sprint wears the shell out
                b.sprint = sp.isSprinting() ? b.sprint + 1 : 0;
                if (b.sprint > 100) {
                    b.sprint = 0;
                    sp.setSprinting(false);
                    sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1, false, false, true));
                    l.playSound(null, sp.blockPosition(), SoundEvents.SHULKER_CLOSE, SoundSource.PLAYERS, 0.8f, 0.8f);
                    say(sp, "Concha Pesada: sem fôlego.");
                }
                return;
            }
            case "golem" -> {            // gravity x4 in water: sinks and barely swims up
                AttributeInstance grav = sp.getAttribute(Attributes.GRAVITY);
                if (grav == null) return;
                boolean in = sp.isInWater();
                if (in && !grav.hasModifier(SINK)) grav.addTransientModifier(new AttributeModifier(SINK, 3.0, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
                if (!in && grav.hasModifier(SINK)) grav.removeModifier(SINK);
                return;
            }
            default -> {
            }
        }
        if (t % 20 != sp.getId() % 20) return;   // the rest checks once a second
        BlockPos pos = sp.blockPosition();
        switch (b.id) {
            case "arachnid" -> {
                if (sp.isInWater()) keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 1);
            }
            case "feline" -> {
                if (sp.isInWaterRainOrBubble()) keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
            }
            case "dwarf" -> {
                if (l.dimension() == Level.OVERWORLD && sp.getY() > 120 && !sp.isPassenger()) {
                    nausea(sp, 100);
                    keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
                }
            }
            case "fantasy_dwarf" -> {
                if (l.dimension() == Level.OVERWORLD && l.isDay() && !l.isRaining() && l.canSeeSky(pos.above())) keep(sp, MobEffects.WEAKNESS, 0);
            }
            case "umbral" -> {
                if (l.getBrightness(LightLayer.BLOCK, pos.above()) >= 12 || l.getBrightness(LightLayer.BLOCK, pos) >= 12) keep(sp, MobEffects.WEAKNESS, 0);
            }
            case "verdant" -> {
                if (cold(sp)) keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
            }
            case "gorgon" -> {
                if (cold(sp)) {
                    keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
                    keep(sp, MobEffects.WEAKNESS, 0);
                }
            }
            case "avian" -> {            // no sky and a ceiling right above the head, for 2 s
                BlockPos head = BlockPos.containing(sp.getEyePosition());
                boolean low = !l.getBlockState(head.above()).getCollisionShape(l, head.above()).isEmpty()
                        || !l.getBlockState(head.above(2)).getCollisionShape(l, head.above(2)).isEmpty();
                b.cramped = !l.canSeeSky(head) && low ? b.cramped + 1 : 0;
                if (b.cramped >= 2) {
                    keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
                    keep(sp, MobEffects.WEAKNESS, 0);
                }
            }
            case "asura" -> {
                if (b.lastHit < 0) b.lastHit = t;
                if (t - b.lastHit > 2400) {
                    keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
                    keep(sp, MobEffects.WEAKNESS, 0);
                }
            }
            case "automaton" -> {        // wet for 10 s -> rust until dry for 10 s
                AttributeInstance armor = sp.getAttribute(Attributes.ARMOR);
                if (sp.isInWaterRainOrBubble()) {
                    b.wet++;
                    b.dry = 0;
                } else {
                    b.dry++;
                    if (b.dry >= 10) b.wet = 0;
                }
                boolean rust = b.wet > 10 || b.rusty && b.dry < 10;
                if (rust != b.rusty) {
                    b.rusty = rust;
                    if (rust) {
                        l.playSound(null, pos, SoundEvents.IRON_GOLEM_DAMAGE, SoundSource.PLAYERS, 0.6f, 0.6f);
                        say(sp, "Ferrugem: o chassi está enferrujando.");
                    }
                }
                if (armor != null) {
                    if (rust && !armor.hasModifier(RUST)) armor.addTransientModifier(new AttributeModifier(RUST, -4, AttributeModifier.Operation.ADD_VALUE));
                    if (!rust && armor.hasModifier(RUST)) armor.removeModifier(RUST);
                }
                if (rust) {
                    keep(sp, MobEffects.MOVEMENT_SLOWDOWN, 0);
                    l.sendParticles(ParticleTypes.FALLING_DRIPSTONE_LAVA, sp.getX(), sp.getY() + 1, sp.getZ(), 2, 0.25, 0.4, 0.25, 0);
                }
            }
            case "voidwalker" -> {
                for (EnderMan m : l.getEntitiesOfClass(EnderMan.class, sp.getBoundingBox().inflate(16), m -> m.getTarget() == null && m.hasLineOfSight(sp))) {
                    m.setTarget(sp);
                }
            }
            case "inchling" -> {
                if (t % 40 >= 20) return;
                for (LivingEntity m : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(12),
                        m -> (m instanceof Cat c && !c.isTame() || m instanceof Ocelot || m instanceof Fox) && m.isAlive())) {
                    var mob = (net.minecraft.world.entity.Mob) m;
                    if (mob.getTarget() == null && mob.hasLineOfSight(sp)) mob.setTarget(sp);
                }
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------ damage
    private static void onIncoming(LivingIncomingDamageEvent e) {
        var src = e.getSource();
        if (e.getEntity() instanceof ServerPlayer sp) {
            B b = STATES.get(sp.getUUID());
            if (b != null) {
                switch (b.id) {
                    case "slime" -> {
                        if (src.is(DamageTypeTags.IS_FIRE)) e.setAmount(e.getAmount() * 1.5f);
                    }
                    case "breeze" -> {
                        if (src.is(DamageTypeTags.IS_EXPLOSION)) e.setAmount(e.getAmount() * 2f);
                    }
                    case "stoneguard" -> {
                        if (src.is(DamageTypeTags.IS_FALL)) e.setAmount(e.getAmount() * 1.5f);
                    }
                    case "sylvan" -> {
                        if (src.getEntity() instanceof LivingEntity att && src.getDirectEntity() == att && att.getMainHandItem().is(ItemTags.AXES)) {
                            e.setAmount(e.getAmount() * 1.5f);
                        }
                    }
                    default -> {
                    }
                }
            }
        }
        if (src.getEntity() instanceof ServerPlayer att && src.getDirectEntity() == att && att != e.getEntity()) {
            B b = STATES.get(att.getUUID());
            if (b == null) return;
            if (b.id.equals("asura")) {
                if (b.lastHit >= 0 && att.serverLevel().getGameTime() - b.lastHit > 2400) say(att, "Fúria Sem Alvo: a fúria encontra um alvo.");
                b.lastHit = att.serverLevel().getGameTime();
            }
            if (b.id.equals("sword_immortal") && !att.getMainHandItem().is(ItemTags.SWORDS)) e.setAmount(e.getAmount() * 0.7f);
        }
    }

    private static void onHurt(LivingDamageEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer sp) || e.getNewDamage() <= 0 || !sp.isAlive()) return;
        B b = STATES.get(sp.getUUID());
        if (b == null) return;
        switch (b.id) {
            case "enderian" -> {
                if (sp.getRandom().nextFloat() >= 0.15f || e.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return;
                for (int i = 0; i < 16; i++) {
                    double x = sp.getX() + (sp.getRandom().nextDouble() - 0.5) * 12, z = sp.getZ() + (sp.getRandom().nextDouble() - 0.5) * 12;
                    double y = Math.max(sp.level().getMinBuildHeight(), sp.getY() + sp.getRandom().nextInt(6) - 3);
                    if (sp.randomTeleport(x, y, z, true)) {
                        sp.level().playSound(null, sp.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 0.8f, 1.2f);
                        say(sp, "Instável: o golpe te desloca.");
                        break;
                    }
                }
            }
            case "fantasy_goblin" -> {
                if (sp.getRandom().nextFloat() >= 0.05f) return;
                List<ItemStack> pool = new ArrayList<>();
                var inv = sp.getInventory();
                for (int i = 0; i < inv.items.size(); i++) if (i != inv.selected && !inv.items.get(i).isEmpty()) pool.add(inv.items.get(i));
                if (pool.isEmpty()) return;
                ItemStack from = pool.get(sp.getRandom().nextInt(pool.size()));
                sp.drop(from.split(1), true, false);
                sp.level().playSound(null, sp.blockPosition(), SoundEvents.ITEM_PICKUP, SoundSource.PLAYERS, 0.6f, 0.5f);
                say(sp, "Bolsos Furados: alguma coisa caiu do seu bolso.");
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------ food
    private static void onConsume(LivingEntityUseItemEvent.Finish e) {
        if (!(e.getEntity() instanceof ServerPlayer sp)) return;
        if (FiendFlesh.devours(sp, e.getItem())) return;   // o demônio devora o mal da carne podre: nem o Qi nem o voto reclamam
        B b = STATES.get(sp.getUUID());
        if (b == null) return;
        ItemStack used = e.getItem();
        if (b.id.equals("qi_cultivator")) {
            boolean impure = used.is(Items.ROTTEN_FLESH) || used.is(Items.SPIDER_EYE) || used.is(Items.POISONOUS_POTATO) || used.is(Items.BEEF)
                    || used.is(Items.PORKCHOP) || used.is(Items.CHICKEN) || used.is(Items.MUTTON) || used.is(Items.RABBIT) || used.is(Items.COD)
                    || used.is(Items.SALMON) || used.is(Items.TROPICAL_FISH) || used.is(Items.PUFFERFISH);
            if (impure) {
                nausea(sp, 200);
                sp.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 200, 0));
                say(sp, "Desequilíbrio do Qi: a comida impura perturba o seu fluxo.");
            }
        }
        if (b.id.equals("iron_monk") && (used.is(ItemTags.MEAT) || used.is(ItemTags.FISHES))) {
            nausea(sp, 200);
            sp.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 200, 0));
            say(sp, "Voto Vegetariano: o voto foi quebrado.");
        }
    }
}
