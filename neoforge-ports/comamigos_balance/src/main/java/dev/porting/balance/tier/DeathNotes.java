package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.component.LodestoneTracker;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Where did I fall? After respawning the player gets ONE line, a "Bússola do Corpo" pointing at the last corpse and a
 * "Registro de Mortes" (paper): right-click lists the last deaths in chat, clicking an entry re-points the compass.
 * Both items are soulbound (removed before the corpse takes the inventory, re-given on respawn), so they never pile up.
 */
public final class DeathNotes {
    private DeathNotes() {}

    private static final String KEY = "heartforge_deaths", TAG = "hf_death";
    private static final int MAX = 10;

    public static void register(IEventBus bus) {
        bus.addListener(EventPriority.HIGHEST, LivingDeathEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp)) return;
            ListTag list = deaths(sp);
            CompoundTag d = new CompoundTag();
            BlockPos p = sp.blockPosition();
            d.putInt("x", p.getX()); d.putInt("y", p.getY()); d.putInt("z", p.getZ());
            d.putString("dim", sp.level().dimension().location().toString());
            d.putLong("day", sp.level().getDayTime() / 24000L + 1);
            list.add(0, d);
            while (list.size() > MAX) list.remove(list.size() - 1);
            store(sp).put(KEY, list);
            store(sp).putInt("heartforge_death_sel", 0);
            var inv = sp.getInventory();                       // keep our two items out of the corpse
            for (int i = 0; i < inv.getContainerSize(); i++) if (ours(inv.getItem(i))) inv.setItem(i, ItemStack.EMPTY);
        });
        if (System.getProperty("heartforge.photo") != null) {      // test rig only: says whether a player's death went through
            bus.addListener(EventPriority.LOWEST, true, LivingDeathEvent.class, e -> {
                if (e.getEntity() instanceof ServerPlayer sp)
                    org.slf4j.LoggerFactory.getLogger("DeathNotes").info("PHOTO death canceled={} health={} recorded={}", e.isCanceled(), sp.getHealth(), deaths(sp).size());
            });
            bus.addListener(EventPriority.LOWEST, true, net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent.class, e -> {
                if (e.getEntity() instanceof ServerPlayer)
                    org.slf4j.LoggerFactory.getLogger("DeathNotes").info("PHOTO damage {} amount={} canceled={}", e.getSource().getMsgId(), e.getAmount(), e.isCanceled());
            });
        }
        bus.addListener(EventPriority.HIGHEST, LivingDropsEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer) e.getDrops().removeIf(ie -> ours(ie.getItem()));
        });
        bus.addListener(PlayerEvent.PlayerRespawnEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || e.isEndConquered()) return;
            ListTag list = deaths(sp);
            if (list.isEmpty()) return;
            CompoundTag d = list.getCompound(0);
            sp.sendSystemMessage(Component.literal("☠ Seu corpo tombou em ").withStyle(ChatFormatting.DARK_RED)
                    .append(coords(d)).append(Component.literal(" " + where(d) + ".").withStyle(ChatFormatting.DARK_RED))
                    .append(Component.literal(" A Bússola do Corpo aponta para ele; o Registro de Mortes guarda os outros.")
                            .withStyle(ChatFormatting.GRAY)));
            give(sp, compass(d, 0));
            give(sp, ledger(list.size()));
        });
        bus.addListener(PlayerInteractEvent.RightClickItem.class, e -> {
            if (!isLedger(e.getItemStack())) return;
            e.setCanceled(true);
            e.setCancellationResult(InteractionResult.SUCCESS);
            if (e.getEntity() instanceof ServerPlayer sp) showList(sp);
        });
        bus.addListener(RegisterCommandsEvent.class, e -> registerCommand(e.getDispatcher()));
        bus.addListener(net.neoforged.neoforge.event.tick.PlayerTickEvent.Post.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && sp.tickCount % 20 == 0) glow(sp);
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> GLOWING.remove(e.getEntity().getUUID()));
    }

    // ------------------------------------------------------------------ the chosen body shines for its owner
    private static final int NEAR = 48;
    private static final net.minecraft.network.syncher.EntityDataAccessor<Byte> FLAGS =
            net.minecraft.network.syncher.EntityDataSerializers.BYTE.createAccessor(0);     // Entity's shared flags
    private static final ResourceLocation CORPSE = ResourceLocation.parse("corpse:corpse");
    private static final java.util.Map<java.util.UUID, java.util.Set<Integer>> GLOWING = new java.util.HashMap<>();
    private static java.lang.reflect.Method corpseOwner;

    /** Close to the death the compass is tuned to, and with that compass in hand, the player's own body there is outlined: only they see it. */
    private static void glow(ServerPlayer sp) {
        java.util.Set<Integer> now = new java.util.HashSet<>();
        ListTag list = deaths(sp);
        int sel = store(sp).getInt("heartforge_death_sel");
        boolean holding = isCompass(sp.getMainHandItem()) || isCompass(sp.getOffhandItem());   // the needle is what reveals it
        if (holding && sel < list.size()) {
            CompoundTag d = list.getCompound(sel);
            BlockPos at = new BlockPos(d.getInt("x"), d.getInt("y"), d.getInt("z"));
            if (sp.level().dimension().location().toString().equals(d.getString("dim")) && at.closerToCenterThan(sp.position(), NEAR)) {
                var box = new net.minecraft.world.phys.AABB(at).inflate(16, 16, 16).expandTowards(0, -64, 0);   // a body may have fallen
                for (var en : sp.level().getEntities(sp, box, x -> CORPSE.equals(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(x.getType())))) {
                    if (!sp.getUUID().equals(owner(en))) continue;
                    now.add(en.getId());
                    flags(sp, en, true);
                }
            }
        }
        java.util.Set<Integer> before = GLOWING.getOrDefault(sp.getUUID(), java.util.Set.of());
        for (int id : before) {
            if (now.contains(id)) continue;
            var en = sp.level().getEntity(id);
            if (en != null) flags(sp, en, false);
        }
        if (!now.isEmpty() && before.isEmpty())
            sp.displayClientMessage(Component.literal("A agulha vibra: seu corpo está perto e brilha enquanto você a segura.").withStyle(ChatFormatting.GOLD), true);
        if (now.isEmpty()) GLOWING.remove(sp.getUUID()); else GLOWING.put(sp.getUUID(), now);
    }

    private static void flags(ServerPlayer sp, net.minecraft.world.entity.Entity en, boolean lit) {
        byte real = en.getEntityData().get(FLAGS);
        byte sent = (byte) (lit ? real | 0x40 : real);
        sp.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityDataPacket(en.getId(),
                List.of(net.minecraft.network.syncher.SynchedEntityData.DataValue.create(FLAGS, sent))));
    }

    private static java.util.UUID owner(net.minecraft.world.entity.Entity en) {
        try {
            if (corpseOwner == null) corpseOwner = en.getClass().getMethod("getCorpseUUID");
            return ((Optional<java.util.UUID>) corpseOwner.invoke(en)).orElse(null);
        } catch (ReflectiveOperationException | ClassCastException ex) {
            return null;
        }
    }

    private static void registerCommand(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("heartforge").then(Commands.literal("morte")
                .then(Commands.argument("n", IntegerArgumentType.integer(1, MAX)).executes(c -> {
                    if (c.getSource().getEntity() instanceof ServerPlayer sp) point(sp, IntegerArgumentType.getInteger(c, "n") - 1);
                    return 1;
                }))));
    }

    // ------------------------------------------------------------------ actions
    private static void showList(ServerPlayer sp) {
        ListTag list = deaths(sp);
        if (list.isEmpty()) {
            sp.sendSystemMessage(Component.literal("O registro está em branco: você ainda não tombou.").withStyle(ChatFormatting.GRAY));
            return;
        }
        int sel = store(sp).getInt("heartforge_death_sel");
        sp.sendSystemMessage(Component.literal("📜 Registro de Mortes").withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD)
                .append(Component.literal("  (clique numa queda para guiar a bússola)").withStyle(ChatFormatting.GRAY)));
        for (int i = 0; i < list.size(); i++) {
            CompoundTag d = list.getCompound(i);
            boolean on = i == sel;
            MutableComponent line = Component.literal((on ? " ➤ " : "   ") + (i + 1) + ". ").withStyle(on ? ChatFormatting.YELLOW : ChatFormatting.DARK_GRAY)
                    .append(Component.literal("Dia " + d.getLong("day") + " — ").withStyle(ChatFormatting.GRAY))
                    .append(coords(d))
                    .append(Component.literal(" " + where(d) + (i == 0 ? " (o mais recente)" : "")).withStyle(ChatFormatting.GRAY));
            final int n = i + 1;
            line.withStyle(s -> s.withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/heartforge morte " + n))
                    .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT,
                            Component.literal("Guiar a Bússola do Corpo até aqui").withStyle(ChatFormatting.YELLOW))));
            sp.sendSystemMessage(line);
        }
    }

    private static void point(ServerPlayer sp, int idx) {
        ListTag list = deaths(sp);
        if (idx >= list.size()) return;
        CompoundTag d = list.getCompound(idx);
        store(sp).putInt("heartforge_death_sel", idx);
        boolean found = false;
        var inv = sp.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (isCompass(inv.getItem(i))) { inv.setItem(i, compass(d, idx)); found = true; }
        }
        if (!found) give(sp, compass(d, idx));
        sp.level().playSound(null, sp.blockPosition(), SoundEvents.LODESTONE_COMPASS_LOCK, SoundSource.PLAYERS, 0.8f, 1.0f);
        sp.sendSystemMessage(Component.literal("A agulha estremece e se volta para ").withStyle(ChatFormatting.GRAY)
                .append(coords(d)).append(Component.literal(" " + where(d) + ", Dia " + d.getLong("day")
                        + " (queda " + (idx + 1) + " de " + list.size() + ").").withStyle(ChatFormatting.GRAY)));
    }

    // ------------------------------------------------------------------ items
    private static ItemStack compass(CompoundTag d, int idx) {
        ItemStack s = new ItemStack(Items.COMPASS);
        ResourceKey<Level> dim = ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(d.getString("dim")));
        s.set(DataComponents.LODESTONE_TRACKER, new LodestoneTracker(
                Optional.of(GlobalPos.of(dim, new BlockPos(d.getInt("x"), d.getInt("y"), d.getInt("z")))), false));
        s.set(DataComponents.CUSTOM_NAME, Component.literal("Bússola do Corpo").withStyle(s2 -> s2.withItalic(false).withColor(ChatFormatting.RED)));
        s.set(DataComponents.LORE, new ItemLore(List.of(
                Component.literal("Aponta para: ").withStyle(s2 -> s2.withItalic(false).withColor(ChatFormatting.GRAY))
                        .append(Component.literal(d.getInt("x") + ", " + d.getInt("y") + ", " + d.getInt("z")).withStyle(ChatFormatting.GOLD))
                        .append(Component.literal(" " + where(d)).withStyle(ChatFormatting.GRAY)),
                Component.literal(idx == 0 ? "A morte mais recente" : "Morte nº " + (idx + 1) + " do registro")
                        .withStyle(s2 -> s2.withItalic(true).withColor(ChatFormatting.DARK_GRAY)),
                Component.literal("Em outro mundo, a agulha gira sem rumo.").withStyle(s2 -> s2.withItalic(true).withColor(ChatFormatting.DARK_GRAY)))));
        mark(s, "compass");
        return s;
    }

    private static ItemStack ledger(int n) {
        ItemStack s = new ItemStack(Items.PAPER);
        s.set(DataComponents.CUSTOM_NAME, Component.literal("Registro de Mortes").withStyle(s2 -> s2.withItalic(false).withColor(ChatFormatting.GOLD)));
        s.set(DataComponents.LORE, new ItemLore(List.of(
                Component.literal(n + (n == 1 ? " queda anotada" : " quedas anotadas")).withStyle(s2 -> s2.withItalic(false).withColor(ChatFormatting.GRAY)),
                Component.literal("Leia-o e escolha uma queda para guiar a bússola.").withStyle(s2 -> s2.withItalic(true).withColor(ChatFormatting.DARK_GRAY)),
                Component.literal("Com a bússola em mãos, o corpo escolhido").withStyle(s2 -> s2.withItalic(true).withColor(ChatFormatting.DARK_GRAY)),
                Component.literal("brilha quando você chega perto.").withStyle(s2 -> s2.withItalic(true).withColor(ChatFormatting.DARK_GRAY)))));
        s.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
        mark(s, "ledger");
        return s;
    }

    private static void give(ServerPlayer sp, ItemStack s) {
        var inv = sp.getInventory();
        String kind = kind(s);
        for (int i = 0; i < inv.getContainerSize(); i++) {          // replace an existing copy in place
            if (kind.equals(kind(inv.getItem(i)))) { inv.setItem(i, s); return; }
        }
        if (!inv.add(s)) sp.drop(s, false);
    }

    private static void mark(ItemStack s, String kind) {
        CompoundTag t = new CompoundTag();
        t.putString(TAG, kind);
        s.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
    }

    private static String kind(ItemStack s) {
        CustomData cd = s.get(DataComponents.CUSTOM_DATA);
        return cd == null ? "" : cd.copyTag().getString(TAG);
    }

    private static boolean ours(ItemStack s) { return !kind(s).isEmpty(); }
    private static boolean isCompass(ItemStack s) { return "compass".equals(kind(s)); }
    private static boolean isLedger(ItemStack s) { return "ledger".equals(kind(s)); }

    // ------------------------------------------------------------------ data
    private static CompoundTag store(Player p) {          // PlayerPersisted survives death and respawn
        CompoundTag root = p.getPersistentData();
        if (!root.contains(Player.PERSISTED_NBT_TAG)) root.put(Player.PERSISTED_NBT_TAG, new CompoundTag());
        return root.getCompound(Player.PERSISTED_NBT_TAG);
    }

    private static ListTag deaths(Player p) {
        return store(p).getList(KEY, Tag.TAG_COMPOUND);
    }

    private static MutableComponent coords(CompoundTag d) {
        return Component.literal(d.getInt("x") + ", " + d.getInt("y") + ", " + d.getInt("z")).withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD);
    }

    private static String where(CompoundTag d) {
        String dim = d.getString("dim");
        return switch (dim) {
            case "minecraft:the_nether" -> "no Nether";
            case "minecraft:the_end" -> "no End";
            case "minecraft:overworld" -> "na Superfície";
            default -> "em " + dim.substring(dim.indexOf(':') + 1).replace('_', ' ');
        };
    }
}
