package dev.porting.balance.tier;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.TickTask;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingExperienceDropEvent;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * "Assinatura do Heartforge": one signature mechanic per race (powers comamigos_balance:sig_<race>, written by
 * gen_races.py; the numbers in the descriptions there must match the ones here). Active signatures (suffix _g) use the
 * race ability key (G, same key and payload as the Dracônico breath); the others react to game events.
 */
public final class Signatures {
    private Signatures() {}

    // every signature id (power path without "sig_"), as written by gen_races.py
    static final String[] IDS = {"human", "merling_g", "avian_g", "blazeling_g", "elytrian_g", "enderian_g", "arachnid", "shulk",
            "phantom_g", "feline", "dwarf_g", "golem_g", "fae_g", "caveborn", "goblin", "sylvan", "elf", "fiend_g", "revenant",
            "tiny", "troll_g", "abyssal", "lich_g", "voidwalker_g", "ogre_g", "stoneguard_g", "orc_g", "hag_g", "verdant", "umbral",
            "inchling_g", "sporeling", "frostborn", "strider", "siren_g", "piglin_g", "hiveling_g", "cinderborn", "sculkborn",
            "enderite", "necromancer", "gorgon", "kraken", "warden", "dwarf", "breeze", "monster_tamer", "vampire", "earth_mage",
            "water_mage", "fire_mage", "air_mage_g", "gravity_mage_g", "darkness_mage_g", "wraith", "skeleton", "slime", "asura",
            "windwalker", "qi_cultivator", "golden_body", "iron_monk", "sword_immortal", "ent_g", "fallen_heart_g"};
    static final ResourceLocation WARDEN_RAGE = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "warden_rage");
    private static final ResourceLocation WIND_SPEED = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "sig/windwalker");
    private static final ResourceLocation WATER_MANA = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "sig/water_mage");

    /** Per-player signature state. */
    static final class St {
        String sig = "";
        final Map<String, Long> cd = new HashMap<>();
        boolean holding;
        int smeltClock, stillTicks, attackCount, ogreStacks, rage = -1, lastRage = -1;
        long lastHurt, fireBlockUntil, lastHit, veilUntil, umbralReady;
        Vec3 lastPos = Vec3.ZERO;
        final Deque<Long> recentHits = new ArrayDeque<>();
        final List<Long> swordStacks = new ArrayList<>();
        BlockPos anchor;
        ResourceKey<Level> anchorDim;
        long anchorUntil;
        int plates, burnHits;                 // lich bone plates; fire mage hits on burning targets
        long platesUntil, plateGuard, stoneUntil, ghostUntil;
        final Map<UUID, Long> grudge = new HashMap<>();   // revenant: who hurt me -> until
    }

    private static final Map<UUID, St> STATES = new HashMap<>();
    private static final Map<UUID, Long> TRANCE = new HashMap<>();      // siren: mob -> until
    private static final Map<UUID, Long> SWARM = new HashMap<>();       // hiveling bees -> despawn time
    private static final Map<UUID, Long> HEX = new HashMap<>();         // hag's evil eye: mob -> until
    private static final Map<UUID, Object[]> THROWN = new HashMap<>();  // ogre throw: mob -> {thrower, since, hit set}
    private static final Map<UUID, long[]> GAZE = new HashMap<>();      // gorgon: mob -> {stare count, last seen}
    private static final Map<UUID, Long> BOULDERS = new HashMap<>();    // troll boulders in flight -> thrown at
    private static final Map<AbstractArrow, Long> STRAIGHT = new java.util.WeakHashMap<>(); // elf full draws -> gravity back at
    private static final Map<UUID, long[]> DRAWN = new HashMap<>();     // elf: TMB bow let go -> {game time, ticks drawn}
    /** Ticks for a full draw of every Too Many Bows bow here (its globalBowPullSpeed), as for a vanilla bow. */
    private static final int FULL_DRAW = 20;
    private static final ResourceLocation FIRE_MANA = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "sig/fire_mage");
    private static final net.minecraft.core.particles.ItemParticleOption BONE_BIT =
            new net.minecraft.core.particles.ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BONE));

    // ------------------------------------------------------------------ plumbing
    static St st(ServerPlayer sp) {
        return STATES.computeIfAbsent(sp.getUUID(), u -> new St());
    }

    /** The player's signature id ("" for none). Cached, refreshed every second. */
    public static String sig(Player p) {
        if (!(p instanceof ServerPlayer sp)) return "";
        St s = STATES.get(sp.getUUID());
        return s == null ? "" : s.sig;
    }

    public static boolean is(Player p, String id) {
        return id.equals(sig(p));
    }

    private static void refresh(ServerPlayer sp) {
        St s = st(sp);
        String found = "";
        for (String id : IDS) {
            if (OriginsCompat.hasPower(sp, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "sig_" + id))) {
                found = id;
                break;
            }
        }
        if ("fallen_heart_g".equals(s.sig) && !s.sig.equals(found)) {
            FallenHeart.reset(sp);
            TakenHearts.leave(sp);
        }
        s.sig = found;
    }

    private static long now(ServerPlayer sp) {
        return sp.serverLevel().getGameTime();
    }

    private static void say(ServerPlayer sp, String text, ChatFormatting c) {
        sp.displayClientMessage(Component.literal(text).withStyle(c), true);
    }

    /** Cooldown gate; tells the player how long is left. */
    private static boolean ready(ServerPlayer sp, St s, String name, String key, int ticks) {
        long t = now(sp);
        long until = s.cd.getOrDefault(key, 0L);
        if (t < until) {
            say(sp, name + ": pronta em " + ((until - t) / 20 + 1) + " s", ChatFormatting.GRAY);
            return false;
        }
        s.cd.put(key, t + ticks);
        return true;
    }

    /** At his altar the race key's rest runs faster. */
    static void rest(ServerPlayer sp, int ticks) {
        st(sp).cd.computeIfPresent("k", (k, until) -> until - ticks);
    }

    private static boolean onCooldown(ServerPlayer sp, St s, String key) {
        return now(sp) < s.cd.getOrDefault(key, 0L);
    }

    private static void play(Entity e, SoundEvent ev, float vol, float pitch) {
        e.level().playSound(null, e.getX(), e.getY(), e.getZ(), ev, SoundSource.PLAYERS, vol, pitch);
    }

    private static void puff(Entity e, ParticleOptions p, int n, double spread) {
        if (e.level() instanceof ServerLevel l) l.sendParticles(p, e.getX(), e.getY() + 1.0, e.getZ(), n, spread, 0.5, spread, 0.02);
    }

    private static void effect(LivingEntity e, net.minecraft.core.Holder<MobEffect> eff, int ticks, int amp) {
        e.addEffect(new MobEffectInstance(eff, ticks, amp, false, true, true));
    }

    private static List<ServerPlayer> alliesAround(ServerPlayer sp, double r) {
        return sp.serverLevel().getEntitiesOfClass(ServerPlayer.class, sp.getBoundingBox().inflate(r), p -> p.isAlive());
    }

    private static List<LivingEntity> hostilesAround(ServerPlayer sp, double r) {
        return sp.serverLevel().getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(r),
                e -> e != sp && e.isAlive() && e instanceof Enemy && !isBoss(e));
    }

    static boolean isBoss(LivingEntity e) {
        return e.getMaxHealth() > 100f || e.getType().is(Tags.EntityTypes.BOSSES);
    }

    private static int countItem(ServerPlayer sp, Item item) {
        int n = 0;
        for (ItemStack st : sp.getInventory().items) if (st.is(item)) n += st.getCount();
        return n;
    }

    private static boolean take(ServerPlayer sp, Item item, int amount) {
        if (countItem(sp, item) < amount) return false;
        int left = amount;
        for (ItemStack st : sp.getInventory().items) {
            if (left <= 0) break;
            if (st.is(item)) {
                int k = Math.min(left, st.getCount());
                st.shrink(k);
                left -= k;
            }
        }
        return true;
    }

    // ------------------------------------------------------------------ registration
    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        FallenHeart.register(bus);
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> STATES.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            long t = e.getServer().overworld().getGameTime();
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                St s = st(sp);
                if (t % 20 == sp.getId() % 20) refresh(sp);
                if (!s.sig.isEmpty() && sp.isAlive()) tick(sp, s, t);
            }
            if (!THROWN.isEmpty()) flying(e.getServer(), t);
            if (!STRAIGHT.isEmpty()) STRAIGHT.entrySet().removeIf(en -> {
                AbstractArrow a = en.getKey();
                if (a.isRemoved()) return true;
                if (a.level().getGameTime() < en.getValue()) return false;
                a.setNoGravity(false);
                return true;
            });
            if (t % 20 == 0) {
                for (ServerLevel l : e.getServer().getAllLevels()) {
                    SWARM.entrySet().removeIf(en -> {
                        if (en.getValue() > t) return false;
                        Entity b = l.getEntity(en.getKey());
                        if (b != null) b.discard();
                        return b != null || en.getValue() + 200 < t;
                    });
                }
                TRANCE.values().removeIf(until -> until < t);
                GAZE.values().removeIf(g -> t - g[1] > 400);
                BOULDERS.values().removeIf(at -> t - at > 200);
                if (!VEIN_MARKS.isEmpty()) {
                    VEIN_MARKS.entrySet().removeIf(en -> {
                        if (en.getValue() > t) return false;
                        for (ServerLevel vl : e.getServer().getAllLevels()) {
                            Entity d = vl.getEntity(en.getKey());
                            if (d != null) d.discard();
                        }
                        VEIN_OWNER.remove(en.getKey());
                        return true;
                    });
                }
                HEX.values().removeIf(until -> until < t);
            }
        });
        bus.addListener(LivingIncomingDamageEvent.class, Signatures::onDamage);
        bus.addListener(LivingChangeTargetEvent.class, Signatures::onTarget);
        bus.addListener(LivingDeathEvent.class, Signatures::onDeath);
        bus.addListener(LivingDropsEvent.class, Signatures::onDrops);
        bus.addListener(LivingExperienceDropEvent.class, e -> {
            if (e.getAttackingPlayer() instanceof ServerPlayer sp && is(sp, "sculkborn")) {
                e.setDroppedExperience(Math.round(e.getDroppedExperience() * 1.5f));
            }
        });
        bus.addListener(BlockEvent.BreakEvent.class, Signatures::onBreak);
        bus.addListener(LivingEntityUseItemEvent.Finish.class, Signatures::onConsume);
        bus.addListener(LivingFallEvent.class, Signatures::onFall);
        bus.addListener(ProjectileImpactEvent.class, Signatures::onProjectile);
        bus.addListener(net.neoforged.neoforge.event.entity.living.LivingKnockBackEvent.class, e -> {   // troll stone skin
            if (e.getEntity() instanceof ServerPlayer sp && is(sp, "troll_g") && now(sp) < st(sp).stoneUntil) e.setCanceled(true);
        });
        bus.addListener(net.neoforged.neoforge.event.entity.living.EnderManAngerEvent.class, e -> {
            if (is(e.getPlayer(), "enderite")) e.setCanceled(true);
        });
        bus.addListener(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent.class, e -> {   // stale vein glows saved with a chunk
            if (!e.getLevel().isClientSide() && e.getEntity().getTags().contains(VEIN_TAG) && !VEIN_MARKS.containsKey(e.getEntity().getUUID())) {
                e.setCanceled(true);
            }
        });
        // elf: how long a Too Many Bows bow was drawn, read by the arrows it lets go in the same tick (Stop comes just
        // before the bow's releaseUsing). TMB never marks its arrows critical, however long the draw; every other bow
        // does on a full draw, which is its own length (Simply Bows: up to 40 ticks), so those go by the mark.
        bus.addListener(LivingEntityUseItemEvent.Stop.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || !is(sp, "elf")) return;
            if (!BuiltInRegistries.ITEM.getKey(e.getItem().getItem()).getNamespace().equals("too_many_bows")) return;
            DRAWN.put(sp.getUUID(), new long[]{sp.level().getGameTime(), e.getItem().getUseDuration(sp) - e.getDuration()});
        });
        bus.addListener(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent.class, e -> {   // elf: a full draw flies true for 1 s
            if (e.getLevel().isClientSide() || e.loadedFromDisk() || !(e.getEntity() instanceof AbstractArrow arrow)) return;
            if (arrow.isNoGravity()) return;   // flies straight already (some Too Many Bows arrows): not ours to give gravity back
            if (!(arrow.getOwner() instanceof ServerPlayer sp) || !is(sp, "elf")) return;
            long[] d = DRAWN.get(sp.getUUID());
            boolean full = arrow.isCritArrow() || (d != null && d[0] == arrow.level().getGameTime() && d[1] >= FULL_DRAW);
            if (!full) return;
            arrow.setNoGravity(true);
            // not a TickTask: the server runs those as soon as it has a spare moment, whatever tick they name, so the
            // arrow fell again almost at once (seen in game). The server tick below gives gravity back after 20 ticks.
            STRAIGHT.put(arrow, arrow.level().getGameTime() + 20);
        });
    }

    // ------------------------------------------------------------------ key (G)
    /** Race ability key (G). The Dracônico breath has its own handler (DragonBreath). */
    public static void onKey(ServerPlayer sp, boolean down) {
        St s = st(sp);
        if (s.sig.isEmpty()) refresh(sp);
        if (s.sig.equals("blazeling_g")) {
            s.holding = down;
            return;
        }
        if (!down || !s.sig.endsWith("_g")) return;
        ServerLevel l = sp.serverLevel();
        switch (s.sig) {
            case "fallen_heart_g" -> FallenHeart.key(sp);
            case "ent_g" -> EntRace.onKey(sp);   // Enraizamento; agachado: Raízes Predatórias
            case "merling_g" -> {
                if (!ready(sp, s, "Bolha das Marés", "k", 1800)) return;
                for (ServerPlayer p : alliesAround(sp, 8)) {
                    effect(p, MobEffects.WATER_BREATHING, 900, 0);
                    effect(p, MobEffects.DOLPHINS_GRACE, 900, 0);
                    puff(p, ParticleTypes.BUBBLE_POP, 20, 0.5);
                }
                play(sp, SoundEvents.CONDUIT_ACTIVATE, 1f, 1.2f);
                say(sp, "Bolha das Marés: o mar respira por vocês.", ChatFormatting.AQUA);
            }
            case "avian_g" -> {
                if (!ready(sp, s, "Olhos de Águia", "k", 600)) return;
                int n = 0;
                for (LivingEntity e : hostilesAround(sp, 48)) {
                    effect(e, MobEffects.GLOWING, 200, 0);
                    n++;
                }
                play(sp, SoundEvents.SPYGLASS_USE, 1f, 0.8f);
                say(sp, "Olhos de Águia: " + n + " ameaça" + (n == 1 ? "" : "s") + " à vista.", ChatFormatting.YELLOW);
            }
            case "elytrian_g" -> {
                if (!sp.isFallFlying()) {
                    say(sp, "Batida de Asas: só planando.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Batida de Asas", "k", 100)) return;
                Vec3 look = sp.getLookAngle();
                sp.setDeltaMovement(sp.getDeltaMovement().scale(0.5).add(look.scale(1.6)));
                sp.hurtMarked = true;
                sp.causeFoodExhaustion(1.5f);
                play(sp, SoundEvents.FIREWORK_ROCKET_LAUNCH, 1f, 0.8f);
                puff(sp, ParticleTypes.CLOUD, 12, 0.4);
            }
            case "enderian_g" -> {
                if (!ready(sp, s, "Bolso do Vazio", "k", 20)) return;
                sp.openMenu(new SimpleMenuProvider((id, inv, p) -> ChestMenu.threeRows(id, inv, sp.getEnderChestInventory()),
                        Component.literal("Bolso do Vazio")));
                play(sp, SoundEvents.ENDER_CHEST_OPEN, 0.8f, 1.1f);
            }
            case "phantom_g" -> {
                if (!l.isNight() && l.dimension() == Level.OVERWORLD) {
                    say(sp, "Véu da Noite: só na escuridão da noite.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Véu da Noite", "k", 900)) return;
                effect(sp, MobEffects.INVISIBILITY, 120, 0);
                s.veilUntil = now(sp) + 120;
                for (Mob m : l.getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(24), m -> m.getTarget() == sp)) m.setTarget(null);
                play(sp, SoundEvents.PHANTOM_FLAP, 1f, 0.6f);
                puff(sp, ParticleTypes.SMOKE, 25, 0.5);
            }
            case "dwarf_g" -> {
                if (!ready(sp, s, "Faro de Veios", "k", 400)) return;
                veins(sp, l);
            }
            case "golem_g" -> {
                if (sp.getHealth() >= sp.getMaxHealth()) {
                    say(sp, "Remendo de Ferro: o corpo já está inteiro.", ChatFormatting.GRAY);
                    return;
                }
                if (countItem(sp, Items.IRON_INGOT) < 1) {
                    say(sp, "Remendo de Ferro: falta um lingote de ferro.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Remendo de Ferro", "k", 80)) return;
                take(sp, Items.IRON_INGOT, 1);
                sp.heal(6f);
                play(sp, SoundEvents.IRON_GOLEM_REPAIR, 1f, 1f);
                puff(sp, ParticleTypes.CRIT, 10, 0.4);
            }
            case "fae_g" -> {
                if (!ready(sp, s, "Pó de Fada", "k", 1200)) return;
                for (ServerPlayer p : alliesAround(sp, 8)) {
                    effect(p, MobEffects.REGENERATION, 100, 1);
                    effect(p, MobEffects.SLOW_FALLING, 200, 0);
                    puff(p, ParticleTypes.HAPPY_VILLAGER, 10, 0.5);
                }
                BlockPos c = sp.blockPosition();
                for (BlockPos pos : BlockPos.betweenClosed(c.offset(-4, -2, -4), c.offset(4, 2, 4))) {
                    BlockState st = l.getBlockState(pos);
                    if (st.getBlock() instanceof CropBlock crop && crop instanceof BonemealableBlock bm
                            && bm.isValidBonemealTarget(l, pos, st) && sp.getRandom().nextFloat() < 0.6f) {
                        bm.performBonemeal(l, sp.getRandom(), pos.immutable(), st);
                    }
                }
                play(sp, SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 1.4f);
            }
            case "fiend_g" -> {
                float price = Lair.cost(sp, 6f);
                if (sp.getHealth() <= price + 1f) {
                    say(sp, "Pacto Infernal: sangue de menos para pagar o preço.", ChatFormatting.RED);
                    return;
                }
                if (!ready(sp, s, "Pacto Infernal", "k", 2400)) return;
                sp.hurt(sp.damageSources().magic(), price);
                LairPiece.heat(sp, Kin.DEMON);
                effect(sp, MobEffects.DAMAGE_BOOST, 400, 1);
                effect(sp, MobEffects.MOVEMENT_SPEED, 400, 0);
                play(sp, SoundEvents.WITHER_SPAWN, 0.4f, 1.6f);
                puff(sp, ParticleTypes.SOUL_FIRE_FLAME, 20, 0.4);
                LineageTrials.pact(sp);
            }
            case "troll_g" -> {
                if (!sp.onGround() || sp.isInWater()) {
                    say(sp, "Pedregulho: os pés precisam estar plantados no chão.", ChatFormatting.GRAY);
                    return;
                }
                if (sp.getFoodData().getFoodLevel() <= 6) {
                    say(sp, "Pedregulho: fome demais para arrancar a rocha.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Pedregulho", "k", 300)) return;
                BlockState ground = l.getBlockState(sp.blockPosition().below());
                Item chunk = ground.isSolidRender(l, sp.blockPosition().below()) && ground.getBlock().asItem() != Items.AIR
                        ? ground.getBlock().asItem() : Items.COBBLESTONE;
                net.minecraft.world.entity.projectile.Snowball rock = new net.minecraft.world.entity.projectile.Snowball(l, sp);
                rock.setItem(new ItemStack(chunk));
                rock.shootFromRotation(sp, sp.getXRot() - 6f, sp.getYRot(), 0f, 1.35f, 0.8f);
                l.addFreshEntity(rock);
                BOULDERS.put(rock.getUUID(), now(sp));
                sp.causeFoodExhaustion(3f);
                sp.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true);
                l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, ground.isAir()
                        ? net.minecraft.world.level.block.Blocks.STONE.defaultBlockState() : ground), sp.getX(), sp.getY() + 0.1, sp.getZ(), 25, 0.5, 0.1, 0.5, 0.1);
                play(sp, SoundEvents.STONE_BREAK, 1f, 0.6f);
                play(sp, SoundEvents.RAVAGER_ATTACK, 0.8f, 0.7f);
            }
            case "lich_g" -> {
                if (countItem(sp, Items.BONE) < 4) {
                    say(sp, "Armadura de Ossos: faltam ossos (4).", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Armadura de Ossos", "k", 1200)) return;
                take(sp, Items.BONE, 4);
                s.plates = 4;
                s.platesUntil = now(sp) + 600;
                play(sp, SoundEvents.SKELETON_AMBIENT, 1f, 0.5f);
                play(sp, SoundEvents.BONE_BLOCK_PLACE, 1f, 0.7f);
                l.sendParticles(BONE_BIT, sp.getX(), sp.getY() + 1, sp.getZ(), 30, 0.5, 0.6, 0.5, 0.15);
                say(sp, "Armadura de Ossos: quatro placas giram à sua volta.", ChatFormatting.WHITE);
            }
            case "voidwalker_g" -> {
                long t = now(sp);
                if (s.anchor == null || t > s.anchorUntil) {
                    if (onCooldown(sp, s, "k")) {
                        ready(sp, s, "Âncora do Vazio", "k", 0);
                        return;
                    }
                    s.anchor = sp.blockPosition();
                    s.anchorDim = l.dimension();
                    s.anchorUntil = t + 1200;
                    play(sp, SoundEvents.RESPAWN_ANCHOR_CHARGE, 0.8f, 1.2f);
                    puff(sp, ParticleTypes.PORTAL, 30, 0.4);
                    say(sp, "Âncora do Vazio: lugar marcado. Toque de novo para voltar (60 s).", ChatFormatting.DARK_PURPLE);
                    return;
                }
                if (s.anchorDim != l.dimension() || s.anchor.distSqr(sp.blockPosition()) > 64 * 64) {
                    say(sp, "Âncora do Vazio: longe demais da marca.", ChatFormatting.GRAY);
                    return;
                }
                puff(sp, ParticleTypes.PORTAL, 30, 0.4);
                sp.teleportTo(s.anchor.getX() + 0.5, s.anchor.getY(), s.anchor.getZ() + 0.5);
                sp.fallDistance = 0;
                play(sp, SoundEvents.ENDERMAN_TELEPORT, 1f, 0.8f);
                s.anchor = null;
                s.cd.put("k", t + 600);
            }
            case "stoneguard_g" -> {
                if (!ready(sp, s, "Baluarte", "k", 800)) return;
                for (ServerPlayer p : alliesAround(sp, 6)) if (p != sp) effect(p, MobEffects.DAMAGE_RESISTANCE, 160, 0);
                effect(sp, MobEffects.DAMAGE_RESISTANCE, 160, 1);
                effect(sp, MobEffects.MOVEMENT_SLOWDOWN, 160, 1);
                play(sp, SoundEvents.STONE_PLACE, 1f, 0.5f);
                play(sp, SoundEvents.SHIELD_BLOCK, 0.8f, 0.7f);
                puff(sp, new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, net.minecraft.world.level.block.Blocks.STONE.defaultBlockState()), 30, 0.8);
            }
            case "orc_g" -> {
                if (!ready(sp, s, "Grito de Guerra", "k", 1200)) return;
                for (ServerPlayer p : alliesAround(sp, 10)) effect(p, MobEffects.DAMAGE_BOOST, 200, 0);
                for (LivingEntity e : hostilesAround(sp, 8)) effect(e, MobEffects.WEAKNESS, 120, 0);
                play(sp, SoundEvents.RAVAGER_ROAR, 0.8f, 1.3f);
            }
            case "inchling_g" -> {
                if (sp.isPassenger()) {
                    sp.stopRiding();
                    return;
                }
                Vec3 eye = sp.getEyePosition(), end = eye.add(sp.getLookAngle().scale(3));
                EntityHitResult hit = ProjectileUtil.getEntityHitResult(sp, eye, end, sp.getBoundingBox().expandTowards(sp.getLookAngle().scale(3)).inflate(1),
                        e -> e instanceof LivingEntity le && le.isAlive() && e != sp, 9);
                if (hit == null || !(hit.getEntity() instanceof LivingEntity mount) || isBoss(mount) || mount.getMaxHealth() > 60f) {
                    say(sp, "Carona: olhe para uma criatura ou aliado bem perto.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Carona", "k", 40)) return;
                sp.startRiding(mount, true);
                play(sp, SoundEvents.ARMOR_EQUIP_LEATHER.value(), 1f, 1.5f);
            }
            case "siren_g" -> {
                if (!ready(sp, s, "Canto Hipnótico", "k", 1200)) return;
                long until = now(sp) + 120;
                for (Mob m : l.getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(10), m -> m.isAlive() && !isBoss(m))) {
                    m.setTarget(null);
                    effect(m, MobEffects.MOVEMENT_SLOWDOWN, 120, 3);
                    TRANCE.put(m.getUUID(), until);
                    l.sendParticles(ParticleTypes.NOTE, m.getX(), m.getEyeY() + 0.5, m.getZ(), 2, 0.2, 0.1, 0.2, 0.5);
                }
                for (float pitch : new float[] {0.8f, 1.0f, 1.2f}) play(sp, SoundEvents.NOTE_BLOCK_CHIME.value(), 1f, pitch);
                say(sp, "Canto Hipnótico: as criaturas se esquecem da luta.", ChatFormatting.LIGHT_PURPLE);
            }
            case "piglin_g" -> {
                if (countItem(sp, Items.GOLD_INGOT) < 1) {
                    say(sp, "Escambo: falta ouro.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Escambo", "k", 60)) return;
                take(sp, Items.GOLD_INGOT, 1);
                var table = l.getServer().reloadableRegistries().getLootTable(BuiltInLootTables.PIGLIN_BARTERING);
                LootParams params = new LootParams.Builder(l).withParameter(LootContextParams.THIS_ENTITY, sp).create(LootContextParamSets.PIGLIN_BARTER);
                for (ItemStack it : table.getRandomItems(params)) ItemHandlerHelper.giveItemToPlayer(sp, it);
                play(sp, SoundEvents.PIGLIN_CELEBRATE, 1f, 1f);
            }
            case "hiveling_g" -> {
                Vec3 eye = sp.getEyePosition(), end = eye.add(sp.getLookAngle().scale(24));
                EntityHitResult hit = ProjectileUtil.getEntityHitResult(sp, eye, end, sp.getBoundingBox().expandTowards(sp.getLookAngle().scale(24)).inflate(1),
                        e -> e instanceof LivingEntity le && le.isAlive() && e != sp && !(e instanceof Player), 24 * 24);
                if (hit == null || !(hit.getEntity() instanceof LivingEntity target)) {
                    say(sp, "Enxame: olhe para a criatura que quer atacar.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Enxame", "k", 1200)) return;
                long despawn = now(sp) + 400;
                for (int i = 0; i < 3; i++) {
                    Bee bee = EntityType.BEE.create(l);
                    if (bee == null) continue;
                    bee.moveTo(sp.getX() + (sp.getRandom().nextDouble() - 0.5) * 2, sp.getEyeY(), sp.getZ() + (sp.getRandom().nextDouble() - 0.5) * 2);
                    bee.setPersistentAngerTarget(target.getUUID());
                    bee.setRemainingPersistentAngerTime(400);
                    bee.setTarget(target);
                    l.addFreshEntity(bee);
                    SWARM.put(bee.getUUID(), despawn);
                }
                play(sp, SoundEvents.BEE_LOOP_AGGRESSIVE, 1f, 1.1f);
            }
            case "hag_g" -> {
                Vec3 eye = sp.getEyePosition(), end = eye.add(sp.getLookAngle().scale(16));
                EntityHitResult hit = ProjectileUtil.getEntityHitResult(sp, eye, end, sp.getBoundingBox().expandTowards(sp.getLookAngle().scale(16)).inflate(1),
                        e -> e instanceof LivingEntity le && le.isAlive() && e != sp && !sp.isAlliedTo(e), 16 * 16);
                if (hit == null || !(hit.getEntity() instanceof LivingEntity target)) {
                    say(sp, "Mau-Olhado: olhe para quem você quer amaldiçoar.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Mau-Olhado", "k", 700)) return;
                HEX.put(target.getUUID(), now(sp) + 200);
                effect(target, MobEffects.MOVEMENT_SLOWDOWN, 200, 0);
                effect(target, MobEffects.WEAKNESS, 200, 0);
                effect(target, MobEffects.GLOWING, 200, 0);
                l.sendParticles(ParticleTypes.WITCH, target.getX(), target.getY() + target.getBbHeight(), target.getZ(), 25, 0.3, 0.4, 0.3, 0.05);
                play(sp, SoundEvents.WITCH_CELEBRATE, 1f, 0.8f);
                say(sp, "Mau-Olhado: o alvo está amaldiçoado por 10 s.", ChatFormatting.DARK_PURPLE);
            }
            case "ogre_g" -> {
                Vec3 eye = sp.getEyePosition(), end = eye.add(sp.getLookAngle().scale(4));
                EntityHitResult hit = ProjectileUtil.getEntityHitResult(sp, eye, end, sp.getBoundingBox().expandTowards(sp.getLookAngle().scale(4)).inflate(1),
                        e -> e instanceof LivingEntity le && le.isAlive() && e != sp && !(e instanceof Player), 16);
                if (hit == null || !(hit.getEntity() instanceof LivingEntity target) || isBoss(target) || target.getMaxHealth() > 40f) {
                    say(sp, "Arremesso: olhe para uma criatura que caiba nas suas mãos.", ChatFormatting.GRAY);
                    return;
                }
                if (!ready(sp, s, "Arremesso", "k", 240)) return;
                Vec3 dir = sp.getLookAngle();
                target.setDeltaMovement(dir.x * 2.0, Math.max(0.45, dir.y * 1.2 + 0.45), dir.z * 2.0);
                target.hurtMarked = true;
                THROWN.put(target.getUUID(), new Object[] {sp, now(sp), new java.util.HashSet<UUID>()});
                sp.causeFoodExhaustion(2.0f);
                sp.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true);
                play(sp, SoundEvents.RAVAGER_ATTACK, 1f, 0.8f);
            }
            case "air_mage_g" -> {
                if (sp.onGround()) return;
                if (!ready(sp, s, "Passo no Vento", "k", 40)) return;
                Vec3 v = sp.getDeltaMovement();
                sp.setDeltaMovement(v.x, 0.62, v.z);
                sp.hurtMarked = true;
                sp.fallDistance = 0;
                play(sp, SoundEvents.BREEZE_JUMP, 1f, 1.2f);
                puff(sp, ParticleTypes.CLOUD, 10, 0.3);
            }
            case "gravity_mage_g" -> {
                if (!ready(sp, s, "Colapso", "k", 600)) return;
                Vec3 point = sp.getEyePosition().add(sp.getLookAngle().scale(4));
                for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(8),
                        e -> e != sp && e.isAlive() && !(e instanceof Player) && !isBoss(e) && !sp.isAlliedTo(e))) {
                    Vec3 d = point.subtract(e.position()).normalize().scale(0.9);
                    e.setDeltaMovement(d.x, 0.25 + d.y * 0.3, d.z);
                    e.hurtMarked = true;
                }
                l.sendParticles(ParticleTypes.REVERSE_PORTAL, point.x, point.y, point.z, 40, 0.6, 0.6, 0.6, 0.05);
                play(sp, SoundEvents.EVOKER_CAST_SPELL, 1f, 0.6f);
            }
            case "darkness_mage_g" -> {
                if (!ready(sp, s, "Eclipse", "k", 1800)) return;
                for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(12),
                        e -> e != sp && e.isAlive() && !sp.isAlliedTo(e) && (e instanceof Enemy || e instanceof Player && sp.server.isPvpAllowed()))) {
                    effect(e, MobEffects.BLINDNESS, 100, 0);
                    if (e instanceof Player) effect(e, MobEffects.DARKNESS, 100, 0);
                }
                play(sp, SoundEvents.WARDEN_SONIC_CHARGE, 0.6f, 0.6f);
                puff(sp, ParticleTypes.SQUID_INK, 40, 1.5);
            }
            default -> {
            }
        }
    }

    private static final Map<UUID, Long> VEIN_MARKS = new HashMap<>();   // glowing vein outlines -> expiry
    private static final Map<UUID, UUID> VEIN_OWNER = new HashMap<>();   // vein outline -> the dwarf who sensed it
    private static final String VEIN_TAG = "heartforge_vein";

    /** Only the dwarf who used Faro de Veios receives its glowing markers. */
    public static boolean veinVisibleTo(Entity marker, ServerPlayer viewer) {
        UUID owner = VEIN_OWNER.get(marker.getUUID());
        return owner == null || owner.equals(viewer.getUUID());
    }

    /** Each kind of ore glows in its own colour. */
    private static int veinColor(String path) {
        if (path.contains("ancient_debris") || path.contains("netherite")) return 0xB0603A;
        if (path.contains("diamond")) return 0x4FF5E6;
        if (path.contains("emerald")) return 0x30E060;
        if (path.contains("gold")) return 0xFFD030;
        if (path.contains("lapis")) return 0x3A6AFF;
        if (path.contains("redstone")) return 0xFF2828;
        if (path.contains("iron")) return 0xE8B898;
        if (path.contains("copper")) return 0xE87838;
        if (path.contains("coal")) return 0x8A8A8A;
        if (path.contains("quartz")) return 0xFFFFFF;
        if (path.contains("silver")) return 0xC8DCF8;
        if (path.contains("tin") || path.contains("zinc") || path.contains("lead")) return 0x9FB4B4;
        return 0xD070FF;                                        // rarer, stranger veins
    }

    private static net.minecraft.nbt.ListTag floats(float... v) {
        net.minecraft.nbt.ListTag l = new net.minecraft.nbt.ListTag();
        for (float f : v) l.add(net.minecraft.nbt.FloatTag.valueOf(f));
        return l;
    }

    /** Faro de Veios: every ore within 10 blocks glows through the rock for 10 s, each kind in its colour. */
    private static void veins(ServerPlayer sp, ServerLevel l) {
        BlockPos c = sp.blockPosition();
        List<BlockPos> found = new ArrayList<>();
        for (BlockPos pos : BlockPos.betweenClosed(c.offset(-10, -10, -10), c.offset(10, 10, 10))) {
            BlockState st = l.getBlockState(pos);
            if (st.is(Tags.Blocks.ORES) || st.is(net.minecraft.world.level.block.Blocks.ANCIENT_DEBRIS)) found.add(pos.immutable());
        }
        play(sp, SoundEvents.STONE_HIT, 1f, 0.5f);
        play(sp, SoundEvents.AMETHYST_BLOCK_RESONATE, 0.9f, 0.6f);
        if (found.isEmpty()) {
            say(sp, "Faro de Veios: a pedra está calada.", ChatFormatting.GRAY);
            return;
        }
        found.sort(java.util.Comparator.comparingDouble(p -> p.distSqr(c)));
        long until = now(sp) + 200;
        int n = 0;
        for (BlockPos pos : found) {
            if (n >= 64) break;
            BlockState st = l.getBlockState(pos);
            net.minecraft.nbt.CompoundTag tag = new net.minecraft.nbt.CompoundTag();
            tag.putString("id", "minecraft:block_display");
            tag.put("block_state", net.minecraft.nbt.NbtUtils.writeBlockState(st));
            tag.putBoolean("Glowing", true);
            tag.putInt("glow_color_override", veinColor(BuiltInRegistries.BLOCK.getKey(st.getBlock()).getPath()));
            net.minecraft.nbt.ListTag tags = new net.minecraft.nbt.ListTag();
            tags.add(net.minecraft.nbt.StringTag.valueOf(VEIN_TAG));
            tag.put("Tags", tags);
            net.minecraft.nbt.CompoundTag tr = new net.minecraft.nbt.CompoundTag();   // tucked just inside the ore: only the glow shows
            tr.put("left_rotation", floats(0, 0, 0, 1));
            tr.put("right_rotation", floats(0, 0, 0, 1));
            tr.put("translation", floats(0.03f, 0.03f, 0.03f));
            tr.put("scale", floats(0.94f, 0.94f, 0.94f));
            tag.put("transformation", tr);
            Entity d = EntityType.loadEntityRecursive(tag, l, ent -> {
                ent.moveTo(pos.getX(), pos.getY(), pos.getZ(), 0f, 0f);
                return ent;
            });
            if (d == null) continue;
            VEIN_MARKS.put(d.getUUID(), until);
            VEIN_OWNER.put(d.getUUID(), sp.getUUID());
            l.addFreshEntity(d);
            n++;
        }
        say(sp, "Faro de Veios: os veios brilham através da pedra.", ChatFormatting.GOLD);
    }

    // ------------------------------------------------------------------ tick
    private static void tick(ServerPlayer sp, St s, long t) {
        if ("fallen_heart_g".equals(s.sig)) { FallenHeart.tick(sp); return; }
        ServerLevel l = sp.serverLevel();
        Vec3 pos = sp.position();
        boolean still = pos.distanceToSqr(s.lastPos) < 0.0004;
        s.stillTicks = still ? s.stillTicks + 1 : 0;
        s.lastPos = pos;
        if (sp.isOnFire()) s.fireBlockUntil = Math.max(s.fireBlockUntil, t + 200);
        switch (s.sig) {
            case "blazeling_g" -> {
                if (!s.holding || ++s.smeltClock % 20 != 0) return;
                ItemStack off = sp.getOffhandItem();
                if (off.isEmpty()) {
                    say(sp, "Fornalha Viva: ponha o que quer fundir na mão secundária.", ChatFormatting.GRAY);
                    s.holding = false;
                    return;
                }
                var r = l.getRecipeManager().getRecipeFor(RecipeType.SMELTING, new SingleRecipeInput(off), l);
                if (r.isEmpty()) {
                    say(sp, "Fornalha Viva: isso não se funde.", ChatFormatting.GRAY);
                    s.holding = false;
                    return;
                }
                if (sp.getFoodData().getFoodLevel() <= 6) {
                    say(sp, "Fornalha Viva: fome demais para manter o fogo.", ChatFormatting.GRAY);
                    s.holding = false;
                    return;
                }
                ItemStack out = r.get().value().getResultItem(l.registryAccess()).copy();
                off.shrink(1);
                ItemHandlerHelper.giveItemToPlayer(sp, out);
                sp.causeFoodExhaustion(2.0f);
                l.sendParticles(ParticleTypes.FLAME, sp.getX(), sp.getY() + 1.0, sp.getZ(), 6, 0.25, 0.3, 0.25, 0.01);
                play(sp, SoundEvents.FURNACE_FIRE_CRACKLE, 1f, 1f);
            }
            case "sylvan" -> {
                if (t % 80 != 0 || s.stillTicks < 60 || sp.getHealth() >= sp.getMaxHealth()) return;
                BlockState below = l.getBlockState(sp.blockPosition().below());
                if (below.is(BlockTags.DIRT) || below.is(net.minecraft.world.level.block.Blocks.MOSS_BLOCK)) {
                    sp.heal(2f);
                    l.sendParticles(ParticleTypes.HAPPY_VILLAGER, sp.getX(), sp.getY() + 0.2, sp.getZ(), 4, 0.3, 0.1, 0.3, 0);
                }
            }
            case "troll_g" -> {
                if (t % 20 == 0) {                        // troll blood: poison and wither run twice as fast
                    for (var eff : List.of(MobEffects.POISON, MobEffects.WITHER)) {
                        MobEffectInstance cur = sp.getEffect(eff);
                        if (cur == null || cur.isInfiniteDuration() || cur.getDuration() <= 20) continue;
                        sp.removeEffect(eff);
                        sp.addEffect(new MobEffectInstance(eff, cur.getDuration() - 20, cur.getAmplifier(), cur.isAmbient(), cur.isVisible(), cur.showIcon()));
                    }
                }
                if (t < s.stoneUntil && t % 5 == 0) {
                    l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK,
                            net.minecraft.world.level.block.Blocks.STONE.defaultBlockState()), sp.getX(), sp.getY() + 1, sp.getZ(), 4, 0.3, 0.5, 0.3, 0);
                }
                if (t % 60 != 0 || t - s.lastHurt < 100 || t < s.fireBlockUntil || sp.getHealth() >= sp.getMaxHealth()
                        || sp.getFoodData().getFoodLevel() <= 0) return;
                sp.heal(2f);
                sp.causeFoodExhaustion(3f);               // new flesh is paid for in hunger
                l.sendParticles(ParticleTypes.HAPPY_VILLAGER, sp.getX(), sp.getY() + 1.2, sp.getZ(), 2, 0.3, 0.3, 0.3, 0);
            }
            case "lich_g" -> {
                if (s.plates <= 0) return;
                if (t > s.platesUntil) {
                    s.plates = 0;
                    play(sp, SoundEvents.BONE_BLOCK_BREAK, 0.8f, 0.6f);
                    return;
                }
                if (t % 2 != 0) return;
                for (int i = 0; i < s.plates; i++) {      // the plates orbit the body
                    double a = t * 0.18 + i * Math.PI * 2 / s.plates;
                    l.sendParticles(BONE_BIT, sp.getX() + Math.cos(a) * 0.95, sp.getY() + 1.0 + Math.sin(t * 0.1 + i) * 0.25,
                            sp.getZ() + Math.sin(a) * 0.95, 1, 0, 0, 0, 0);
                }
            }
            case "sculkborn" -> {
                if (s.stillTicks == 40 && sp.isShiftKeyDown()) play(sp, SoundEvents.SCULK_CLICKING, 0.7f, 1f);
                if (t % 20 != 0 || s.stillTicks < 40 || !sp.isShiftKeyDown()) return;
                for (Mob m : l.getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(16),
                        m -> m instanceof Enemy && m.isAlive() && m.getDeltaMovement().horizontalDistanceSqr() > 1.0E-4)) {
                    effect(m, MobEffects.GLOWING, 30, 0);
                }
            }
            case "dwarf" -> {
                if (t % 20 == 0 && sp.getY() < 50 && !l.canSeeSky(sp.blockPosition().above())) {
                    sp.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED, 50, 0, true, false, true));
                }
            }
            case "fire_mage" -> {
                if (t % 20 != 0) return;
                boolean near = sp.isOnFire() || sp.isInLava() || l.getBlockStates(sp.getBoundingBox().inflate(4)).anyMatch(b ->
                        b.is(BlockTags.FIRE) || b.getFluidState().is(net.minecraft.tags.FluidTags.LAVA)
                                || b.is(BlockTags.CAMPFIRES) && b.getValue(net.minecraft.world.level.block.CampfireBlock.LIT));
                mana(sp, FIRE_MANA, near);
            }
            case "wraith" -> {
                if (t % 20 != 0) return;
                for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(12),
                        e -> e != sp && e.isAlive() && !(e instanceof Player) && e.getHealth() < e.getMaxHealth() * 0.3f)) {
                    effect(e, MobEffects.GLOWING, 30, 0);
                }
            }
            case "strider" -> {
                if (t % 40 == 0 && sp.isInLava()) sp.getFoodData().eat(1, 0.1f);
            }
            case "enderite" -> {
                if (t % 40 == 0 && l.dimension() == Level.END) effect(sp, MobEffects.REGENERATION, 60, 0);
            }
            case "gorgon" -> {
                if (t % 10 != 0) return;
                for (Mob m : l.getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(12), m -> m.getTarget() == sp)) {
                    effect(m, MobEffects.MOVEMENT_SLOWDOWN, 20, 0);
                    if (isBoss(m) || !m.hasLineOfSight(sp)) continue;
                    long[] g = GAZE.computeIfAbsent(m.getUUID(), u -> new long[2]);
                    if (t - g[1] > 20) g[0] = 0;          // looked away: the stare starts over
                    g[1] = t;
                    if (++g[0] >= 10) {                   // 5 s of staring: stone
                        g[0] = -10;
                        m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 9, false, false, true));
                        m.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 40, 4, false, false, true));
                        m.getNavigation().stop();
                        m.setDeltaMovement(Vec3.ZERO);
                        l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK,
                                net.minecraft.world.level.block.Blocks.STONE.defaultBlockState()), m.getX(), m.getY() + m.getBbHeight() / 2, m.getZ(), 30, 0.3, 0.5, 0.3, 0);
                        l.playSound(null, m.blockPosition(), SoundEvents.STONE_PLACE, SoundSource.PLAYERS, 1f, 0.6f);
                    }
                }
            }
            case "monster_tamer" -> {
                if (t % 40 != 0) return;
                for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(16),
                        e -> e instanceof OwnableEntity o && sp.getUUID().equals(o.getOwnerUUID()))) {
                    effect(e, MobEffects.DAMAGE_BOOST, 60, 0);
                    effect(e, MobEffects.DAMAGE_RESISTANCE, 60, 0);
                }
            }
            case "water_mage" -> {
                if (sp.isOnFire() && !sp.isInLava() && !onCooldown(sp, s, "p")) {   // a body of water puts the fire out
                    s.cd.put("p", t + 400);
                    sp.clearFire();
                    l.sendParticles(ParticleTypes.CLOUD, sp.getX(), sp.getY() + 1, sp.getZ(), 20, 0.4, 0.6, 0.4, 0.03);
                    play(sp, SoundEvents.FIRE_EXTINGUISH, 1f, 1.2f);
                }
                if (t % 20 != 0) return;
                mana(sp, WATER_MANA, sp.isInWaterRainOrBubble());
            }
            case "windwalker" -> {
                if (t % 20 != 0) return;
                AttributeInstance inst = sp.getAttribute(Attributes.MOVEMENT_SPEED);
                if (inst == null) return;
                double cur = inst.getModifier(WIND_SPEED) == null ? 0 : inst.getModifier(WIND_SPEED).amount();
                double next = sp.isSprinting() ? Math.min(0.20, cur + 0.02) : 0;
                if (next != cur) {
                    inst.removeModifier(WIND_SPEED);
                    if (next > 0) inst.addTransientModifier(new AttributeModifier(WIND_SPEED, next, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
                }
            }
            case "tiny" -> {
                if (s.stillTicks == 40 && sp.isShiftKeyDown()) {
                    for (Mob m : l.getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(24), m -> m.getTarget() == sp)) m.setTarget(null);
                    say(sp, "Esconderijo: ninguém te vê.", ChatFormatting.GRAY);
                }
            }
            case "warden" -> {
                if (s.rage < 0) s.rage = 0;
                if (s.rage != s.lastRage) {
                    int cur = OriginsCompat.resource(sp, WARDEN_RAGE, s.rage);
                    if (cur != s.rage) OriginsCompat.changeResource(sp, WARDEN_RAGE, s.rage - cur);
                    s.lastRage = s.rage;
                }
            }
            default -> {
            }
        }
    }

    /** +50% Iron's Spells mana regeneration while the condition holds. */
    private static void mana(ServerPlayer sp, ResourceLocation id, boolean on) {
        var attr = BuiltInRegistries.ATTRIBUTE.getHolder(ResourceLocation.parse("irons_spellbooks:mana_regen"));
        if (attr.isEmpty()) return;
        AttributeInstance inst = sp.getAttribute(attr.get());
        if (inst == null) return;
        if (on && !inst.hasModifier(id)) inst.addTransientModifier(new AttributeModifier(id, 0.5, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        if (!on && inst.hasModifier(id)) inst.removeModifier(id);
    }

    // ------------------------------------------------------------------ events
    private static void onDamage(LivingIncomingDamageEvent e) {
        LivingEntity victim = e.getEntity();
        var src = e.getSource();
        // --- the victim is a signature holder
        if (victim instanceof ServerPlayer sp) {
            St s = st(sp);
            long t = now(sp);
            boolean unstoppable = src.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY);
            if (t < s.ghostUntil && !unstoppable) {          // wraith mist: nothing lands
                e.setCanceled(true);
                return;
            }
            if (s.plates > 0 && t <= s.platesUntil && !unstoppable
                    && (src.getEntity() != null || src.getDirectEntity() != null || src.is(net.minecraft.tags.DamageTypeTags.IS_EXPLOSION))) {
                e.setCanceled(true);                         // a bone plate takes the hit
                if (t - s.plateGuard < 10) return;           // same blow (or a flurry): the plate already broke for it
                s.plateGuard = t;
                s.plates--;
                ServerLevel l = sp.serverLevel();
                l.sendParticles(BONE_BIT, sp.getX(), sp.getY() + 1, sp.getZ(), 18, 0.4, 0.4, 0.4, 0.2);
                play(sp, SoundEvents.BONE_BLOCK_BREAK, 1f, 1.2f);
                play(sp, SoundEvents.SKELETON_HURT, 0.6f, 0.6f);
                if (src.getEntity() instanceof LivingEntity att && att != sp && att.distanceTo(sp) < 8) {
                    att.hurt(sp.damageSources().thorns(sp), 2f);
                    effect(att, MobEffects.MOVEMENT_SLOWDOWN, 40, 0);
                    l.sendParticles(BONE_BIT, att.getX(), att.getY() + att.getBbHeight() / 2, att.getZ(), 10, 0.3, 0.3, 0.3, 0.1);
                }
                say(sp, s.plates > 0 ? "Armadura de Ossos: " + s.plates + " placa" + (s.plates == 1 ? "" : "s") : "Armadura de Ossos: a última placa se partiu.",
                        ChatFormatting.WHITE);
                return;
            }
            s.lastHurt = t;
            float after = sp.getHealth() - e.getAmount();
            switch (s.sig) {
                case "troll_g" -> {
                    if (after < sp.getMaxHealth() * 0.3f && after > 0 && !onCooldown(sp, s, "p")) {
                        s.cd.put("p", t + 1800);
                        s.stoneUntil = t + 100;
                        effect(sp, MobEffects.DAMAGE_RESISTANCE, 100, 2);
                        effect(sp, MobEffects.MOVEMENT_SLOWDOWN, 100, 2);
                        play(sp, SoundEvents.STONE_PLACE, 1f, 0.5f);
                        play(sp, SoundEvents.RAVAGER_STUNNED, 0.6f, 0.6f);
                        say(sp, "Pele de Pedra: a sua pele endurece.", ChatFormatting.GRAY);
                    }
                }
                case "vampire" -> {
                    if (after < sp.getMaxHealth() * 0.3f && after > 0 && sp.level().isNight() && !onCooldown(sp, s, "p")) {
                        s.cd.put("p", t + 1800);
                        s.veilUntil = t + 60;
                        effect(sp, MobEffects.INVISIBILITY, 60, 0);
                        effect(sp, MobEffects.MOVEMENT_SPEED, 60, 1);
                        for (Mob m : sp.serverLevel().getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(24), m -> m.getTarget() == sp)) m.setTarget(null);
                        puff(sp, ParticleTypes.LARGE_SMOKE, 30, 0.5);
                        play(sp, SoundEvents.BAT_TAKEOFF, 1f, 0.7f);
                        say(sp, "Forma de Névoa.", ChatFormatting.DARK_RED);
                    }
                }
                case "wraith" -> {
                    if (after < 6f && !unstoppable && !onCooldown(sp, s, "p")) {
                        s.cd.put("p", t + 2400);
                        s.ghostUntil = t + 40;
                        e.setCanceled(true);
                        effect(sp, MobEffects.INVISIBILITY, 40, 0);
                        for (Mob m : sp.serverLevel().getEntitiesOfClass(Mob.class, sp.getBoundingBox().inflate(16), m -> m.getTarget() == sp)) m.setTarget(null);
                        puff(sp, ParticleTypes.SOUL, 25, 0.5);
                        play(sp, SoundEvents.VEX_CHARGE, 1f, 0.5f);
                        say(sp, "Forma Espectral: você se desfaz em névoa.", ChatFormatting.DARK_AQUA);
                        return;
                    }
                }
                case "sporeling" -> {
                    if (src.getEntity() instanceof LivingEntity att && src.getDirectEntity() == att && !onCooldown(sp, s, "p")) {
                        s.cd.put("p", t + 200);
                        ServerLevel l = sp.serverLevel();
                        for (LivingEntity o : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(3),
                                o -> o != sp && o.isAlive() && !sp.isAlliedTo(o) && (!(o instanceof Player) || sp.server.isPvpAllowed()))) {
                            effect(o, MobEffects.POISON, 80, 0);
                            effect(o, MobEffects.CONFUSION, 80, 0);
                        }
                        l.sendParticles(ParticleTypes.SPORE_BLOSSOM_AIR, sp.getX(), sp.getY() + 1, sp.getZ(), 40, 1.5, 0.8, 1.5, 0.02);
                        l.sendParticles(ParticleTypes.CRIMSON_SPORE, sp.getX(), sp.getY() + 1, sp.getZ(), 40, 1.5, 0.8, 1.5, 0.02);
                        play(sp, SoundEvents.MOSS_BREAK, 1f, 0.6f);
                    }
                }
                case "revenant" -> {
                    if (src.getEntity() instanceof LivingEntity att && att != sp) {
                        s.grudge.entrySet().removeIf(en -> en.getValue() < t);
                        s.grudge.put(att.getUUID(), t + 300);
                        effect(att, MobEffects.GLOWING, 300, 0);
                    }
                }
                case "shulk" -> {
                    if (sp.getHealth() - e.getAmount() < sp.getMaxHealth() * 0.3f && sp.getHealth() - e.getAmount() > 0 && !onCooldown(sp, s, "p")) {
                        s.cd.put("p", t + 1200);
                        for (int i = 0; i < 16; i++) {
                            double x = sp.getX() + (sp.getRandom().nextDouble() - 0.5) * 16, z = sp.getZ() + (sp.getRandom().nextDouble() - 0.5) * 16;
                            double y = Mth_clamp(sp.getY() + sp.getRandom().nextInt(8) - 4, sp.level().getMinBuildHeight(), sp.level().getMaxBuildHeight() - 1);
                            if (sp.randomTeleport(x, y, z, true)) break;
                        }
                        effect(sp, MobEffects.DAMAGE_RESISTANCE, 60, 1);
                        play(sp, SoundEvents.SHULKER_TELEPORT, 1f, 1f);
                    }
                }
                case "warden" -> s.rage = Math.min(100, Math.max(0, s.rage) + Math.round(Math.min(e.getAmount() * 6f, 30f)));
                case "golden_body" -> {
                    s.recentHits.addLast(t);
                    while (!s.recentHits.isEmpty() && t - s.recentHits.peekFirst() > 100) s.recentHits.removeFirst();
                    if (s.recentHits.size() >= 3 && !onCooldown(sp, s, "p")) {
                        s.cd.put("p", t + 600);
                        s.recentHits.clear();
                        effect(sp, MobEffects.ABSORPTION, 120, 1);
                        play(sp, SoundEvents.BELL_BLOCK, 1f, 1.2f);
                    }
                }
                case "iron_monk" -> {
                    if (sp.isShiftKeyDown() && src.getEntity() instanceof LivingEntity att && att != sp && sp.getRandom().nextFloat() < 0.3f) {
                        att.hurt(sp.damageSources().thorns(sp), e.getAmount() * 0.5f);
                        play(sp, SoundEvents.SHIELD_BLOCK, 1f, 1.3f);
                    }
                }
                case "breeze" -> {
                    if (src.getDirectEntity() instanceof LivingEntity att && att == src.getEntity() && sp.getRandom().nextFloat() < 0.25f) {
                        att.knockback(1.6, sp.getX() - att.getX(), sp.getZ() - att.getZ());
                        att.setDeltaMovement(att.getDeltaMovement().add(0, 0.35, 0));
                        att.hurtMarked = true;
                        play(sp, SoundEvents.BREEZE_WIND_CHARGE_BURST.value(), 1f, 1.2f);
                    }
                }
                default -> {
                }
            }
        }
        // --- hexed by a hag: everyone hits it harder
        Long hexed = HEX.get(victim.getUUID());
        if (hexed != null && hexed > victim.level().getGameTime()) {
            e.setAmount(e.getAmount() * 1.25f);
            if (victim.level() instanceof ServerLevel hl && victim.tickCount % 4 == 0) {
                hl.sendParticles(ParticleTypes.WITCH, victim.getX(), victim.getY() + victim.getBbHeight() * 0.6, victim.getZ(), 4, 0.25, 0.3, 0.25, 0.02);
            }
        }
        // --- the attacker is a signature holder
        if (!(src.getEntity() instanceof ServerPlayer sp) || victim == sp) return;
        St s = st(sp);
        long t = now(sp);
        boolean melee = src.getDirectEntity() == sp;
        float amount = e.getAmount();
        switch (s.sig) {
            case "elf" -> {
                if (src.getDirectEntity() instanceof AbstractArrow arrow && arrow.isCritArrow() && sp.distanceTo(victim) > 15) amount *= 1.25f;
            }
            case "abyssal" -> {
                if (melee && sp.isInWater()) {
                    effect(victim, MobEffects.MOVEMENT_SLOWDOWN, 60, 1);
                    effect(victim, MobEffects.WEAKNESS, 60, 0);
                }
            }
            case "kraken" -> {
                if (melee && sp.isInWater() && !isBoss(victim)) {
                    Vec3 d = sp.position().subtract(victim.position()).normalize().scale(0.7);
                    victim.setDeltaMovement(d.x, d.y * 0.5 + 0.1, d.z);
                    victim.hurtMarked = true;
                }
            }
            case "umbral" -> {
                if (melee && t >= s.umbralReady && sp.level().getMaxLocalRawBrightness(sp.blockPosition()) <= 4) {
                    s.umbralReady = t + 160;
                    amount *= 1.6f;
                    puff(victim, ParticleTypes.SQUID_INK, 10, 0.3);
                }
            }
            case "frostborn" -> {
                if (melee && victim.canFreeze()) victim.setTicksFrozen(Math.min(victim.getTicksRequiredToFreeze() + 60, victim.getTicksFrozen() + 60));
            }
            case "warden" -> {
                if (melee && s.rage >= 100) {
                    s.rage = 0;
                    amount *= 2f;
                    effect(victim, victim instanceof Player ? MobEffects.DARKNESS : MobEffects.BLINDNESS, 100, 0);
                    play(sp, SoundEvents.WARDEN_ROAR, 0.8f, 1f);
                }
            }
            case "vampire" -> {
                if (melee && sp.level().isNight()) sp.heal(amount * 0.10f);
            }
            case "fire_mage" -> {
                if (melee && !victim.fireImmune()) {
                    if (victim.isOnFire() && ++s.burnHits >= 3) {   // the fire bursts
                        s.burnHits = 0;
                        amount += 3f;
                        ServerLevel l = sp.serverLevel();
                        for (LivingEntity o : l.getEntitiesOfClass(LivingEntity.class, victim.getBoundingBox().inflate(2.5),
                                o -> o != sp && o != victim && o.isAlive() && !sp.isAlliedTo(o) && !o.fireImmune()
                                        && (!(o instanceof Player) || sp.server.isPvpAllowed()))) {
                            o.hurt(sp.damageSources().inFire(), 3f);
                            o.igniteForSeconds(3);
                        }
                        l.sendParticles(ParticleTypes.FLAME, victim.getX(), victim.getY() + victim.getBbHeight() / 2, victim.getZ(), 40, 0.2, 0.2, 0.2, 0.18);
                        l.sendParticles(ParticleTypes.LAVA, victim.getX(), victim.getY() + victim.getBbHeight() / 2, victim.getZ(), 8, 0.3, 0.3, 0.3, 0);
                        play(victim, SoundEvents.BLAZE_SHOOT, 1f, 0.7f);
                    } else if (!victim.isOnFire()) {
                        s.burnHits = 0;
                    }
                    victim.igniteForSeconds(3);
                }
            }
            case "water_mage" -> {
                if (victim.fireImmune()) amount *= 1.5f;
            }
            case "goblin" -> {
                Vec3 facing = victim.getLookAngle().multiply(1, 0, 1), toMe = sp.position().subtract(victim.position()).multiply(1, 0, 1);
                if (melee && facing.lengthSqr() > 1.0E-4 && toMe.lengthSqr() > 1.0E-4 && facing.normalize().dot(toMe.normalize()) < -0.35) {
                    amount *= 1.4f;
                    if (sp.level() instanceof ServerLevel l) l.sendParticles(ParticleTypes.CRIT, victim.getX(), victim.getY() + victim.getBbHeight() * 0.7, victim.getZ(), 10, 0.2, 0.2, 0.2, 0.2);
                    play(sp, SoundEvents.PLAYER_ATTACK_CRIT, 0.8f, 1.3f);
                }
            }
            case "revenant" -> {
                Long until = s.grudge.get(victim.getUUID());
                if (until != null && until >= t) amount *= 1.2f;
            }
            case "arachnid" -> {
                if (melee && !isBoss(victim) && sp.getRandom().nextFloat() < 0.15f) {
                    effect(victim, MobEffects.MOVEMENT_SLOWDOWN, 40, 3);
                    if (sp.level() instanceof ServerLevel l) l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK,
                            net.minecraft.world.level.block.Blocks.COBWEB.defaultBlockState()), victim.getX(), victim.getY() + 0.5, victim.getZ(), 20, 0.3, 0.4, 0.3, 0);
                    play(victim, SoundEvents.SPIDER_STEP, 1f, 1.4f);
                }
            }
            case "wraith" -> {
                if (melee) {
                    effect(victim, MobEffects.MOVEMENT_SLOWDOWN, 40, 0);
                    effect(victim, MobEffects.WEAKNESS, 40, 0);
                }
            }
            case "asura" -> {
                if (melee && ++s.attackCount % 5 == 0) {
                    float splash = amount * 0.6f;
                    for (LivingEntity o : sp.level().getEntitiesOfClass(LivingEntity.class, victim.getBoundingBox().inflate(3),
                            o -> o != sp && o != victim && o.isAlive() && !sp.isAlliedTo(o) && !(o instanceof Player))) {
                        o.hurt(sp.damageSources().playerAttack(sp), splash);
                    }
                    play(sp, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 0.6f);
                }
            }
            case "qi_cultivator" -> {
                if (melee && ++s.attackCount % 6 == 0) {
                    effect(victim, MobEffects.MOVEMENT_SLOWDOWN, 20, 4);
                    effect(victim, MobEffects.WEAKNESS, 20, 1);
                    play(sp, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1f, 0.6f);
                }
            }
            case "enderite" -> {
                if (sp.level().dimension() == Level.END) amount *= 1.25f;
            }
            case "sword_immortal" -> {
                if (melee && sp.getMainHandItem().is(ItemTags.SWORDS)) {
                    s.swordStacks.removeIf(until -> until < t);
                    amount *= 1f + 0.02f * Math.min(10, s.swordStacks.size());
                }
            }
            default -> {
            }
        }
        if (amount != e.getAmount()) e.setAmount(amount);
    }

    private static double Mth_clamp(double v, double lo, double hi) {
        return Math.max(lo, Math.min(hi, v));
    }

    private static void onTarget(LivingChangeTargetEvent e) {
        if (!(e.getNewAboutToBeSetTarget() instanceof ServerPlayer sp)) return;
        LivingEntity mob = e.getEntity();
        St s = STATES.get(sp.getUUID());
        if (s == null) return;
        long t = now(sp);
        Long trance = TRANCE.get(mob.getUUID());
        if (trance != null && trance > t) {
            e.setCanceled(true);
            return;
        }
        switch (s.sig) {
            case "phantom_g", "vampire" -> {
                if (t < s.veilUntil) e.setCanceled(true);
            }
            case "wraith" -> {
                if (t < s.ghostUntil) e.setCanceled(true);
            }
            case "feline" -> {
                if (sp.isShiftKeyDown() && mob.distanceTo(sp) > 4) e.setCanceled(true);
            }
            case "tiny" -> {
                if (sp.isShiftKeyDown() && s.stillTicks >= 40 && mob.getLastHurtByMob() != sp) e.setCanceled(true);
            }
            case "hag_g" -> {
                if (mob instanceof net.minecraft.world.entity.monster.Witch && mob.getLastHurtByMob() != sp) e.setCanceled(true);
            }
            case "necromancer" -> {
                if (mob.getType().is(EntityTypeTags.UNDEAD) && mob.getLastHurtByMob() != sp && !isBoss(mob)) e.setCanceled(true);
            }
            case "arachnid" -> {
                if (mob.distanceTo(sp) <= 20 && !(mob instanceof Mob m && m.getTarget() == sp)) {
                    effect(mob, MobEffects.GLOWING, 80, 0);
                    sp.playNotifySound(SoundEvents.SPIDER_AMBIENT, SoundSource.PLAYERS, 0.6f, 1.6f);
                }
            }
            default -> {
            }
        }
    }

    private static void onDeath(LivingDeathEvent e) {
        // the dead one is a signature holder: second chances
        if (e.getEntity() instanceof ServerPlayer sp) {
            St s = st(sp);
            long t = now(sp);
            switch (s.sig) {
                case "cinderborn" -> {
                    if (onCooldown(sp, s, "p")) return;
                    s.cd.put("p", t + 18000);
                    e.setCanceled(true);
                    sp.setHealth(12f);
                    sp.invulnerableTime = 40;
                    sp.clearFire();
                    ServerLevel l = sp.serverLevel();
                    for (LivingEntity o : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(4), o -> o != sp && o.isAlive() && !sp.isAlliedTo(o))) {
                        o.hurt(sp.damageSources().inFire(), 6f);
                        if (!o.fireImmune()) o.igniteForSeconds(5);
                    }
                    l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, sp.getX(), sp.getY() + 1, sp.getZ(), 1, 0, 0, 0, 0);
                    l.sendParticles(ParticleTypes.LAVA, sp.getX(), sp.getY() + 1, sp.getZ(), 30, 1.5, 0.8, 1.5, 0);
                    play(sp, SoundEvents.GENERIC_EXPLODE.value(), 1f, 0.8f);
                    play(sp, SoundEvents.BLAZE_SHOOT, 1f, 0.5f);
                    sp.sendSystemMessage(Component.literal("Você renasce das próprias cinzas.").withStyle(ChatFormatting.GOLD));
                    return;
                }
                case "skeleton" -> {
                    if (onCooldown(sp, s, "p") || countItem(sp, Items.BONE) < 3) return;
                    s.cd.put("p", t + 9600);
                    take(sp, Items.BONE, 3);
                    e.setCanceled(true);
                    sp.setHealth(8f);
                    sp.invulnerableTime = 40;
                    puff(sp, ParticleTypes.WHITE_ASH, 40, 0.6);
                    play(sp, SoundEvents.SKELETON_HURT, 1f, 0.5f);
                    sp.sendSystemMessage(Component.literal("Seus ossos se remontam.").withStyle(ChatFormatting.GRAY));
                    return;
                }
                default -> {
                }
            }
        }
        // the killer is a signature holder
        if (e.getSource().getEntity() instanceof ServerPlayer sp && e.getEntity() != sp) {
            St s = st(sp);
            switch (s.sig) {
                case "revenant" -> {
                    sp.heal(2f);
                    sp.getFoodData().eat(1, 0.2f);
                }
                case "vampire" -> {
                    if (sp.level().isNight() && !e.getEntity().getType().is(EntityTypeTags.UNDEAD)) sp.getFoodData().eat(2, 0.3f);
                }
                case "sword_immortal" -> {
                    if (sp.getMainHandItem().is(ItemTags.SWORDS)) {
                        long t = now(sp);
                        s.swordStacks.removeIf(until -> until < t);
                        if (s.swordStacks.size() < 10) s.swordStacks.add(t + 1200);
                        else {
                            s.swordStacks.remove(0);
                            s.swordStacks.add(t + 1200);
                        }
                    }
                }
                default -> {
                }
            }
        }
    }

    private static void onDrops(LivingDropsEvent e) {
        if (e.getSource().getEntity() instanceof ServerPlayer lich && is(lich, "lich_g") && e.getEntity().getType().is(EntityTypeTags.UNDEAD)
                && lich.getRandom().nextFloat() < 0.5f) {
            LivingEntity dead = e.getEntity();
            e.getDrops().add(new ItemEntity(dead.level(), dead.getX(), dead.getY() + 0.5, dead.getZ(), new ItemStack(Items.BONE)));
        }
        if (!(e.getSource().getEntity() instanceof ServerPlayer sp) || !is(sp, "goblin") || e.getDrops().isEmpty()) return;
        if (sp.getRandom().nextFloat() >= 0.2f) return;
        ItemEntity pick = new ArrayList<>(e.getDrops()).get(sp.getRandom().nextInt(e.getDrops().size()));
        ItemStack extra = pick.getItem().copyWithCount(1);
        e.getDrops().add(new ItemEntity(pick.level(), pick.getX(), pick.getY(), pick.getZ(), extra));
    }

    private static void onBreak(BlockEvent.BreakEvent e) {
        if (!(e.getPlayer() instanceof ServerPlayer sp) || !(e.getLevel() instanceof ServerLevel l)) return;
        BlockState st = e.getState();
        BlockPos pos = e.getPos();
        String sig = sig(sp);
        if (sig.equals("caveborn") && (st.is(BlockTags.BASE_STONE_OVERWORLD) || st.is(BlockTags.DEEPSLATE_ORE_REPLACEABLES))
                && sp.getRandom().nextFloat() < 0.03f) {
            float r = sp.getRandom().nextFloat();
            Item nug = r < 0.45f ? Items.IRON_NUGGET : r < 0.75f ? Items.GOLD_NUGGET
                    : BuiltInRegistries.ITEM.getOptional(ResourceLocation.parse("create:copper_nugget")).orElse(Items.RAW_COPPER);
            l.addFreshEntity(new ItemEntity(l, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, new ItemStack(nug)));
            l.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.BLOCKS, 0.6f, 1.6f);
        }
        if (sig.equals("verdant") && st.getBlock() instanceof CropBlock crop && crop.isMaxAge(st)) {
            if (sp.getRandom().nextFloat() < 0.30f) {
                var drops = net.minecraft.world.level.block.Block.getDrops(st, l, pos, null, sp, sp.getMainHandItem());
                if (!drops.isEmpty()) l.addFreshEntity(new ItemEntity(l, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, drops.get(0).copy()));
            }
            BlockState young = crop.getStateForAge(0);
            l.getServer().tell(new TickTask(l.getServer().getTickCount() + 1, () -> {
                if (l.getBlockState(pos).isAir() && young.canSurvive(l, pos)) l.setBlockAndUpdate(pos, young);
            }));
        }
    }

    private static void onConsume(LivingEntityUseItemEvent.Finish e) {
        if (!(e.getEntity() instanceof ServerPlayer sp)) return;
        String sig = sig(sp);
        ItemStack used = e.getItem();
        if (sig.equals("hag_g")) {
            PotionContents pc = used.get(DataComponents.POTION_CONTENTS);
            if (pc == null) return;
            boolean shared = false;
            for (MobEffectInstance fx : pc.getAllEffects()) {
                MobEffectInstance cur = sp.getEffect(fx.getEffect());
                if (cur == null || cur.getDuration() <= 1 || cur.isInfiniteDuration()) continue;
                int longer = (int) (cur.getDuration() * 1.5f);
                sp.addEffect(new MobEffectInstance(fx.getEffect(), longer, cur.getAmplifier(), cur.isAmbient(), cur.isVisible(), cur.showIcon()));
                for (ServerPlayer ally : alliesAround(sp, 4)) {      // the brew splashes on the coven
                    if (ally == sp) continue;
                    ally.addEffect(new MobEffectInstance(fx.getEffect(), longer / 2, cur.getAmplifier(), cur.isAmbient(), cur.isVisible(), cur.showIcon()));
                    shared = true;
                }
            }
            if (shared) {
                sp.serverLevel().sendParticles(ParticleTypes.SPLASH, sp.getX(), sp.getY() + 1, sp.getZ(), 30, 1.5, 0.5, 1.5, 0.1);
                play(sp, SoundEvents.SPLASH_POTION_BREAK, 0.7f, 1.2f);
            }
        }
        if (sig.equals("ogre_g") && (used.is(Items.ROTTEN_FLESH) || used.is(net.minecraft.tags.ItemTags.MEAT))) {
            sp.removeEffect(MobEffects.HUNGER);   // an ogre's stomach takes anything
        }
        if (sig.equals("sporeling")) {
            String id = BuiltInRegistries.ITEM.getKey(used.getItem()).getPath();
            if (id.contains("mushroom") || id.contains("fungus") || id.contains("suspicious_stew")) effect(sp, MobEffects.REGENERATION, 160, 1);
        }
    }

    private static void onFall(LivingFallEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer sp) || !is(sp, "earth_mage") || e.getDistance() < 4) return;
        ServerLevel l = sp.serverLevel();
        float dmg = Math.min(10f, e.getDistance() * 0.5f);
        for (LivingEntity o : l.getEntitiesOfClass(LivingEntity.class, sp.getBoundingBox().inflate(4),
                o -> o != sp && o.isAlive() && !sp.isAlliedTo(o) && (o instanceof Enemy || o instanceof Player && sp.server.isPvpAllowed()))) {
            o.hurt(sp.damageSources().playerAttack(sp), dmg);
            o.setDeltaMovement(o.getDeltaMovement().add(0, 0.4, 0));
            o.hurtMarked = true;
        }
        l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, l.getBlockState(sp.blockPosition().below())),
                sp.getX(), sp.getY(), sp.getZ(), 40, 1.5, 0.1, 1.5, 0.1);
        play(sp, SoundEvents.GENERIC_EXPLODE.value(), 0.5f, 1.4f);
    }

    private static void onProjectile(ProjectileImpactEvent e) {
        if (BOULDERS.remove(e.getProjectile().getUUID()) != null && e.getProjectile().getOwner() instanceof ServerPlayer troll
                && e.getProjectile().level() instanceof ServerLevel l) {
            boulder(troll, l, e.getProjectile(), e.getRayTraceResult());
            e.setCanceled(true);   // the snowball's own (empty) hit does not run; the rock is already gone
            return;
        }
        if (!(e.getRayTraceResult() instanceof EntityHitResult hit) || !(hit.getEntity() instanceof ServerPlayer sp)) return;
        if (is(sp, "enderite")) {
            if (sp.getRandom().nextFloat() >= 0.25f) return;
            Vec3 side = e.getProjectile().getDeltaMovement().cross(new Vec3(0, 1, 0));
            if (side.lengthSqr() < 1.0E-4) side = new Vec3(1, 0, 0);
            side = side.normalize().scale((sp.getRandom().nextBoolean() ? 1 : -1) * (2 + sp.getRandom().nextDouble() * 2));
            if (sp.randomTeleport(sp.getX() + side.x, sp.getY(), sp.getZ() + side.z, true)) {
                e.setCanceled(true);
                play(sp, SoundEvents.ENDERMAN_TELEPORT, 0.8f, 1.4f);
            }
            return;
        }
        if (!is(sp, "slime")) return;
        if (sp.getRandom().nextFloat() >= 0.25f) return;
        Projectile proj = e.getProjectile();
        e.setCanceled(true);
        proj.setDeltaMovement(proj.getDeltaMovement().scale(-0.4));
        proj.hurtMarked = true;
        play(sp, SoundEvents.SLIME_JUMP, 1f, 1.2f);
    }

    /** Troll boulder: a heavy hit on whoever it strikes, and a shower of rock around the impact. */
    private static void boulder(ServerPlayer troll, ServerLevel l, Projectile rock, net.minecraft.world.phys.HitResult hit) {
        int tier = TierData.get(troll.server).tier();
        float direct = 5f + 0.5f * (tier - 1), splash = 2.5f + 0.25f * (tier - 1);
        Vec3 at = hit.getLocation();
        LivingEntity struck = hit instanceof EntityHitResult eh && eh.getEntity() instanceof LivingEntity le && le != troll ? le : null;
        if (struck != null && !troll.isAlliedTo(struck) && (!(struck instanceof Player) || troll.server.isPvpAllowed())) {
            struck.hurt(troll.damageSources().thrown(rock, troll), direct);
            effect(struck, MobEffects.MOVEMENT_SLOWDOWN, 60, 1);
            if (!isBoss(struck)) struck.knockback(0.8, -rock.getDeltaMovement().x, -rock.getDeltaMovement().z);
        }
        for (LivingEntity o : l.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(2.5),
                o -> o != troll && o != struck && o.isAlive() && !troll.isAlliedTo(o) && (o instanceof Enemy || o instanceof Player && troll.server.isPvpAllowed()))) {
            o.hurt(troll.damageSources().thrown(rock, troll), splash);
            effect(o, MobEffects.MOVEMENT_SLOWDOWN, 40, 0);
        }
        ItemStack look = rock instanceof net.minecraft.world.entity.projectile.ThrowableItemProjectile tp ? tp.getItem() : new ItemStack(Items.COBBLESTONE);
        BlockState shown = look.getItem() instanceof net.minecraft.world.item.BlockItem bi ? bi.getBlock().defaultBlockState()
                : net.minecraft.world.level.block.Blocks.STONE.defaultBlockState();
        l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, shown), at.x, at.y + 0.3, at.z, 40, 0.6, 0.3, 0.6, 0.15);
        l.sendParticles(ParticleTypes.POOF, at.x, at.y + 0.3, at.z, 8, 0.4, 0.2, 0.4, 0.02);
        l.playSound(null, at.x, at.y, at.z, SoundEvents.STONE_BREAK, SoundSource.PLAYERS, 1.2f, 0.5f);
        l.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.35f, 1.6f);
        rock.discard();
    }

    /** Ogre throw: the thrown creature hits whatever it flies into and crashes when it lands. */
    private static void flying(net.minecraft.server.MinecraftServer server, long t) {
        THROWN.entrySet().removeIf(en -> {
            Object[] d = en.getValue();
            ServerPlayer thrower = (ServerPlayer) d[0];
            long since = (Long) d[1];
            @SuppressWarnings("unchecked") java.util.Set<UUID> hitSet = (java.util.Set<UUID>) d[2];
            if (t - since > 60 || thrower.isRemoved()) return true;
            Entity ent = thrower.serverLevel().getEntity(en.getKey());
            if (!(ent instanceof LivingEntity flyer) || !flyer.isAlive()) return true;
            ServerLevel l = thrower.serverLevel();
            for (LivingEntity o : l.getEntitiesOfClass(LivingEntity.class, flyer.getBoundingBox().inflate(0.4),
                    o -> o != flyer && o != thrower && o.isAlive() && !thrower.isAlliedTo(o) && !hitSet.contains(o.getUUID()))) {
                hitSet.add(o.getUUID());
                o.hurt(thrower.damageSources().playerAttack(thrower), 4f);
                o.knockback(1.2, flyer.getX() - o.getX(), flyer.getZ() - o.getZ());
                effect(o, MobEffects.MOVEMENT_SLOWDOWN, 30, 2);
                l.sendParticles(ParticleTypes.CRIT, o.getX(), o.getY() + 1, o.getZ(), 8, 0.3, 0.3, 0.3, 0.1);
            }
            if (t - since > 4 && (flyer.onGround() || flyer.horizontalCollision)) {
                flyer.hurt(thrower.damageSources().playerAttack(thrower), 3f);
                l.sendParticles(ParticleTypes.EXPLOSION, flyer.getX(), flyer.getY() + 0.3, flyer.getZ(), 1, 0, 0, 0, 0);
                l.playSound(null, flyer.blockPosition(), SoundEvents.GENERIC_BIG_FALL, SoundSource.PLAYERS, 1f, 0.8f);
                return true;
            }
            return false;
        });
    }

    // ------------------------------------------------------------------ hooks used elsewhere
    /** Anão (neoorigins dwarf): 50% chance that in-tier gear doesn't lose durability. */
    public static boolean heirloomSaves(ServerPlayer sp) {
        return is(sp, "dwarf") && sp.getRandom().nextFloat() < 0.5f;
    }

    public static boolean isHuman(ServerPlayer sp) {
        return is(sp, "human") || ModList.get().isLoaded("neoorigins")
                && OriginsCompat.hasPower(sp, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "sig_human"));
    }
}
