package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.food.FoodData;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * A race's diet used to refuse the bite outright, which also locked those races out of every feat that asks for a
 * given food to be eaten. Now the bite goes down (see OriginDietMixin, which turns the refusal into a mark here) and
 * the body simply gets nothing out of it: hunger and saturation return to what they were before the bite, the good
 * effects the food brought are dropped, and the stomach turns for a while. What opens a path instead of feeding (the
 * Third Eye of the Demon's Dream) stays: see the tag "survives_off_diet".
 */
public final class OffDiet {
    private OffDiet() {}

    static final int NAUSEA_TICKS = 200;
    private static final net.minecraft.tags.TagKey<MobEffect> SURVIVES = net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.MOB_EFFECT,
            net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("comamigos_balance", "survives_off_diet"));

    private record Bite(Item item, int food, float saturation, Set<Holder<MobEffect>> had) {}

    private static final Map<UUID, Bite> BITES = new HashMap<>();
    /** Bites that just ended: other mods still add their own share of the food after us, so it is taken back once more when the tick closes. */
    private static final Map<UUID, Bite> SETTLING = new HashMap<>();

    private static void starve(ServerPlayer p, Bite b) {
        FoodData f = p.getFoodData();
        if (f.getFoodLevel() > b.food) f.setFoodLevel(b.food);
        if (f.getSaturationLevel() > b.saturation) f.setSaturation(b.saturation);
        // the player's own game already counted the bite as food; when nothing changed here the server would not correct it
        p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetHealthPacket(p.getHealth(), f.getFoodLevel(), f.getSaturationLevel()));
    }
    private static final boolean DEBUG = System.getProperty("heartforge.photo") != null;

    /** Called where the race mod would have refused the food: the bite is allowed, remembered and punished at its end. */
    public static void mark(ServerPlayer p, ItemStack stack) {
        if (!stack.has(DataComponents.FOOD)) return;
        if (DEBUG) org.slf4j.LoggerFactory.getLogger("OffDiet").info("PHOTO offdiet mark {}", stack.getItem());
        Bite old = BITES.get(p.getUUID());
        if (old != null && old.item == stack.getItem()) return;    // two diet rules on the same bite: keep the first picture
        FoodData f = p.getFoodData();
        int food = f.getFoodLevel();
        float sat = f.getSaturationLevel();
        Bite settling = SETTLING.get(p.getUUID());     // the last worthless bite is still being taken back: count from before it
        if (settling != null) {
            food = Math.min(food, settling.food);
            sat = Math.min(sat, settling.saturation);
        }
        Set<Holder<MobEffect>> had = new HashSet<>();
        for (MobEffectInstance e : p.getActiveEffects()) had.add(e.getEffect());
        BITES.put(p.getUUID(), new Bite(stack.getItem(), food, sat, had));
    }

    public static boolean isFood(ItemStack stack) {
        return stack.has(DataComponents.FOOD);
    }

    public static void register(IEventBus bus) {
        if (DEBUG) {
            bus.addListener(EventPriority.LOWEST, true, LivingEntityUseItemEvent.Start.class, e -> {
                if (e.getEntity() instanceof ServerPlayer && isFood(e.getItem()))
                    org.slf4j.LoggerFactory.getLogger("OffDiet").info("PHOTO offdiet start {} canceled={} duration={}", e.getItem().getItem(), e.isCanceled(), e.getDuration());
            });
            bus.addListener(EventPriority.LOWEST, true, LivingEntityUseItemEvent.Stop.class, e -> {
                if (e.getEntity() instanceof ServerPlayer) org.slf4j.LoggerFactory.getLogger("OffDiet").info("PHOTO offdiet stop {} left={}", e.getItem().getItem(), e.getDuration());
            });
            bus.addListener(EventPriority.LOWEST, true, net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.RightClickItem.class, e -> {
                if (e.getEntity() instanceof ServerPlayer && isFood(e.getItemStack()))
                    org.slf4j.LoggerFactory.getLogger("OffDiet").info("PHOTO offdiet click {} canceled={}", e.getItemStack().getItem(), e.isCanceled());
            });
            bus.addListener(EventPriority.HIGHEST, true, LivingEntityUseItemEvent.Finish.class, e -> {
                if (e.getEntity() instanceof ServerPlayer) org.slf4j.LoggerFactory.getLogger("OffDiet").info("PHOTO offdiet finish {}", e.getItem().getItem());
            });
        }
        // a new use of anything else forgets a bite that never finished
        bus.addListener(EventPriority.HIGHEST, LivingEntityUseItemEvent.Start.class, e -> {
            Bite b = BITES.get(e.getEntity().getUUID());
            if (b != null && b.item != e.getItem().getItem()) BITES.remove(e.getEntity().getUUID());
            // marked when the item was merely clicked: the picture is taken again now that the bite really starts
            else if (b != null && e.getEntity() instanceof ServerPlayer p) {
                BITES.remove(p.getUUID());
                mark(p, e.getItem());
            }
        });
        bus.addListener(LivingEntityUseItemEvent.Stop.class, e -> BITES.remove(e.getEntity().getUUID()));
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            BITES.remove(e.getEntity().getUUID());
            SETTLING.remove(e.getEntity().getUUID());
        });
        bus.addListener(EventPriority.LOWEST, net.neoforged.neoforge.event.tick.ServerTickEvent.Post.class, e -> {
            if (SETTLING.isEmpty()) return;
            SETTLING.forEach((id, b) -> {
                ServerPlayer p = e.getServer().getPlayerList().getPlayer(id);
                if (p != null) starve(p, b);
            });
            SETTLING.clear();
        });
        bus.addListener(EventPriority.LOWEST, LivingEntityUseItemEvent.Finish.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer p)) return;
            Bite b = BITES.remove(p.getUUID());
            if (b == null || b.item != e.getItem().getItem()) return;
            starve(p, b);
            SETTLING.put(p.getUUID(), b);
            for (MobEffectInstance fx : java.util.List.copyOf(p.getActiveEffects())) {
                if (fx.getEffect().value().getCategory() == MobEffectCategory.BENEFICIAL && !fx.getEffect().is(SURVIVES) && !b.had.contains(fx.getEffect())) p.removeEffect(fx.getEffect());
            }
            p.addEffect(new MobEffectInstance(MobEffects.CONFUSION, NAUSEA_TICKS, 0, true, false, true));
            p.displayClientMessage(Component.translatableWithFallback("comamigos_balance.off_diet",
                    "Seu corpo rejeita o que engoliu: o estômago revira e nada disso te alimenta.").withStyle(ChatFormatting.DARK_RED), true);
        });
    }
}
