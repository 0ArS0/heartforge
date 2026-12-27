package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.TntBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Demônio: "Toque Infernal" (comamigos_balance:fiend_infernal_touch, every tier). Right-click with an EMPTY main hand
 * works like a flint and steel without durability, reusing vanilla's own code on a temporary flint and steel:
 *  - always: what flint and steel lights (ItemAbilities.FIRESTARTER_LIGHT: campfires, candles, candle cakes and any
 *    modded block that answers to it) and TNT (TntBlock's own priming);
 *  - only while sneaking: plain fire on the clicked face (and so Nether portals). Without sneaking the click is left
 *    to vanilla, so doors, chests, levers, beds... keep working with an empty hand.
 * Runs on both sides like a real item use (the client is told the power by FiendSync); respects adventure mode, spawn
 * protection and claims (mayBuild / mayInteract / mayUseItemAt).
 */
public final class InfernalTouch {
    private InfernalTouch() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_infernal_touch");
    static final int COOLDOWN_TICKS = 10;              // one spark per half second (no double triggers)

    private static final Map<UUID, Long> SERVER_CD = new HashMap<>(), CLIENT_CD = new HashMap<>();

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(PlayerInteractEvent.RightClickBlock.class, InfernalTouch::onClick);
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> SERVER_CD.remove(e.getEntity().getUUID()));
    }

    private static boolean has(Player p) {
        if (p.level().isClientSide) return FiendSync.clientHas(FiendSync.TOUCH);
        return p instanceof ServerPlayer sp && OriginsCompat.hasPower(sp, POWER);
    }

    private static void onClick(PlayerInteractEvent.RightClickBlock e) {
        Player p = e.getEntity();
        if (e.getHand() != InteractionHand.MAIN_HAND || !p.getMainHandItem().isEmpty() || p.isSpectator() || !has(p)) return;
        Level l = e.getLevel();
        BlockPos pos = e.getPos();
        BlockHitResult hit = e.getHitVec();
        BlockState st = l.getBlockState(pos);
        ItemStack flint = new ItemStack(Items.FLINT_AND_STEEL);
        UseOnContext ctx = new UseOnContext(l, p, InteractionHand.MAIN_HAND, flint, hit) {};
        boolean tnt = st.getBlock() instanceof TntBlock;
        boolean lightable = st.getToolModifiedState(ctx, ItemAbilities.FIRESTARTER_LIGHT, true) != null;
        if (!tnt && !lightable && !p.isShiftKeyDown()) return;      // plain fire only on purpose (sneaking)
        if (!p.mayBuild() || !l.mayInteract(p, pos) || !p.mayUseItemAt(pos, hit.getDirection(), flint)) return;
        Map<UUID, Long> cds = l.isClientSide ? CLIENT_CD : SERVER_CD;
        long now = l.getGameTime();
        Long last = cds.get(p.getUUID());
        if (last != null && now - last >= 0 && now - last < COOLDOWN_TICKS) {
            e.setCanceled(true);                                    // swallow the repeat, don't fall back to vanilla
            e.setCancellationResult(InteractionResult.FAIL);
            return;
        }
        InteractionResult r = tnt ? st.useItemOn(flint, l, p, InteractionHand.MAIN_HAND, hit).result() : flint.useOn(ctx);
        if (!r.consumesAction()) return;
        cds.put(p.getUUID(), now);
        e.setCanceled(true);
        e.setCancellationResult(r);
        if (l instanceof ServerLevel sl) {
            LineageTrials.touched((net.minecraft.server.level.ServerPlayer) p, pos.relative(hit.getDirection()));
            Vec3 at = hit.getLocation();
            sl.sendParticles(ParticleTypes.FLAME, at.x, at.y, at.z, 6, 0.08, 0.08, 0.08, 0.01);
        }
    }
}
