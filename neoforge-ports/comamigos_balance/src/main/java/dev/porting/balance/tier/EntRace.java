package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.item.BoneMealItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Ent, "Guardião Ancestral" (race comamigos_balance:ent; data and texts in gen_ent.py, keep the numbers in sync).
 * Hydration is the NeoOrigins resource comamigos_balance:ent_hidratacao (0..100, drawn by NeoOrigins) and replaces
 * Thirst Was Taken for this race (FireBody.has). Everything that depends on it is evaluated once per second here:
 * drying/soaking, sun feeding, root healing, forest domain, fruiting, dryness penalties. The race key (G) roots the Ent
 * (Enraizamento); crouched, it calls the predatory roots. Fruiting is toggled by a NeoOrigins skill ("heartforge ent frutos").
 */
public final class EntRace {
    private EntRace() {}

    public static final String RACE = "comamigos_balance:ent";
    static final ResourceLocation WATER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "ent_hidratacao");
    static final int MAX = 100;
    private static final String KEY = "heartforge_ent";
    private static final ResourceLocation ROOT_SPEED = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "ent/root_speed");
    private static final ResourceLocation ROOT_JUMP = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "ent/root_jump");
    private static final ResourceLocation ROOT_KB = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "ent/root_kb");
    private static final TagKey<Biome> C_FOREST = TagKey.create(Registries.BIOME, ResourceLocation.parse("c:is_forest"));
    private static final TagKey<Biome> C_JUNGLE = TagKey.create(Registries.BIOME, ResourceLocation.parse("c:is_jungle"));
    private static final TagKey<Biome> C_TAIGA = TagKey.create(Registries.BIOME, ResourceLocation.parse("c:is_taiga"));
    private static final TagKey<DamageType> ISS_FIRE = TagKey.create(Registries.DAMAGE_TYPE, ResourceLocation.parse("irons_spellbooks:fire_magic"));

    // ---- numbers (texts in gen_ent.py)
    static final int ROOT_TICKS = 200, ROOT_CD = 1800, ROOT_COST = 25;
    static final int ROOTS_CD = 700, ROOTS_CD_SENTINEL = 500, ROOTS_COST = 15, ROOTS_HOLD = 60, ROOTS_SLOW = 60;
    static final int FRUIT_MIN = 12000, FRUIT_MAX = 18000, FRUIT_MIN_FARMER = 7200, FRUIT_MAX_FARMER = 10800, FRUIT_COST = 5;

    static final class St {
        boolean ent, forest, dryWarned, emptyWarned;
        int still, sun, crack, leaf = 3, lastTouch, fire;
        float drain, extra;
        long rootUntil, rootCd, rootsCd;
        double lx, ly, lz;
    }

    private static final Map<UUID, St> STATES = new HashMap<>();

    static St st(ServerPlayer sp) {
        return STATES.computeIfAbsent(sp.getUUID(), u -> new St());
    }

    public static boolean is(ServerPlayer sp) {
        return RACE.equals(OriginsCompat.race(sp));
    }

    static int water(ServerPlayer sp) {
        return OriginsCompat.resource(sp, WATER, MAX);
    }

    /** Ent whose Hidratação isn't full (so Thirst should let it drink even though its thirst is pinned full). */
    public static boolean thirsty(net.minecraft.world.entity.player.Player p) {
        return p instanceof ServerPlayer sp && is(sp) && water(sp) < MAX;
    }

    /**
     * A drink counted by Thirst Was Taken (thirst points, 20 = a full bar) goes to an Ent's Hidratação instead
     * (100 = full, so x5: a water bottle 30, a sip from the river 15, a tea 50-70). Returns false for other races.
     */
    public static boolean drink(net.minecraft.world.entity.player.Player p, int thirst) {
        if (!(p instanceof ServerPlayer sp) || !is(sp)) return false;
        int h = water(sp);
        LineageTrials.drank(sp);
        if (thirst > 0 && h < MAX) {
            addWater(sp, Math.min(thirst * 5, MAX - h));
            say(sp, "A água desce pelas raízes.", ChatFormatting.AQUA);
        }
        return true;
    }

    static void addWater(ServerPlayer sp, int delta) {
        if (delta != 0) OriginsCompat.changeResource(sp, WATER, delta);
    }

    /** Team key for the race pack (RaceTeams): leaf colour 0 (dry) .. 3 (green) and "m" for the forest mask. */
    static String teamRace(ServerPlayer sp) {
        St s = STATES.get(sp.getUUID());
        return s == null ? "ent_3" : "ent_" + s.leaf + (s.forest ? "m" : "");
    }

    static boolean inForest(ServerPlayer sp) {
        Holder<Biome> b = sp.level().getBiome(sp.blockPosition());
        return b.is(BiomeTags.IS_FOREST) || b.is(BiomeTags.IS_TAIGA) || b.is(BiomeTags.IS_JUNGLE)
                || b.is(C_FOREST) || b.is(C_TAIGA) || b.is(C_JUNGLE);
    }

    private static void say(ServerPlayer sp, String text, ChatFormatting c) {
        sp.displayClientMessage(Component.literal(text).withStyle(c), true);
    }

    private static void buff(LivingEntity e, Holder<MobEffect> eff, int ticks, int amp) {
        MobEffectInstance cur = e.getEffect(eff);
        if (cur != null && (cur.getAmplifier() > amp || (cur.getAmplifier() == amp && cur.getDuration() > ticks))) return;
        e.addEffect(new MobEffectInstance(eff, ticks, amp, true, false, true));
    }

    // ------------------------------------------------------------------ registration
    public static void registerCommand(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("heartforge").then(Commands.literal("ent").then(Commands.literal("frutos").executes(c -> {
            if (c.getSource().getEntity() instanceof ServerPlayer sp && is(sp)) toggleFruit(sp);
            return 1;
        }))));
    }

    public static void register(IEventBus bus) {
        RootFx.register(bus);
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> STATES.remove(e.getEntity().getUUID()));
        bus.addListener(PlayerEvent.Clone.class, e -> {
            CompoundTag old = e.getOriginal().getPersistentData().getCompound(KEY);
            if (!old.isEmpty()) e.getEntity().getPersistentData().put(KEY, old.copy());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                St s = st(sp);
                long t = sp.serverLevel().getGameTime();
                if (sp.tickCount % 20 == 0) {
                    boolean was = s.ent;
                    s.ent = is(sp);
                    if (was && !s.ent) unroot(sp, s);
                    if (s.ent && sp.isAlive() && !sp.isSpectator()) second(sp, s, t);
                }
                if (s.ent && s.rootUntil > 0) rooted(sp, s, t);
                if (s.ent) {   // Corpo Inflamável: wood keeps burning 50% longer
                    int f = sp.getRemainingFireTicks();
                    if (f > s.fire + 1) {
                        f = Math.min(f * 3 / 2, 600);
                        sp.setRemainingFireTicks(f);
                    }
                    s.fire = Math.max(f, 0);
                }
            }
        });
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || !st(sp).ent) return;
            DamageSource src = e.getSource();
            if (src.is(DamageTypeTags.IS_FIRE) || src.is(ISS_FIRE)) e.setAmount(e.getAmount() * 1.5f);   // Corpo Inflamável
            else if (src.getEntity() instanceof LivingEntity att && src.getDirectEntity() == att
                    && att.getMainHandItem().is(ItemTags.AXES)) e.setAmount(e.getAmount() * 1.5f);   // Corpo Lenhoso
        });
        bus.addListener(LivingDamageEvent.Post.class, e -> {   // Casca Espinhosa (Ápice)
            if (!(e.getEntity() instanceof ServerPlayer sp) || !st(sp).ent) return;
            boolean rootedNow = st(sp).rootUntil > sp.serverLevel().getGameTime();   // Enraizamento: thorns for everyone
            if (!rootedNow && WingLoad.raceTier(sp) < 3) return;
            DamageSource src = e.getSource();
            if (src.getEntity() instanceof LivingEntity att && src.getDirectEntity() == att && att != sp && att.isAlive()
                    && !src.is(DamageTypeTags.AVOIDS_GUARDIAN_THORNS) && (rootedNow || sp.getRandom().nextFloat() < 0.25f)) {
                att.hurt(sp.damageSources().thorns(sp), 2f);
            }
        });
        bus.addListener(LivingEntityUseItemEvent.Finish.class, e -> {   // a bottle of water soaks the wood
            if (net.neoforged.fml.ModList.get().isLoaded("thirst")) return;   // with Thirst: every drink goes through drink()
            if (!(e.getEntity() instanceof ServerPlayer sp) || !st(sp).ent) return;
            PotionContents pc = e.getItem().get(DataComponents.POTION_CONTENTS);
            if (e.getItem().is(Items.POTION) && pc != null && pc.is(Potions.WATER)) {
                addWater(sp, 25);
                say(sp, "A água desce pelas raízes.", ChatFormatting.AQUA);
            }
        });
        bus.addListener(PlayerInteractEvent.RightClickBlock.class, EntRace::touch);
    }

    // ------------------------------------------------------------------ every second
    private static void second(ServerPlayer sp, St s, long t) {
        ServerLevel l = sp.serverLevel();
        int h = water(sp);
        boolean rooted = s.rootUntil > t;
        BlockPos feet = sp.blockPosition(), head = BlockPos.containing(sp.getEyePosition());
        BlockState below = l.getBlockState(sp.getOnPos());
        boolean soil = below.is(BlockTags.DIRT) || below.is(Blocks.MOSS_BLOCK);

        // ---- hydration: the strongest source wins, otherwise the wood dries
        int gain = 0;
        if (sp.isInWaterOrBubble()) gain = 4;
        else if (l.isRainingAt(head) || l.isRainingAt(feet.above())) gain = l.isThundering() ? 2 : 1;
        if (rooted) gain = Math.max(gain * 2, soil ? 1 : 0);
        if (gain > 0) {
            s.extra += gain * (Lair.pace(sp) - 1);                                    // at the seed the sap rises faster
            if (s.extra >= 1f) {
                s.extra--;
                gain++;
            }
            addWater(sp, Math.min(gain, MAX - h));
            h = Math.min(MAX, h + gain);
            s.drain = 0;
        } else {
            float rate;
            if (l.dimension() == Level.NETHER) rate = 1f / 4f;
            else if (l.dimension() == Level.END) rate = 1f / 20f;
            else {
                Biome b = l.getBiome(feet).value();
                rate = b.getBaseTemperature() >= 1.0f && !b.hasPrecipitation() ? 1f / 10f : 1f / 30f;
            }
            if (sp.isOnFire()) rate += 2f;
            s.drain += rate / Lair.pace(sp);
            if (s.drain >= 1f && h > 0) {
                int d = Math.min(h, (int) s.drain);
                addWater(sp, -d);
                h -= d;
                s.drain -= (int) s.drain;
            } else if (h <= 0) s.drain = 0;
        }
        s.leaf = h >= 70 ? 3 : h >= 40 ? 2 : h >= 20 ? 1 : 0;

        // ---- dryness
        boolean home = Lair.sheltered(sp);                                            // there thirst does not bite
        if (h <= 15 && !home) {
            buff(sp, MobEffects.MOVEMENT_SLOWDOWN, 60, 0);
            buff(sp, MobEffects.WEAKNESS, 60, 0);
            if (!s.dryWarned) {
                s.dryWarned = true;
                say(sp, "Sua seiva engrossa: a madeira começa a ressecar.", ChatFormatting.GOLD);
            }
        } else if (h > 30) s.dryWarned = false;
        if (h <= 0 && !home) {
            buff(sp, MobEffects.DIG_SLOWDOWN, 60, 0);
            if (!s.emptyWarned) {
                s.emptyWarned = true;
                say(sp, "Seco por completo: a madeira racha. Procure água!", ChatFormatting.RED);
            }
            if (++s.crack >= 5) {
                s.crack = 0;
                if (sp.getHealth() > 2f) sp.hurt(sp.damageSources().dryOut(), 1f);
            }
        } else {
            s.emptyWarned = false;
            s.crack = 0;
        }

        if (rooted) LairPiece.heat(sp, Kin.ENT);

        // ---- photosynthesis
        boolean sunlit = l.dimensionType().hasSkyLight() && !l.dimensionType().hasCeiling() && l.isDay()
                && l.canSeeSky(head) && !l.isRainingAt(head);
        if (sunlit && h >= 30) {
            if (++s.sun >= 40) {
                s.sun = 0;
                if (sp.getFoodData().needsFood()) sp.getFoodData().eat(1, 0f);
            }
            if (h >= 50) buff(sp, MobEffects.DAMAGE_RESISTANCE, 40, 0);
        }

        // ---- ground connection: still on soil for 3 s, 1 heart every 5 s (not with Regeneration)
        double dx = sp.getX() - s.lx, dy = sp.getY() - s.ly, dz = sp.getZ() - s.lz;
        s.lx = sp.getX();
        s.ly = sp.getY();
        s.lz = sp.getZ();
        s.still = dx * dx + dy * dy + dz * dz < 0.01 ? s.still + 1 : 0;
        if (soil && s.still >= 3 && h >= 20 && (s.still - 3) % 5 == 0 && sp.getHealth() < sp.getMaxHealth()
                && !sp.hasEffect(MobEffects.REGENERATION)) {
            sp.heal(2f);
            l.sendParticles(ParticleTypes.HAPPY_VILLAGER, sp.getX(), sp.getY() + 0.2, sp.getZ(), 5, 0.3, 0.1, 0.3, 0);
        }

        // ---- forest domain
        s.forest = inForest(sp);
        if (s.forest && h >= 30) {
            buff(sp, MobEffects.MOVEMENT_SPEED, 100, 0);
            buff(sp, MobEffects.DAMAGE_BOOST, 100, h >= 70 && WingLoad.raceTier(sp) >= 3 ? 1 : 0);
            if (h >= 70) buff(sp, MobEffects.DAMAGE_RESISTANCE, 100, 0);
        }

        // ---- fruiting
        CompoundTag tag = sp.getPersistentData().getCompound(KEY);
        boolean farmer = RaceRules.aff(sp) == RaceRules.Aff.LIVING_ORCHARD;
        if (!tag.contains("next")) tag.putLong("next", t + nextFruit(sp, farmer));
        if (!tag.getBoolean("off") && h > 30 && t >= tag.getLong("next")) {
            tag.putLong("next", t + nextFruit(sp, farmer));
            dropFruit(sp, l);
            addWater(sp, -FRUIT_COST);
        }
        sp.getPersistentData().put(KEY, tag);
    }

    private static int nextFruit(ServerPlayer sp, boolean farmer) {
        int min = farmer ? FRUIT_MIN_FARMER : FRUIT_MIN, max = farmer ? FRUIT_MAX_FARMER : FRUIT_MAX;
        return min + sp.getRandom().nextInt(max - min + 1);
    }

    private static void dropFruit(ServerPlayer sp, ServerLevel l) {
        List<Item> fruits = new ArrayList<>();
        for (TagKey<Item> tag : List.of(Tags.Items.FOODS_FRUIT, Tags.Items.FOODS_BERRY)) {
            BuiltInRegistries.ITEM.getTag(tag).ifPresent(set -> set.forEach(h -> {
                String id = BuiltInRegistries.ITEM.getKey(h.value()).getPath();
                if (!id.contains("golden") && !id.contains("enchanted") && !id.contains("chorus") && !id.contains("glistering")
                        && !fruits.contains(h.value())) fruits.add(h.value());
            }));
        }
        if (fruits.isEmpty()) fruits.add(Items.APPLE);
        Item it = fruits.get(sp.getRandom().nextInt(fruits.size()));
        ItemEntity drop = new ItemEntity(l, sp.getX(), sp.getY() + 1.6, sp.getZ(), new ItemStack(it));
        drop.setDefaultPickUpDelay();
        l.addFreshEntity(drop);
        l.playSound(null, sp.blockPosition(), SoundEvents.CAVE_VINES_PICK_BERRIES, SoundSource.PLAYERS, 0.8f, 1.0f);
        l.sendParticles(ParticleTypes.HAPPY_VILLAGER, sp.getX(), sp.getY() + 1.8, sp.getZ(), 6, 0.3, 0.2, 0.3, 0);
        say(sp, "Um fruto amadurece e cai dos seus galhos.", ChatFormatting.GREEN);
    }

    private static void toggleFruit(ServerPlayer sp) {
        CompoundTag tag = sp.getPersistentData().getCompound(KEY);
        boolean off = !tag.getBoolean("off");
        tag.putBoolean("off", off);
        sp.getPersistentData().put(KEY, tag);
        say(sp, off ? "Seus galhos descansam: nada de frutos por enquanto." : "Seus galhos voltam a florescer.",
                off ? ChatFormatting.GRAY : ChatFormatting.GREEN);
    }

    // ------------------------------------------------------------------ Toque da Vida
    private static void touch(PlayerInteractEvent.RightClickBlock e) {
        if (e.isCanceled() || e.getHand() != InteractionHand.MAIN_HAND || !(e.getEntity() instanceof ServerPlayer sp)
                || !sp.getMainHandItem().isEmpty() || !st(sp).ent) return;
        ServerLevel l = sp.serverLevel();
        BlockPos pos = e.getPos();
        BlockState state = l.getBlockState(pos);
        if (!(state.getBlock() instanceof BonemealableBlock bm) || !bm.isValidBonemealTarget(l, pos, state)) return;
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        St s = st(sp);
        if (sp.tickCount - s.lastTouch < 8 && sp.tickCount >= s.lastTouch) return;
        s.lastTouch = sp.tickCount;
        if (sp.getFoodData().getFoodLevel() <= 6) {
            say(sp, "Toque da Vida: fome demais para dar vida a outra coisa.", ChatFormatting.GRAY);
            return;
        }
        boolean herbalist = RaceRules.aff(sp) == RaceRules.Aff.GROVE_GUARDIAN;
        if (grow(sp, l, pos)) {
            sp.causeFoodExhaustion(herbalist ? 1.5f : 3.0f);
            sp.swing(InteractionHand.MAIN_HAND, true);
            if (herbalist) {
                for (BlockPos p : BlockPos.betweenClosed(pos.offset(-1, -1, -1), pos.offset(1, 1, 1))) {
                    if (!p.equals(pos) && sp.getRandom().nextFloat() < 0.5f) {
                        BlockState st2 = l.getBlockState(p);
                        if (st2.getBlock() instanceof BonemealableBlock b2 && !st2.is(Blocks.GRASS_BLOCK) && b2.isValidBonemealTarget(l, p, st2))
                            grow(sp, l, p.immutable());
                    }
                }
            }
        }
    }

    static boolean rooted(ServerPlayer sp) {
        return st(sp).rootUntil > sp.serverLevel().getGameTime();
    }

    /** Standing still on living ground, where the earth heals him. */
    static boolean still(ServerPlayer sp) {
        return st(sp).still >= 3;
    }

    private static boolean grow(ServerPlayer sp, ServerLevel l, BlockPos pos) {
        BlockState plant = l.getBlockState(pos);
        if (!BoneMealItem.applyBonemeal(new ItemStack(Items.BONE_MEAL), l, pos, sp)) return false;
        LineageTrials.grew(sp, plant);
        l.levelEvent(1505, pos, 15);   // the bone meal sparkles and sound
        return true;
    }

    // ------------------------------------------------------------------ key (G): Enraizamento / agachado: Raízes Predatórias
    static void onKey(ServerPlayer sp) {
        St s = st(sp);
        if (!s.ent) return;
        if (sp.isShiftKeyDown()) roots(sp, s);
        else root(sp, s);
    }

    private static void root(ServerPlayer sp, St s) {
        long t = sp.serverLevel().getGameTime();
        if (s.rootUntil > t) {
            say(sp, "Enraizamento: as raízes ainda seguram você por " + ((s.rootUntil - t) / 20 + 1) + " s.", ChatFormatting.GRAY);
            return;
        }
        if (t < s.rootCd) {
            say(sp, "Enraizamento: pronto em " + ((s.rootCd - t) / 20 + 1) + " s", ChatFormatting.GRAY);
            return;
        }
        if (!sp.onGround()) {
            say(sp, "Enraizamento: é preciso estar com os pés no chão.", ChatFormatting.GRAY);
            return;
        }
        int h = water(sp);
        int regen = h >= 80 ? 1 : h >= 20 ? 0 : -1;
        int res = h >= 80 ? (WingLoad.raceTier(sp) >= 3 ? 2 : 1) : h >= 50 ? 1 : 0;
        addWater(sp, -Math.min(h, Math.round(Lair.cost(sp, ROOT_COST))));
        s.rootUntil = t + ROOT_TICKS;
        s.rootCd = t + ROOT_CD;
        if (regen >= 0) buff(sp, MobEffects.REGENERATION, ROOT_TICKS, regen);
        buff(sp, MobEffects.DAMAGE_RESISTANCE, ROOT_TICKS, res);
        if (h >= 50) buff(sp, MobEffects.ABSORPTION, ROOT_TICKS, h >= 80 ? 1 : 0);   // a bark shell
        mod(sp, Attributes.MOVEMENT_SPEED, ROOT_SPEED, -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        mod(sp, Attributes.JUMP_STRENGTH, ROOT_JUMP, -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        mod(sp, Attributes.KNOCKBACK_RESISTANCE, ROOT_KB, 1.0, AttributeModifier.Operation.ADD_VALUE);
        ServerLevel l = sp.serverLevel();
        l.playSound(null, sp.blockPosition(), SoundEvents.ROOTED_DIRT_PLACE, SoundSource.PLAYERS, 1.2f, 0.6f);
        l.playSound(null, sp.blockPosition(), SoundEvents.WOOD_PLACE, SoundSource.PLAYERS, 1.0f, 0.5f);
        dirt(l, sp.getX(), sp.getY(), sp.getZ(), 30, 0.8);
        RootFx.grab(l, sp, sp.getRandom(), ROOT_TICKS - 10);
        say(sp, "Enraizamento: você crava raízes na terra.", ChatFormatting.DARK_GREEN);
    }

    private static void rooted(ServerPlayer sp, St s, long t) {
        if (t >= s.rootUntil || !sp.isAlive()) {
            unroot(sp, s);
            return;
        }
        if (t % 10 == 0) {
            ServerLevel l = sp.serverLevel();
            dirt(l, sp.getX(), sp.getY(), sp.getZ(), 6, 0.6);
            l.sendParticles(ParticleTypes.FALLING_SPORE_BLOSSOM, sp.getX(), sp.getY() + 2.0, sp.getZ(), 3, 0.5, 0.3, 0.5, 0);
        }
    }

    private static void unroot(ServerPlayer sp, St s) {
        s.rootUntil = 0;
        for (var p : List.of(new Object[]{Attributes.MOVEMENT_SPEED, ROOT_SPEED}, new Object[]{Attributes.JUMP_STRENGTH, ROOT_JUMP},
                new Object[]{Attributes.KNOCKBACK_RESISTANCE, ROOT_KB})) {
            @SuppressWarnings("unchecked")
            AttributeInstance a = sp.getAttribute((Holder<net.minecraft.world.entity.ai.attributes.Attribute>) p[0]);
            if (a != null) a.removeModifier((ResourceLocation) p[1]);
        }
    }

    private static void mod(ServerPlayer sp, Holder<net.minecraft.world.entity.ai.attributes.Attribute> attr, ResourceLocation id,
                            double amount, AttributeModifier.Operation op) {
        AttributeInstance a = sp.getAttribute(attr);
        if (a == null) return;
        a.removeModifier(id);
        a.addTransientModifier(new AttributeModifier(id, amount, op));
    }

    private static void dirt(ServerLevel l, double x, double y, double z, int n, double spread) {
        l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.ROOTED_DIRT.defaultBlockState()), x, y + 0.1, z,
                n, spread, 0.1, spread, 0.05);
    }

    private static void roots(ServerPlayer sp, St s) {
        ServerLevel l = sp.serverLevel();
        long t = l.getGameTime();
        if (t < s.rootsCd) {
            say(sp, "Raízes Predatórias: prontas em " + ((s.rootsCd - t) / 20 + 1) + " s", ChatFormatting.GRAY);
            return;
        }
        int h = water(sp);
        int price = Math.round(Lair.cost(sp, ROOTS_COST));
        if (h < price) {
            say(sp, "Raízes Predatórias: seiva de menos para chamar as raízes.", ChatFormatting.GOLD);
            return;
        }
        double r = s.forest || s.rootUntil > t ? 8 : 5;
        addWater(sp, -price);
        s.rootsCd = t + (RaceRules.aff(sp) == RaceRules.Aff.ROOT_WALL ? ROOTS_CD_SENTINEL : ROOTS_CD);
        // the roots spread out from the Ent as a wave (1 block every 2 ticks); a creature is caught when the wave reaches it
        final double ox = sp.getX(), oy = sp.getY(), oz = sp.getZ();
        final int hold = ROOTS_HOLD;
        int rings = (int) Math.ceil(r);
        net.minecraft.util.RandomSource rnd = sp.getRandom();
        for (int k = 0; k <= rings; k++) {
            final int ring = k;
            RootFx.later(l, k * 2, () -> {
                for (int dx = -ring; dx <= ring; dx++) for (int dz = -ring; dz <= ring; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d > ring + 0.5 || d <= ring - 0.5 || d > r + 0.3 || rnd.nextFloat() > 0.7f) continue;
                    double x = Math.floor(ox) + dx + 0.5 + (rnd.nextDouble() - 0.5) * 0.4;
                    double z = Math.floor(oz) + dz + 0.5 + (rnd.nextDouble() - 0.5) * 0.4;
                    double y = RootFx.ground(l, x, oy, z);
                    if (!Double.isNaN(y)) RootFx.mat(l, x, y, z, rnd, hold + (rings - ring) * 2);
                }
                if (ring % 2 == 0) l.playSound(null, ox, oy, oz, SoundEvents.ROOTED_DIRT_PLACE, SoundSource.PLAYERS, 0.9f, 0.6f + ring * 0.05f);
            });
        }
        // the rooted ground stays alive while the mats last: ANY mob (hostile or not) on it, already there or walking in
        // later, is caught once; the wave front decides how far the ground has been taken
        java.util.Set<UUID> caught = new java.util.HashSet<>();
        int total = rings * 2 + hold;
        net.minecraft.world.phys.AABB area = new net.minecraft.world.phys.AABB(ox - r, oy - 3, oz - r, ox + r, oy + 3, oz + r);
        for (int tk = 0; tk <= total; tk += 2) {
            final double front = Math.min(r, tk / 2.0 + 0.5);
            final boolean last = tk + 2 > total;
            RootFx.later(l, tk, () -> {
                for (LivingEntity m : l.getEntitiesOfClass(net.minecraft.world.entity.Mob.class, area,
                        m -> m.isAlive() && m.onGround() && !caught.contains(m.getUUID())
                                && m.distanceToSqr(ox, m.getY(), oz) <= front * front)) {
                    caught.add(m.getUUID());
                    catchRoot(l, m, rnd);
                }
                if (last) LineageTrials.caught(sp, caught.size());
                if (last && sp.isAlive()) say(sp, caught.isEmpty() ? "Raízes Predatórias: as raízes não encontraram presa." :
                        "Raízes Predatórias: " + caught.size() + (caught.size() == 1 ? " criatura presa." : " criaturas presas."), ChatFormatting.DARK_GREEN);
            });
        }
        dirt(l, sp.getX(), sp.getY(), sp.getZ(), 20, r * 0.4);
        l.playSound(null, sp.blockPosition(), SoundEvents.ROOTED_DIRT_BREAK, SoundSource.PLAYERS, 1.4f, 0.5f);
        l.playSound(null, sp.blockPosition(), SoundEvents.HANGING_ROOTS_BREAK, SoundSource.PLAYERS, 1.2f, 0.7f);
        say(sp, "Raízes Predatórias: as raízes tomam o chão ao seu redor.", ChatFormatting.DARK_GREEN);
    }

    private static void catchRoot(ServerLevel l, LivingEntity m, net.minecraft.util.RandomSource rnd) {
        if (Signatures.isBoss(m)) {
            m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ROOTS_HOLD, 1, false, true, true));
        } else {
            // vanilla keeps the weaker effect hidden underneath: held for 3 s, then slowed for 3 s more
            m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ROOTS_HOLD + ROOTS_SLOW, 0, false, true, true));
            m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ROOTS_HOLD, 9, false, true, true));
            m.setDeltaMovement(0, Math.min(0, m.getDeltaMovement().y), 0);
            m.hurtMarked = true;
        }
        RootFx.grab(l, m, rnd, Signatures.isBoss(m) ? ROOTS_HOLD / 2 : ROOTS_HOLD);
        dirt(l, m.getX(), m.getY(), m.getZ(), 18, 0.5);
        l.playSound(null, m.blockPosition(), SoundEvents.HANGING_ROOTS_BREAK, SoundSource.PLAYERS, 1.0f, 0.6f);
    }
}
