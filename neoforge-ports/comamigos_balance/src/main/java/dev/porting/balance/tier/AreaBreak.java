package dev.porting.balance.tier;

import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Clearing an area with the building tool. Bare hands take down one block at a time; a whole sweep needs one of two
 * things:
 * - the Manopla de Demolição in the other hand: any block that can be broken, as many per sweep as the group's hearts
 *   allow, each one still asking for its proper tool in the main hand;
 * - a tool carrying Demolição: only loose, simple ground and growth (earth, sand, gravel, leaves, plants), 32 / 96 /
 *   256 per sweep by level, all of it worn off that one tool.
 * Either way each block costs the tool one use, and a tool down to its last use is never spent: nothing breaks in the
 * hand, and whatever could not be paid for stays standing.
 */
public final class AreaBreak {
    private AreaBreak() {}

    /** Blocks per sweep with the gauntlet, by the group's tier (index 1..8). */
    private static final int[] GAUNTLET = {0, 32, 32, 64, 128, 256, 256, 256, 256};
    /** Blocks per sweep by level of Demolição. */
    private static final int[] ENCHANT = {0, 32, 96, 256};

    public static final ResourceKey<Enchantment> DEMOLITION = ResourceKey.create(Registries.ENCHANTMENT,
            ResourceLocation.fromNamespaceAndPath("comamigos_balance", "demolition"));
    public static final TagKey<Block> SIMPLE = TagKey.create(Registries.BLOCK,
            ResourceLocation.fromNamespaceAndPath("comamigos_balance", "demolition_simple"));

    private static final class Sweep {
        int done;
        boolean told;
    }

    private static final ThreadLocal<Sweep> SWEEP = ThreadLocal.withInitial(Sweep::new);

    /** Loads the building tool's handler as the world starts, so a rule that failed to attach shows at once and not as free breaking later. */
    public static void register(net.neoforged.bus.api.IEventBus bus) {
        bus.addListener(net.neoforged.neoforge.event.server.ServerAboutToStartEvent.class, e -> {
            if (!net.neoforged.fml.ModList.get().isLoaded("effortlessbuilding")) return;
            try {
                Class.forName("neoforge.nl.requios.effortlessbuilding.network.PacketHandler");
                org.slf4j.LoggerFactory.getLogger("AreaBreak").info("area break rules attached");
            } catch (ClassNotFoundException x) {
                org.slf4j.LoggerFactory.getLogger("AreaBreak").error("area break rules NOT attached: {}", x.toString());
            }
        });
    }

    private static java.lang.reflect.Method toolTracked;
    private static boolean toolLooked;

    /** Put there by the company (our own record) or by this player with the building tool (the tool's own memory). */
    private static boolean own(ServerPlayer p, net.minecraft.core.BlockPos pos) {
        if (PlacedBlocks.has(p.serverLevel(), pos)) return true;
        try {
            if (!toolLooked) {
                toolLooked = true;
                toolTracked = Class.forName("neoforge.nl.requios.effortlessbuilding.utilities.PlacedBlockTracker")
                        .getMethod("isTracked", java.util.UUID.class, ResourceKey.class, net.minecraft.core.BlockPos.class);
            }
            return toolTracked != null && (Boolean) toolTracked.invoke(null, p.getUUID(), p.level().dimension(), pos);
        } catch (ReflectiveOperationException | RuntimeException e) {
            toolTracked = null;
            return false;
        }
    }

    public static void begin() {
        SWEEP.set(new Sweep());
    }

    private static boolean needsTool(BlockState s) {
        return s.is(BlockTags.MINEABLE_WITH_PICKAXE) || s.is(BlockTags.MINEABLE_WITH_AXE)
                || s.is(BlockTags.MINEABLE_WITH_SHOVEL) || s.is(BlockTags.MINEABLE_WITH_HOE);
    }

    private static boolean spent(ItemStack st) {
        return st.isDamageableItem() && st.getMaxDamage() - st.getDamageValue() < 2;
    }

