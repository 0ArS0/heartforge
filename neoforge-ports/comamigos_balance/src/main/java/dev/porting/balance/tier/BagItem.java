package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.Style;
import net.minecraft.network.chat.TextColor;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.alchemy.Potion;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * Bolsa de recompensa das quests (Comum .. Mítica). Right-click rolls its loot table
 * {@code comamigos_balance:bags/<key>} (3 items: one Suprimento, one Material, one Tesouro); sneaking opens the whole
 * stack. The items go straight to the inventory and the client plays the opening animation ({@link BagNet}).
 * Tooltip (Shift) lists the chance of every item per group, from the generated {@link BagContents}.
 */
public class BagItem extends Item {
    private final BagContents.Bag bag;
    private final int rank;   // 0 = Comum .. 5 = Mítica
    private final ResourceKey<LootTable> table;

    public BagItem(Properties props, int rank) {
        super(props);
        this.rank = rank;
        this.bag = BagContents.BAGS[rank];
        this.table = ResourceKey.create(Registries.LOOT_TABLE, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "bags/" + bag.key()));
    }

    public int rank() {
        return rank;
    }

    public static Style style(int rank) {
        return Style.EMPTY.withColor(TextColor.fromRgb(BagContents.BAGS[rank].color())).withBold(rank >= 4);
    }

    @Override
    public Component getName(ItemStack stack) {
        return super.getName(stack).copy().withStyle(style(rank));
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return rank >= 3;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("comamigos_balance.bag.use").withStyle(ChatFormatting.GRAY));
        boolean shift = FMLEnvironment.dist.isClient() && dev.porting.balance.client.ClientKeys.shift();
        if (!shift) {
            tooltip.add(Component.translatable("comamigos_balance.bag.shift").withStyle(ChatFormatting.DARK_GRAY));
            return;
        }
        tooltip.add(Component.translatable("comamigos_balance.bag.header").withStyle(ChatFormatting.GOLD));
        for (BagContents.Slot s : bag.slots()) {
            tooltip.add(Component.translatable("comamigos_balance.bag.slot." + s.key()).withStyle(ChatFormatting.YELLOW));
            int total = s.total();
            for (BagContents.Line l : s.lines()) {
                float pct = 100f * l.weight() / total;
                String p = pct >= 9.95f ? String.valueOf(Math.round(pct))
                        : String.format(java.util.Locale.ROOT, pct < 1f ? "%.2f" : "%.1f", pct);
                MutableComponent line = Component.literal(String.format("  %4s%%  ", p)).withStyle(ChatFormatting.DARK_GRAY);
                line.append(describe(l).withStyle(QUALITY_FMT[l.quality()]));
                if (l.count() > 1) line.append(Component.literal(" x" + l.count()).withStyle(ChatFormatting.DARK_GRAY));
                tooltip.add(line);
            }
        }
    }

    private static final ChatFormatting[] QUALITY_FMT = {ChatFormatting.GRAY, ChatFormatting.GREEN, ChatFormatting.AQUA, ChatFormatting.GOLD};

    private static MutableComponent describe(BagContents.Line l) {
        String e = l.entry();
        if (e.startsWith("book:")) return Component.translatable("comamigos_balance.bag.book", e.substring(5));
        if (e.startsWith("treasure:")) return Component.translatable("comamigos_balance.bag.treasure", e.substring(9));
        if (e.startsWith("artifact:")) return Component.translatable("comamigos_balance.bag.artifact");
        if (e.startsWith("potion:")) {
            var h = BuiltInRegistries.POTION.getHolder(ResourceLocation.parse(e.substring(7)));
            if (h.isPresent()) return PotionContents.createItemStack(Items.POTION, h.get()).getHoverName().copy();
        }
        return BuiltInRegistries.ITEM.get(ResourceLocation.parse(e)).getDescription().copy();
    }

    /** Quality (0..3) of a rolled stack, looked up in its slot of the bag. */
    static int quality(BagContents.Slot slot, ItemStack st) {
        String id = BuiltInRegistries.ITEM.getKey(st.getItem()).toString();
        int fallback = -1;
        for (BagContents.Line l : slot.lines()) {
            String e = l.entry();
            boolean match;
            if (e.startsWith("artifact:")) match = id.startsWith("artifacts:");
            else if (e.startsWith("book:") || e.startsWith("treasure:")) match = st.is(Items.ENCHANTED_BOOK) || st.is(Items.BOOK);
            else if (e.startsWith("potion:")) {
                PotionContents pc = st.get(DataComponents.POTION_CONTENTS);
                match = pc != null && pc.potion().flatMap(Holder::unwrapKey).map(k -> k.location().toString().equals(e.substring(7))).orElse(false);
            } else match = id.equals(e);
            if (!match) continue;
            boolean special = !id.equals(e);   // artifact / book / potion: one line per kind
            if (special || l.count() == st.getCount()) return l.quality();
            if (fallback < 0) fallback = l.quality();
        }
        return Math.max(0, fallback);
    }

    private int bestQuality(ItemStack st) {
        int q = 0;
        for (BagContents.Slot s : bag.slots()) q = Math.max(q, quality(s, st));
        return q;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer sp) || !(level instanceof ServerLevel sl)) {
            return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
        }
        int n = sp.isShiftKeyDown() ? stack.getCount() : 1;
        LootTable lt = sl.getServer().reloadableRegistries().getLootTable(table);
        LootParams params = new LootParams.Builder(sl)
                .withParameter(LootContextParams.ORIGIN, sp.position())
                .withParameter(LootContextParams.THIS_ENTITY, sp)
                .withLuck(sp.getLuck())
                .create(LootContextParamSets.GIFT);
        List<ItemStack> shown = new ArrayList<>();
        List<Integer> quality = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            // one stack per pool, in slot order - except unstackable items (2 totems), which come split in a row:
            // join those back so each rolled entry lines up with its slot
            List<ItemStack> rolled = new ArrayList<>();
            for (ItemStack d : lt.getRandomItems(params)) {
                ItemStack last = rolled.isEmpty() ? null : rolled.get(rolled.size() - 1);
                if (last != null && ItemStack.isSameItemSameComponents(last, d)) last.grow(d.getCount());
                else rolled.add(d.copy());
                ItemHandlerHelper.giveItemToPlayer(sp, d);
            }
            for (int k = 0; k < rolled.size(); k++) {
                ItemStack d = rolled.get(k);
                int q = rolled.size() == bag.slots().length ? quality(bag.slots()[k], d) : bestQuality(d);
                merge(shown, quality, d, q);
            }
        }
        if (!sp.getAbilities().instabuild) stack.shrink(n);
        sp.getCooldowns().addCooldown(this, 10);
        BagNet.sendOpen(sp, rank, n, shown, quality);
        return InteractionResultHolder.consume(stack);
    }

    /** Several bags at once: same items are added up (keeping the best quality), so the animation stays readable. */
    private static void merge(List<ItemStack> shown, List<Integer> quality, ItemStack d, int q) {
        for (int i = 0; i < shown.size(); i++) {
            ItemStack s = shown.get(i);
            if (ItemStack.isSameItemSameComponents(s, d)) {
                s.grow(d.getCount());
                quality.set(i, Math.max(quality.get(i), q));
                return;
            }
        }
        shown.add(d);
        quality.add(q);
    }
}
