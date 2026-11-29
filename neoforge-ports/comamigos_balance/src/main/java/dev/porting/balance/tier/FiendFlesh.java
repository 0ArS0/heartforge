package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.food.FoodData;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Demônio (origins_fantasy:fiend): "Devorador de Podridão" (comamigos_balance:fiend_devourer). The fiend is already
 * dead: dead flesh is his food, living meat burns him from within.
 *  Carne morta (rotten flesh + tag comamigos_balance:fiend_flesh: monster flesh, rotten fish, dragon flesh and their
 *  smoked forms):
 *   1. Valor fixo     - FIEND_FOOD gives every dead flesh its own hunger / saturation for the fiend (owner 22:16):
 *                        rotten_flesh 5/4.0, smoked_flesh 6/6.0, monster_flesh 6/4.8, smoked_monster_flesh 7/8.4,
 *                        rotten_fish 4/3.2, smoked_fish 5/6.0, the three iceandfire dragon fleshes 8/10.0.
 *                        Vanilla already fed the item's own values: only the difference is applied, and when the
 *                        result is lower the bite is trimmed down to it, never below what he had before the bite.
 *                        A tagged item missing from the map keeps its own food value.
 *   2. Sem castigo     - from the last tick of the bite until WINDOW_TICKS after it, every HARMFUL effect with no source
 *                        (or the fiend himself as source) is refused (MobEffectEvent.Applicable), whoever applies it:
 *                        vanilla Hunger, Born in Chaos "Cheiro de Podre" (the flies), Stellarity's living flesh, Burdens...
 *   3. Rede final      - effects forced in without the Applicable check are stripped at the end of the Finish event and
 *                        on every server tick of the window (only effects he did not have before the bite).
 *  Carne viva (any other #neoorigins:meat_foods, raw or cooked, fish included; never the edible boss/tier hearts):
 *   normal hunger, only MEAT_SATURATION_KEPT (25%) of its saturation, then Náusea 8 s, Fraqueza II 15 s, Lentidão I 10 s.
 * Cooking flesh (smoker, campfire, dragon breath) is untouched: the recipes are honored as they are.
 */
public final class FiendFlesh {
    private FiendFlesh() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_devourer");
    static final TagKey<Item> FLESH = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_flesh"));
    static final TagKey<Item> MEAT = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("neoorigins", "meat_foods"));
    static final TagKey<Item> HEARTS = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "edible_hearts"));

    /** Dead flesh for the fiend: hunger and saturation gained per bite (saturation is the absolute amount, not a modifier). */
    // Dead flesh is the fiend's steak (owner, 12/11): each piece feeds like the best food of its kind for a human.
    static final float[] STEAK = {8, 12.8f}, COOKED_FISH = {6, 9.6f};
    static final Map<ResourceLocation, float[]> FIEND_FOOD = Map.of(
            ResourceLocation.withDefaultNamespace("rotten_flesh"), STEAK,
            ResourceLocation.fromNamespaceAndPath("born_in_chaos_v1", "smoked_flesh"), STEAK,
            ResourceLocation.fromNamespaceAndPath("born_in_chaos_v1", "monster_flesh"), STEAK,
            ResourceLocation.fromNamespaceAndPath("born_in_chaos_v1", "smoked_monster_flesh"), STEAK,
            ResourceLocation.fromNamespaceAndPath("born_in_chaos_v1", "rotten_fish"), COOKED_FISH,
            ResourceLocation.fromNamespaceAndPath("born_in_chaos_v1", "smoked_fish"), COOKED_FISH,
            ResourceLocation.fromNamespaceAndPath("iceandfire", "fire_dragon_flesh"), STEAK,
            ResourceLocation.fromNamespaceAndPath("iceandfire", "ice_dragon_flesh"), STEAK,
            ResourceLocation.fromNamespaceAndPath("iceandfire", "lightning_dragon_flesh"), STEAK);

    /** {nutrition, saturation} the fiend gets from this dead flesh, or null to keep the item's own values. */
    public static float[] fiendValues(ItemStack stack) {
        return FIEND_FOOD.get(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(stack.getItem()));
    }


    static final int WINDOW_TICKS = 10;                // harmful effects are refused for 0.5 s after a bite of dead flesh
    // living meat: the price of eating like the living
    static final int MEAT_NAUSEA_TICKS = 160;          // Náusea 8 s
    static final int MEAT_WEAKNESS_TICKS = 300;        // Fraqueza II 15 s
    static final int MEAT_WEAKNESS_AMP = 1;
    static final int MEAT_SLOW_TICKS = 200;            // Lentidão I 10 s
    static final int MEAT_SLOW_AMP = 0;
    static final float MEAT_SATURATION_KEPT = 0.25f;   // living meat: hunger as usual, but only 25% of its saturation
    private static final Map<UUID, Float> MEAT_SAT_BEFORE = new HashMap<>();   // saturation just before a living-meat bite

    private static final class Meal {
        long until;
        boolean fed;                                       // food snapshot taken before vanilla ate
        int foodBefore;
        float saturationBefore;
        final Set<MobEffect> before = new HashSet<>();   // harmful effects carried before the bite (left alone)
    }

    private static final Map<UUID, Meal> MEALS = new HashMap<>();

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        // the bite completes on the tick its remaining use time reaches 0: open the window before vanilla eats
        bus.addListener(EventPriority.HIGHEST, LivingEntityUseItemEvent.Tick.class, e -> {
            if (e.getDuration() <= 1 && e.getEntity() instanceof ServerPlayer sp) {
                if (devours(sp, e.getItem())) open(sp, true);
                else if (livingMeat(e.getItem()) && isFiend(sp)) MEAT_SAT_BEFORE.put(sp.getUUID(), sp.getFoodData().getSaturationLevel());
            }
        });
        // ...and again before any other mod's Finish handler (Born in Chaos, Burdens...), in case the use time was changed
        bus.addListener(EventPriority.HIGHEST, LivingEntityUseItemEvent.Finish.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && devours(sp, e.getItem())) open(sp, false);
        });
        // after every other mod: strip what slipped through and set the fiend's food values; living meat burns
        bus.addListener(EventPriority.LOWEST, LivingEntityUseItemEvent.Finish.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            ItemStack eaten = e.getItem();
            if (devours(sp, eaten)) {
                purge(sp);
                feedFiendValues(sp, eaten);
                ServerLevel l = sp.serverLevel();
                l.sendParticles(ParticleTypes.SMOKE, sp.getX(), sp.getEyeY() - 0.2, sp.getZ(), 6, 0.2, 0.1, 0.2, 0.01);
            } else if (livingMeat(eaten) && isFiend(sp)) {
                trimMeatSaturation(sp, eaten);
                sp.addEffect(new MobEffectInstance(MobEffects.CONFUSION, MEAT_NAUSEA_TICKS, 0));
                sp.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, MEAT_WEAKNESS_TICKS, MEAT_WEAKNESS_AMP));
                sp.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, MEAT_SLOW_TICKS, MEAT_SLOW_AMP));
                sp.displayClientMessage(Component.translatable("comamigos_balance.fiend.normal_meat").withStyle(ChatFormatting.RED), true);
            }
        });
        bus.addListener(EventPriority.LOWEST, MobEffectEvent.Applicable.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || !inWindow(sp)) return;
            MobEffectInstance fx = e.getEffectInstance();
            if (fx == null || !harmful(fx)) return;
            Entity src = e.getEffectSource();
            if (src != null && src != sp) {                // a cave spider biting mid-meal still poisons...
                MEALS.get(sp.getUUID()).before.add(fx.getEffect().value());   // ...and the purge leaves it alone
                return;
            }
            e.setResult(MobEffectEvent.Applicable.Result.DO_NOT_APPLY);
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (MEALS.isEmpty()) return;
            for (Iterator<Map.Entry<UUID, Meal>> it = MEALS.entrySet().iterator(); it.hasNext(); ) {
                Map.Entry<UUID, Meal> en = it.next();
                ServerPlayer sp = e.getServer().getPlayerList().getPlayer(en.getKey());
                if (sp == null || sp.level().getGameTime() > en.getValue().until) {
                    it.remove();
                    continue;
                }
                purge(sp);
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            MEALS.remove(e.getEntity().getUUID());
            MEAT_SAT_BEFORE.remove(e.getEntity().getUUID());
        });
    }

    /** Dead flesh: rotten flesh or anything in comamigos_balance:fiend_flesh. */
    public static boolean isFlesh(ItemStack stack) {
        return stack != null && (stack.is(Items.ROTTEN_FLESH) || stack.is(FLESH));
    }

    /** Any other meat the carnivore can eat (boss/tier hearts are progression, never punished). */
    static boolean livingMeat(ItemStack stack) {
        return stack != null && !isFlesh(stack) && stack.is(MEAT) && !stack.is(HEARTS);
    }

    /** Client-side twin of livingMeat (for the AppleSkin preview). */
    public static boolean livingMeatClient(ItemStack stack) {
        return livingMeat(stack);
    }

    /** The fiend (power or race) eating dead flesh. Safe to call without NeoOrigins. */
    public static boolean devours(ServerPlayer sp, ItemStack stack) {
        return isFlesh(stack) && isFiend(sp);
    }

    static boolean isFiend(ServerPlayer sp) {
        if (!ModList.get().isLoaded("neoorigins")) return false;
        return OriginsCompat.hasPower(sp, POWER) || RaceRules.FIEND.contains(OriginsCompat.race(sp));
    }

    private static boolean harmful(MobEffectInstance fx) {
        return fx.getEffect().value().getCategory() == MobEffectCategory.HARMFUL;
    }

    private static boolean inWindow(ServerPlayer sp) {
        Meal m = MEALS.get(sp.getUUID());
        return m != null && sp.level().getGameTime() <= m.until;
    }

    /** {@code beforeEating}: called before vanilla fed the bite, so the food bar can be remembered. */
    private static void open(ServerPlayer sp, boolean beforeEating) {
        long now = sp.level().getGameTime();
        Meal m = MEALS.get(sp.getUUID());
        if (m == null || now > m.until) {                  // a new meal: remember what he already carried
            m = new Meal();
            for (MobEffectInstance fx : sp.getActiveEffects()) {
                if (harmful(fx)) m.before.add(fx.getEffect().value());
            }
            MEALS.put(sp.getUUID(), m);
        }
        if (beforeEating) {
            m.fed = true;
            m.foodBefore = sp.getFoodData().getFoodLevel();
            m.saturationBefore = sp.getFoodData().getSaturationLevel();
        }
        m.until = now + WINDOW_TICKS;
    }

    /** Removes every harmful effect gained since the bite (not the ones he had before). */
    private static void purge(ServerPlayer sp) {
        Meal m = MEALS.get(sp.getUUID());
        if (m == null) return;
        for (MobEffectInstance fx : List.copyOf(sp.getActiveEffects())) {
            if (harmful(fx) && !m.before.contains(fx.getEffect().value())) sp.removeEffect(fx.getEffect());
        }
    }

    /**
     * Living meat: vanilla already added the item's saturation (FoodProperties#saturation, capped by the food level).
     * Take back 75% of it (of what was really gained, when the bar was near its cap), never going below 0.
     * Hunger (nutrition) is left as vanilla gave it.
     */
    private static void trimMeatSaturation(ServerPlayer sp, ItemStack eaten) {
        Float before = MEAT_SAT_BEFORE.remove(sp.getUUID());
        FoodProperties props = eaten.get(DataComponents.FOOD);
        if (props == null) return;
        FoodData food = sp.getFoodData();
        float gained = props.saturation();
        if (before != null) gained = Math.min(gained, Math.max(0f, food.getSaturationLevel() - before));
        float cut = gained * (1f - MEAT_SATURATION_KEPT);
        food.setSaturation(Math.max(0f, food.getSaturationLevel() - cut));
    }

    /**
     * Vanilla already fed the item's own values: move hunger and saturation by (FIEND_FOOD value - own value). A higher
     * value is added; a lower one trims the bite, but never below the food bar he had before the bite.
     */
    private static void feedFiendValues(ServerPlayer sp, ItemStack eaten) {
        FoodProperties raw = eaten.get(DataComponents.FOOD);
        if (raw == null) return;
        float[] v = fiendValues(eaten);
        int nutrition = v != null ? (int) v[0] : raw.nutrition();
        float saturation = v != null ? v[1] : raw.saturation();
        FoodData food = sp.getFoodData();
        Meal m = MEALS.get(sp.getUUID());
        boolean known = m != null && m.fed;
        int foodFloor = known ? Math.min(m.foodBefore, food.getFoodLevel()) : food.getFoodLevel();
        int level = Mth.clamp(food.getFoodLevel() + nutrition - raw.nutrition(), foodFloor, 20);
        food.setFoodLevel(level);
        float satFloor = Math.min(known ? Math.min(m.saturationBefore, food.getSaturationLevel()) : food.getSaturationLevel(), level);
        float sat = Mth.clamp(food.getSaturationLevel() + saturation - raw.saturation(), satFloor, (float) level);
        food.setSaturation(sat);
    }
}
