package dev.porting.balance.tier;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.StringUtil;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

/**
 * A boss heart (trophy). Has a rarity by tier and can be eaten: the boss's power for a few minutes (buffs) plus a
 * themed side effect (debuffs). Key hearts are forge ingredients, so they are only eaten while sneaking.
 */
public class BossHeartItem extends Item {
    /** Data generated from bosses.json (see BossHeartIds). Effects are "namespace:effect:amplifier" or "effect:amplifier". */
    public record Def(String id, int tier, boolean key, String[] buffs, String[] debuffs) {}

    private final Def def;

    public BossHeartItem(Properties props, Def def) {
        super(props);
        this.def = def;
    }

    public static Item.Properties properties(Def def) {
        FoodProperties food = new FoodProperties.Builder().nutrition(4).saturationModifier(0.4f).alwaysEdible().build();
        Rarity r = def.tier() >= 5 ? Rarity.EPIC : def.tier() >= 3 ? Rarity.RARE : Rarity.UNCOMMON;
        return new Item.Properties().stacksTo(16).fireResistant().rarity(r).food(food);
    }

    /** Incomum (I-II), Raro (III-IV), Épico (V-VI), Lendário (VII), Mítico (VIII). */
    static int rarityLevel(int tier) {
        return tier >= 8 ? 4 : tier >= 7 ? 3 : tier >= 5 ? 2 : tier >= 3 ? 1 : 0;
    }

    private static final String[] RARITY_KEY = {"uncommon", "rare", "epic", "legendary", "mythic"};
    private static final String[] RARITY_PT = {"Incomum", "Raro", "Épico", "Lendário", "Mítico"};
    private static final ChatFormatting[] RARITY_COLOR = {ChatFormatting.GREEN, ChatFormatting.AQUA, ChatFormatting.LIGHT_PURPLE,
            ChatFormatting.GOLD, ChatFormatting.RED};

    static int buffSeconds(int tier) {
        return 120 + 60 * tier;
    }

    static int debuffSeconds(int tier) {
        return 40 + 20 * tier;
    }

    @Override
    public Component getName(ItemStack stack) {
        return Component.translatable(getDescriptionId(stack)).withStyle(RARITY_COLOR[rarityLevel(def.tier())]);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        if (TakenHearts.slots(player) > 0 && TakenHearts.refusal(player, def) instanceof Component no) {
            if (!level.isClientSide) player.displayClientMessage(no, true);
            return InteractionResultHolder.fail(player.getItemInHand(hand));
        }
        if (def.key() && !player.isShiftKeyDown()) {
            if (!level.isClientSide) {
                Msg.chat(player, Component.translatableWithFallback("comamigos_balance.boss_heart.sneak",
                        "Este coração é ingrediente da forja. Agache para comê-lo mesmo assim.").withStyle(ChatFormatting.GOLD));
            }
            return InteractionResultHolder.fail(player.getItemInHand(hand));
        }
        return super.use(level, player, hand);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (entity instanceof ServerPlayer sp && TakenHearts.slots(sp) > 0) TakenHearts.take(sp, def);       // Coração Caído: it stays
        else if (entity instanceof ServerPlayer sp) {
            for (String fx : def.buffs()) apply(sp, fx, buffSeconds(def.tier()));
            for (String fx : def.debuffs()) apply(sp, fx, debuffSeconds(def.tier()));
        }
        return super.finishUsingItem(stack, level, entity);
    }

    private static void apply(LivingEntity e, String spec, int seconds) {
        Parsed p = parse(spec);
        if (p == null) return;
        int ticks = isDisorienting(p.effect()) ? Math.min(seconds, 30) * 20 : seconds * 20;
        e.addEffect(new MobEffectInstance(p.effect(), ticks, p.amplifier()));
    }

    private static boolean isDisorienting(Holder<MobEffect> e) {
        return e.is(MobEffects.BLINDNESS.unwrapKey().orElseThrow()) || e.is(MobEffects.CONFUSION.unwrapKey().orElseThrow())
                || e.is(MobEffects.DARKNESS.unwrapKey().orElseThrow());
    }

    record Parsed(Holder<MobEffect> effect, int amplifier) {}

    static Parsed parse(String spec) {
        int c = spec.lastIndexOf(':');
        String id = c > 0 ? spec.substring(0, c) : spec;
        int amp = 0;
        try { if (c > 0) amp = Integer.parseInt(spec.substring(c + 1)); } catch (NumberFormatException ignored) { }
        ResourceLocation rl = ResourceLocation.tryParse(id.contains(":") ? id : "minecraft:" + id);
        if (rl == null) return null;
        final int a = amp;
        return BuiltInRegistries.MOB_EFFECT.getHolder(rl).map(h -> new Parsed(h, a)).orElse(null);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        int r = rarityLevel(def.tier());
        tooltip.add(Component.translatableWithFallback("comamigos_balance.rarity." + RARITY_KEY[r], RARITY_PT[r])
                .withStyle(RARITY_COLOR[r], ChatFormatting.BOLD));
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient() && TakenHearts.describeMine(def, tooltip)) return;
        tooltip.add(Component.translatableWithFallback("comamigos_balance.boss_heart.eat", "Ao comer:").withStyle(ChatFormatting.GRAY));
        for (String fx : def.buffs()) tooltip.add(line(fx, buffSeconds(def.tier()), ChatFormatting.BLUE));
        for (String fx : def.debuffs()) tooltip.add(line(fx, debuffSeconds(def.tier()), ChatFormatting.RED));
        if (def.key()) {
            tooltip.add(Component.translatableWithFallback("comamigos_balance.boss_heart.key",
                    "Ingrediente da forja: agache para comer").withStyle(ChatFormatting.GOLD));
        }
    }

    private static Component line(String spec, int seconds, ChatFormatting color) {
        Parsed p = parse(spec);
        if (p == null) return Component.literal(" ?" + spec).withStyle(ChatFormatting.DARK_GRAY);
        int s = isDisorienting(p.effect()) ? Math.min(seconds, 30) : seconds;
        MutableComponent name = Component.translatable(p.effect().value().getDescriptionId());
        if (p.amplifier() > 0) name = name.append(" ").append(Component.translatable("enchantment.level." + (p.amplifier() + 1)));
        return Component.literal(" ").append(name).append(" (" + StringUtil.formatTickDuration(s * 20, 20f) + ")").withStyle(color);
    }
}
