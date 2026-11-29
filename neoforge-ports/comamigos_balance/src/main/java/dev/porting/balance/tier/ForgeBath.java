package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * Demônio Ascendido: "Banho de Forja" (comamigos_balance:fiend_forge_bath, granted by the Fiend's tier_powers at tier 2
 * = Ascendido and kept at Ápice). While fully submerged in lava (eyes in lava):
 *  1. Cura   - HEAL_PER_SECOND every second.
 *  2. Forja  - every SMELT_INTERVAL_TICKS one raw ore (tag c:raw_materials) held in the main hand (else the offhand)
 *              becomes its SMELTING (else BLASTING) result, like DragonBreath.cookHeldMeat. Only when the result fits
 *              in the hand or the inventory: nothing is ever dropped into the lava.
 * The lava itself does not hurt him: origins_fantasy:fire_reduction (prevent_action fire) cancels every is_fire damage.
 */
public final class ForgeBath {
    private ForgeBath() {}

    public static final ResourceLocation POWER = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "fiend_forge_bath");
    static final TagKey<Item> RAW = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("c", "raw_materials"));

    static final int SMELT_INTERVAL_TICKS = 60;        // one ore every 3 s of bath
    static final float HEAL_PER_SECOND = 2.0f;         // 1 heart per second
    static final int WARMUP_SECONDS = 2;               // must soak 2 s before the bath starts working

    private static final Map<UUID, Integer> SOAK = new HashMap<>();   // ticks in the bath since the last smelt
    private static final Map<UUID, Integer> IN_LAVA = new HashMap<>(); // seconds fully submerged in a row

    public static void register(IEventBus bus) {
        if (!ModList.get().isLoaded("neoorigins")) return;
        bus.addListener(ServerTickEvent.Post.class, e -> {
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                if (sp.tickCount % 20 == 0) tick(sp);
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            SOAK.remove(e.getEntity().getUUID());
            IN_LAVA.remove(e.getEntity().getUUID());
        });
    }

    private static void tick(ServerPlayer sp) {
        if (!sp.isAlive() || sp.isSpectator() || !sp.isEyeInFluid(FluidTags.LAVA) || !OriginsCompat.hasPower(sp, POWER)) {
            SOAK.remove(sp.getUUID());
            IN_LAVA.remove(sp.getUUID());
            return;
        }
        if (IN_LAVA.merge(sp.getUUID(), 1, Integer::sum) <= WARMUP_SECONDS) return;   // the forge needs a moment to heat
        ServerLevel l = sp.serverLevel();
        if (sp.getHealth() < sp.getMaxHealth()) {
            sp.heal(HEAL_PER_SECOND);
            l.sendParticles(ParticleTypes.LAVA, sp.getX(), sp.getY() + 1.0, sp.getZ(), 2, 0.3, 0.4, 0.3, 0.0);
        }
        int soak = SOAK.merge(sp.getUUID(), 20, Integer::sum);
        if (soak < SMELT_INTERVAL_TICKS) return;
        if (smeltHeld(sp, l, InteractionHand.MAIN_HAND) || smeltHeld(sp, l, InteractionHand.OFF_HAND)) SOAK.put(sp.getUUID(), 0);
    }

    /** One raw ore in that hand becomes its ingot (SMELTING, else BLASTING). */
    private static boolean smeltHeld(ServerPlayer sp, ServerLevel l, InteractionHand hand) {
        ItemStack held = sp.getItemInHand(hand);
        if (held.isEmpty() || !held.is(RAW)) return false;
        SingleRecipeInput in = new SingleRecipeInput(held.copyWithCount(1));
        var recipe = l.getRecipeManager().getRecipeFor(RecipeType.SMELTING, in, l).map(r -> r.value().getResultItem(l.registryAccess()));
        if (recipe.isEmpty() || recipe.get().isEmpty()) {
            recipe = l.getRecipeManager().getRecipeFor(RecipeType.BLASTING, in, l).map(r -> r.value().getResultItem(l.registryAccess()));
        }
        if (recipe.isEmpty() || recipe.get().isEmpty()) return false;
        ItemStack out = recipe.get().copy();
        boolean fits = held.getCount() == 1 || sp.getInventory().getSlotWithRemainingSpace(out) >= 0 || sp.getInventory().getFreeSlot() >= 0;
        if (!fits) return false;                           // a full inventory would drop the ingot into the lava
        held.shrink(1);
        if (held.isEmpty()) sp.setItemInHand(hand, out);
        else ItemHandlerHelper.giveItemToPlayer(sp, out);
        l.sendParticles(ParticleTypes.FLAME, sp.getX(), sp.getEyeY() - 0.4, sp.getZ(), 8, 0.25, 0.15, 0.25, 0.02);
        l.playSound(null, sp.getX(), sp.getEyeY(), sp.getZ(), SoundEvents.LAVA_POP, SoundSource.PLAYERS, 0.8f, 1.2f);
        sp.displayClientMessage(Component.translatable("comamigos_balance.forge_bath.smelted").withStyle(ChatFormatting.GOLD), true);
        return true;
    }
}