    public static int demolition(ServerPlayer p, ItemStack st) {
        if (st.isEmpty()) return 0;
        Holder<Enchantment> h = p.level().registryAccess().lookupOrThrow(Registries.ENCHANTMENT).get(DEMOLITION).orElse(null);
        return h == null ? 0 : Math.min(3, EnchantmentHelper.getItemEnchantmentLevel(h, st));
    }

    public static int gauntletReach(int tier) {
        return GAUNTLET[Math.max(1, Math.min(8, tier))];
    }

    private static boolean refuse(ServerPlayer p, Sweep w, String key, String fallback) {
        if (!w.told) {
            w.told = true;
            p.displayClientMessage(Component.translatableWithFallback(key, fallback).withStyle(ChatFormatting.GOLD), true);
        }
        return false;
    }

    /** Asked for every block of the sweep, in order; false leaves the block standing. */
    public static boolean pay(ServerPlayer p, BlockState s, net.minecraft.core.BlockPos pos) {
        if (p.isCreative()) return true;
        // what no tool can break (bedrock, portal frames, barriers) stays, whoever asks and with whatever in hand
        if (s.getDestroySpeed(p.level(), pos != null ? pos : p.blockPosition()) < 0f) return refuse(p, SWEEP.get(),
                "comamigos_balance.area_break.unbreakable", "Isto não cede a ferramenta nenhuma.");
        // their own work comes apart freely: no gauntlet, no enchantment, no limit of ours
        if (pos != null && own(p, pos)) {
            PlacedBlocks.forget(p.serverLevel(), pos);
            return true;
        }
        Sweep w = SWEEP.get();
        ItemStack hand = p.getMainHandItem();
        boolean gauntlet = p.getOffhandItem().getItem() instanceof DemolitionGauntletItem;
        int level = demolition(p, hand);
        if (w.done == 0 && !w.told) org.slf4j.LoggerFactory.getLogger("AreaBreak").info("area sweep by {} holding {} gauntlet={} demolition={}",
                p.getGameProfile().getName(), hand.getItem(), gauntlet, level);
        if (!gauntlet && level == 0) return refuse(p, w, "comamigos_balance.area_break.none",
                "Sem a Manopla de Demolição na outra mão, ou uma ferramenta que carregue Demolição, só se derruba um bloco por vez.");
        int reach = Math.max(gauntlet ? gauntletReach(TierData.get(p.server).tier()) : 0, ENCHANT[level]);
        if (w.done >= reach) return refuse(p, w, "comamigos_balance.area_break.limit",
                "Seus braços não dão conta de mais que isso de uma vez: o resto ficou de pé.");
        boolean hard = s.getDestroySpeed(p.level(), p.blockPosition()) > 0f;
        if (!gauntlet) {
            // the enchanted tool alone: loose ground and growth only, and every block is worn off that tool
            if (hard && !s.is(SIMPLE)) return refuse(p, w, "comamigos_balance.area_break.simple",
                    "Demolição só solta o que é frouxo: terra, areia, folhas. O que é firme pede a Manopla.");
            if (hard) {
                // whatever it loosens, it loosens only under a tool fit for that block
                if (s.requiresCorrectToolForDrops() && !hand.isCorrectToolForDrops(s)) return refuse(p, w, "comamigos_balance.area_break.tool",
                        "Sem a ferramenta certa em mãos, ou com ela já no fim, parte do trabalho ficou de pé.");
                if (spent(hand)) return refuse(p, w, "comamigos_balance.area_break.tool",
                        "Sem a ferramenta certa em mãos, ou com ela já no fim, parte do trabalho ficou de pé.");
                if (hand.isDamageableItem()) hand.hurtAndBreak(1, p, EquipmentSlot.MAINHAND);
            }
        } else if (hard && needsTool(s)) {
            if (hand.isEmpty() || !hand.isCorrectToolForDrops(s) || spent(hand)) return refuse(p, w, "comamigos_balance.area_break.tool",
                    "Sem a ferramenta certa em mãos, ou com ela já no fim, parte do trabalho ficou de pé.");
            if (hand.isDamageableItem()) hand.hurtAndBreak(1, p, EquipmentSlot.MAINHAND);
        }
        w.done++;
        return true;
    }
}
