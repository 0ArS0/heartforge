package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Admin helper (op 4): /heartforge auditgear writes gear_audit.csv (every weapon/armor/tool/ranged item + stats + tier). */
public final class GearAudit {
    private GearAudit() {}

    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET, EquipmentSlot.BODY};

    public static void register(CommandDispatcher<CommandSourceStack> d) {
        // compasstest: resolves every Bússola da Forja target from the world spawn (structure/biome), writes compass_test.txt
        d.register(Commands.literal("heartforge").then(Commands.literal("compasstest").requires(s -> s.hasPermission(4)).executes(c -> {
            var server = c.getSource().getServer();
            List<String> out = new ArrayList<>();
            for (BossCompass.Entry e : BossCompass.all()) {
                var dimKey = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION, e.dimension());
                var lvl = server.getLevel(dimKey);
                if ("summon".equals(e.mode())) { out.add(e.boss() + " | summon | book pages " + e.book().size()); continue; }
                if (lvl == null) { out.add(e.boss() + " | NO DIMENSION " + e.dimension()); continue; }
                long t0 = System.currentTimeMillis();
                var from = lvl.getSharedSpawnPos();
                var pos = "biome".equals(e.mode()) ? BossCompassItem.findBiome(lvl, from, e.targets()) : BossCompassItem.findStructure(lvl, from, e.targets());
                out.add(e.boss() + " | " + e.mode() + " | " + e.dimension() + " | " + (pos == null ? "NOT FOUND" : (int) Math.sqrt(pos.distSqr(from)) + " blocks")
                        + " | " + (System.currentTimeMillis() - t0) + " ms | " + e.targets());
            }
            // every recipe that makes the compass, with the boss it writes into the result
            for (var holder : server.getRecipeManager().getRecipes()) {
                ItemStack res = holder.value().getResultItem(server.registryAccess());
                if (res.is(ModItems.BOSS_COMPASS.get()) || res.is(ModItems.BOSS_COMPASS_ATTUNED.get())) {
                    out.add("RECIPE " + holder.id() + " | " + net.minecraft.core.registries.BuiltInRegistries.RECIPE_TYPE.getKey(holder.value().getType())
                            + " | boss=" + BossCompassItem.boss(res));
                }
            }
            try {
                Files.write(Path.of("compass_test.txt"), out);
            } catch (Exception ex) {
                c.getSource().sendFailure(Component.literal(ex.toString()));
            }
            c.getSource().sendSuccess(() -> Component.literal("compass test " + out.size()), true);
            return out.size();
        })));
        // ids_*.txt: every registered item / entity / advancement id (used to validate the quest book generator)
        d.register(Commands.literal("heartforge").then(Commands.literal("dumpids").requires(s -> s.hasPermission(4)).executes(c -> {
            try {
                List<String> items = new ArrayList<>(), ents = new ArrayList<>(), advs = new ArrayList<>();
                BuiltInRegistries.ITEM.keySet().forEach(k -> items.add(k.toString()));
                BuiltInRegistries.ENTITY_TYPE.keySet().forEach(k -> ents.add(k.toString()));
                c.getSource().getServer().getAdvancements().getAllAdvancements().forEach(a -> advs.add(a.id().toString()));
                java.util.Collections.sort(items);
                java.util.Collections.sort(ents);
                java.util.Collections.sort(advs);
                Files.write(Path.of("ids_items.txt"), items);
                Files.write(Path.of("ids_entities.txt"), ents);
                Files.write(Path.of("ids_advancements.txt"), advs);
                var ra = c.getSource().getServer().registryAccess();
                List<String> structs = new ArrayList<>(), biomes = new ArrayList<>();
                ra.registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE).holders().forEach(h -> {
                    StringBuilder sb = new StringBuilder(h.key().location().toString());
                    h.tags().forEach(t -> sb.append(" #").append(t.location()));
                    structs.add(sb.toString());
                });
                ra.registryOrThrow(net.minecraft.core.registries.Registries.BIOME).holders().forEach(h -> {
                    StringBuilder sb = new StringBuilder(h.key().location().toString());
                    h.tags().forEach(t -> sb.append(" #").append(t.location()));
                    biomes.add(sb.toString());
                });
                java.util.Collections.sort(structs);
                java.util.Collections.sort(biomes);
                Files.write(Path.of("ids_structures.txt"), structs);
                Files.write(Path.of("ids_biomes.txt"), biomes);
                c.getSource().sendSuccess(() -> Component.literal("dumped ids " + items.size() + "/" + ents.size() + "/" + advs.size()), true);
                return 1;
            } catch (Exception ex) {
                c.getSource().sendFailure(Component.literal(ex.toString()));
                return 0;
            }
        })));
        d.register(Commands.literal("heartforge").then(Commands.literal("auditgear").requires(s -> s.hasPermission(4)).executes(c -> {
            List<String> rows = new ArrayList<>();
            rows.add("id;kind;tier;damage;speed;armor;toughness;durability;rarity;class;tags");
            for (Item item : BuiltInRegistries.ITEM) {
                ItemStack st = new ItemStack(item);
                double[] dmg = {0}, spd = {0};
                st.forEachModifier(EquipmentSlot.MAINHAND, (a, m) -> {
                    if (m.operation() != AttributeModifier.Operation.ADD_VALUE) return;
                    if (a.is(Attributes.ATTACK_DAMAGE)) dmg[0] += m.amount();
                    if (a.is(Attributes.ATTACK_SPEED)) spd[0] += m.amount();
                });
                double[] arm = {0}, tough = {0};
                for (EquipmentSlot slot : ARMOR) {
                    double[] a1 = {0}, t1 = {0};
                    st.forEachModifier(slot, (a, m) -> {
                        if (m.operation() != AttributeModifier.Operation.ADD_VALUE) return;
                        if (a.is(Attributes.ARMOR)) a1[0] += m.amount();
                        if (a.is(Attributes.ARMOR_TOUGHNESS)) t1[0] += m.amount();
                    });
                    arm[0] = Math.max(arm[0], a1[0]);
                    tough[0] = Math.max(tough[0], t1[0]);
                }
                boolean tool = TierLocks.isTool(st), ranged = TierLocks.isRanged(st);
                String cls = item.getClass().getName();
                boolean curio = item.builtInRegistryHolder().tags().anyMatch(t -> t.location().getNamespace().equals("curios"));
                boolean shield = st.canPerformAction(net.neoforged.neoforge.common.ItemAbilities.SHIELD_BLOCK);
                boolean book = cls.toLowerCase().contains("spellbook") || cls.toLowerCase().contains("staff");
                String kind = dmg[0] > 0 && !tool ? "melee" : tool ? "tool" : ranged ? "ranged" : arm[0] > 0 ? "armor" : shield ? "shield"
                        : book ? "magic" : curio ? "curio" : null;
                if (kind == null) continue;
                StringBuilder tags = new StringBuilder();
                item.builtInRegistryHolder().tags().filter(t -> t.location().getNamespace().equals("curios"))
                        .forEach(t -> tags.append(t.location().getPath()).append(','));
                rows.add(String.join(";", BuiltInRegistries.ITEM.getKey(item).toString(), kind, String.valueOf(TierLocks.required(st)),
                        fmt(dmg[0]), fmt(spd[0]), fmt(arm[0]), fmt(tough[0]), String.valueOf(st.getMaxDamage()),
                        st.getRarity().name(), cls, tags.toString()));
            }
            try {
                Files.write(Path.of("gear_audit.csv"), rows);
            } catch (Exception ex) {
                c.getSource().sendFailure(Component.literal(ex.toString()));
                return 0;
            }
            int n = rows.size() - 1;
            c.getSource().sendSuccess(() -> Component.literal("audited " + n), true);
            return n;
        })));
    }

    private static String fmt(double v) {
        return String.format(java.util.Locale.ROOT, "%.2f", v);
    }
}
