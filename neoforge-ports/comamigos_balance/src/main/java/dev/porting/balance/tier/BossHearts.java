package dev.porting.balance.tier;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.GsonHelper;
import net.minecraft.util.profiling.ProfilerFiller;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

/**
 * data/&lt;ns&gt;/comamigos_boss_hearts/*.json: {"entity": "cataclysm:scylla", "item": "comamigos_balance:scylla_heart", "count": 1}.
 * The heart drops on the ground where the boss fell (lava-proof, never despawns, glowing); into the void it goes to the fighter.
 */
public final class BossHearts extends SimpleJsonResourceReloadListener {
    private static final Gson GSON = new Gson();
    private static volatile Map<ResourceLocation, ItemStack> DROPS = Map.of();
    /** Entities already rewarded (death and "removed as killed" can both fire for the same boss). */
    private static final Map<UUID, Boolean> DONE = Collections.synchronizedMap(new LinkedHashMap<>(64, 0.75f, false) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<UUID, Boolean> e) {
            return size() > 256;
        }
    });

    public BossHearts() {
        super(GSON, "comamigos_boss_hearts");
    }

    @Override
    protected void apply(Map<ResourceLocation, JsonElement> files, ResourceManager rm, ProfilerFiller profiler) {
        Map<ResourceLocation, ItemStack> m = new HashMap<>();
        files.forEach((id, json) -> {
            try {
                JsonObject o = json.getAsJsonObject();
                ResourceLocation ent = ResourceLocation.parse(GsonHelper.getAsString(o, "entity"));
                ResourceLocation item = ResourceLocation.parse(GsonHelper.getAsString(o, "item"));
                if (!BuiltInRegistries.ENTITY_TYPE.containsKey(ent) || !BuiltInRegistries.ITEM.containsKey(item)) return;
                Item it = BuiltInRegistries.ITEM.get(item);
                m.put(ent, new ItemStack(it, GsonHelper.getAsInt(o, "count", 1)));
            } catch (RuntimeException ex) {
                org.slf4j.LoggerFactory.getLogger("comamigos_balance").warn("Bad boss heart file {}: {}", id, ex.toString());
            }
        });
        DROPS = Map.copyOf(m);
    }

    /** Called on death (and on removal-as-killed for bosses that skip death, like the Ender Dragon). */
    public static void onBossDeath(LivingEntity boss, Entity killer) {
        if (!(boss.level() instanceof ServerLevel level)) return;
        ResourceLocation type = EntityType.getKey(boss.getType());
        ItemStack drop = DROPS.get(type);
        boolean obsidilith = type.toString().equals("bosses_of_mass_destruction:obsidilith");
        if (drop == null && !obsidilith && !(boss instanceof dev.porting.balance.guardian.Guardian)) return;
        if (boss instanceof dev.porting.balance.guardian.Guardian g && !g.gone()) return;      // he is still falling: what he leaves is there when he is gone
        if (DONE.putIfAbsent(boss.getUUID(), Boolean.TRUE) != null) return;

        if (obsidilith) {
            if (Tiers.current(level.getServer()) >= TierData.MAX) dev.porting.balance.guardian.Rift.wakes(level, boss.position());      // it was only the lid
            else level.getServer().getPlayerList().broadcastSystemMessage(Component.translatableWithFallback(
                    "comamigos_balance.victory.too_early", "O Obsidilith caiu, e a pedra não se abriu: o que dorme nela só acorda no %s.",
                    Tiers.name(TierData.MAX)).withStyle(ChatFormatting.GRAY), false);
        }
        if (type.toString().equals("comamigos_balance:a_forja_de_coracoes")) Tiers.victory(level.getServer());
        if (drop == null) return;

        // The heart drops on the ground where the boss fell, like any loot. It counts when a player brought the boss
        // down (killer, owner of the killing pet, last hit within 5 s) or when players were fighting nearby (a boss
        // that burns, falls or is finished by its own fire). A boss alone, far from everyone, gives nothing.
        ServerPlayer credit = null;
        Entity k = killer;
        if (k != null && !(k instanceof Player) && k instanceof net.minecraft.world.entity.OwnableEntity own && own.getOwner() instanceof ServerPlayer o) credit = o;
        if (k instanceof ServerPlayer sp) credit = sp;
        if (credit == null && boss.getKillCredit() instanceof ServerPlayer sp) credit = sp;
        Player near = level.getNearestPlayer(boss.getX(), boss.getY(), boss.getZ(), 48, p -> !p.isSpectator());
        var src = boss.getLastDamageSource();
        org.slf4j.LoggerFactory.getLogger("comamigos_balance").info("Boss {} died at {} (cause {}, killer {}, credit {}, near {})",
                type, boss.blockPosition().toShortString(), src == null ? "?" : src.getMsgId(),
                killer == null ? "-" : EntityType.getKey(killer.getType()),
                credit == null ? "-" : credit.getGameProfile().getName(), near == null ? "-" : near.getGameProfile().getName());
        if (credit == null && near == null) return;
        ItemStack stack = drop.copy();
        stack.set(net.minecraft.core.component.DataComponents.FIRE_RESISTANT, net.minecraft.util.Unit.INSTANCE);   // lava-proof
        Component itemName = stack.getHoverName();
        double y = boss.getY() + 0.5;
        if (y < level.getMinBuildHeight() + 2 || level.dimension() == net.minecraft.world.level.Level.END && boss.getY() < 10) {
            // fell into the void: no ground to drop on, hand it to whoever fought it
            ServerPlayer to = credit != null ? credit : (ServerPlayer) near;
            TierLocks.giveOrDrop(to, stack);
        } else {
            ItemEntity it = new ItemEntity(level, boss.getX(), y, boss.getZ(), stack);
            it.setDefaultPickUpDelay();
            it.setUnlimitedLifetime();
            it.setGlowingTag(true);
            level.addFreshEntity(it);
        }
        level.getServer().getPlayerList().broadcastSystemMessage(Component.translatableWithFallback("comamigos_balance.boss_heart_drop",
                "%s tombou e deixou cair %s!", boss.getDisplayName(), itemName).withStyle(ChatFormatting.LIGHT_PURPLE), false);
    }
}
