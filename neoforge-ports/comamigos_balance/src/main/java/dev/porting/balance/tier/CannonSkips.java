package dev.porting.balance.tier;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * A schematic cannon stopped for want of a material can be told to leave that material aside: crouch and touch it
 * with an empty hand, and from then on it passes over every block that asks for it, while still stopping for anything
 * else that is missing. Touching it the same way when it is not waiting for anything wipes the list.
 * The cannon side lives in CannonSkipMixin.
 */
public interface CannonSkips {
    /** Adds the material the cannon is waiting for, or wipes the list when it waits for none. True if anything changed. */
    boolean hf$touch(ServerPlayer player);

    ResourceLocation CANNON = ResourceLocation.fromNamespaceAndPath("create", "schematicannon");

    static void register(IEventBus bus) {
        bus.addListener(PlayerInteractEvent.RightClickBlock.class, e -> {
            if (!e.getEntity().isShiftKeyDown() || !e.getEntity().getMainHandItem().isEmpty()
                    || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;
            if (!CANNON.equals(BuiltInRegistries.BLOCK.getKey(e.getLevel().getBlockState(e.getPos()).getBlock()))) return;
            if (e.getEntity() instanceof ServerPlayer p && e.getLevel().getBlockEntity(e.getPos()) instanceof CannonSkips c) c.hf$touch(p);
            e.setCanceled(true);
            e.setCancellationResult(net.minecraft.world.InteractionResult.SUCCESS);
        });
    }
}
