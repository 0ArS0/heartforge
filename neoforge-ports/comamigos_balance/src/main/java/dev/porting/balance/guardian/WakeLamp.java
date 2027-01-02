package dev.porting.balance.guardian;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/** The Lamp of the Unburied: lit on open ground at night, and whose oil burns in it is who comes. It stands on the ground through the wake and goes back to whoever lit it. Never used up; it cools. */
public final class WakeLamp extends Item {
    /** How far from where somebody sleeps, and from another of them. */
    static final int HOMES = 64, OTHERS = 128;

    public WakeLamp(Properties p) { super(p); }

    static MutableComponent text(String key, Object... with) { return Component.translatable("comamigos_balance.vigilia." + key, with); }

    @Override public InteractionResult useOn(UseOnContext c) {
        Player p = c.getPlayer();
        if (p == null) return InteractionResult.PASS;
        ItemStack lamp = c.getItemInHand();
        if (!(c.getLevel() instanceof ServerLevel level) || !(p instanceof ServerPlayer sp)) return InteractionResult.CONSUME;
        String who = Wake.whose(lamp);
        BlockPos at = c.getClickedPos().above();
        Component no = refuses(level, at, lamp);
        if (no != null) {
            sp.displayClientMessage(no, true);
            return InteractionResult.CONSUME;
        }
        Vigil v = Wake.VIGIL.get().create(level);
        if (v == null) return InteractionResult.CONSUME;
        v.begin(at, who, sp, p.hasInfiniteMaterials() ? ItemStack.EMPTY : lamp.copyWithCount(1));
        if (!level.addFreshEntity(v)) return InteractionResult.CONSUME;
        lamp.consume(1, p);
        return InteractionResult.CONSUME;
    }

    /** Why no wake can be held here and now; null when it can. */
    private static Component refuses(ServerLevel level, BlockPos at, ItemStack lamp) {
        long hot = lamp.getOrDefault(Wake.COLD_AT, 0L) - level.getGameTime();
        if (hot > 0) return text("quente", rest(hot));
        if (!Wake.full(lamp)) return text("sem_oleo");
        if (level.getDifficulty() == Difficulty.PEACEFUL) return text("pacifico");
        if (level.dimension() != Level.OVERWORLD || !level.canSeeSky(at)) return text("sem_ceu");
        long hour = level.getDayTime() % 24000;
        if (hour < 13000 || hour > 21500) return text(hour > 21500 ? "tarde" : "dia");
        for (ServerPlayer q : level.players()) {
            BlockPos bed = q.getRespawnPosition();
            if (bed != null && q.getRespawnDimension() == level.dimension() && bed.distSqr(at) < HOMES * HOMES) return text("dormem");
        }
        if (level.getSharedSpawnPos().distSqr(at.atY(level.getSharedSpawnPos().getY())) < HOMES * HOMES) return text("dormem");
        AABB near = new AABB(at).inflate(OTHERS, 64, OTHERS);
        if (!level.getEntitiesOfClass(Guardian.class, near, g -> true).isEmpty() || !level.getEntitiesOfClass(Vigil.class, near).isEmpty()) return text("outro");
        int good = 0, all = 0;
        for (int dx = -7; dx <= 7; dx++) for (int dz = -7; dz <= 7; dz++) {
            if (dx * dx + dz * dz > 50) continue;
            all++;
            double y = Vigil.floor(level, at, dx, dz);
            if (Double.isNaN(y) || Math.abs(y - at.getY()) > 1.01) continue;
            BlockPos q = BlockPos.containing(at.getX() + dx, y + 0.01, at.getZ() + dz);
            boolean open = true;
            for (int k = 0; k < 4 && open; k++) open = level.getBlockState(q.above(k)).getCollisionShape(level, q.above(k)).isEmpty() && level.getFluidState(q.above(k)).isEmpty();
            if (open) good++;
        }
        return good < all * 0.85 ? text("apertado") : null;
    }

    static String rest(long ticks) {
        long m = Math.max(1, (ticks + 1199) / 1200);
        return m >= 60 ? m / 60 + " h " + (m % 60 < 10 ? "0" : "") + m % 60 + " min" : m + " min";
    }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player p, InteractionHand hand) {
        ItemStack lamp = p.getItemInHand(hand);
        if (!level.isClientSide) {
            long hot = lamp.getOrDefault(Wake.COLD_AT, 0L) - level.getGameTime();
            p.displayClientMessage(hot > 0 ? text("quente", rest(hot)) : Wake.full(lamp) ? text("pronta", Wake.name(Wake.whose(lamp))) : text("sem_oleo"), true);
        }
        return InteractionResultHolder.consume(lamp);
    }

    @Override public void appendHoverText(ItemStack s, TooltipContext ctx, List<Component> out, TooltipFlag flag) {
        out.add(text("lore").withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
        out.add(Wake.full(s) ? text("cheia", Wake.name(Wake.whose(s))).withStyle(ChatFormatting.GOLD) : text("seca").withStyle(ChatFormatting.DARK_RED));
        Level l = ctx.level();
        long hot = l == null ? 0 : s.getOrDefault(Wake.COLD_AT, 0L) - l.getGameTime();
        if (hot > 0) out.add(text("quente", rest(hot)).withStyle(ChatFormatting.DARK_AQUA));
        for (String k : List.of("como_1", "como_2", "como_3")) out.add(text(k).withStyle(ChatFormatting.DARK_GRAY));
    }
}
