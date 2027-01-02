package dev.porting.balance.tier;

import com.mojang.datafixers.util.Pair;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.LodestoneTracker;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.structure.Structure;

/**
 * "Bússola da Forja". Made in the Create mixer (tier I) and attuned on a crafting table with a boss's ingredient
 * (the recipe writes custom_data {heartforge_boss, heartforge_name}). Right-click:
 *  - structure boss: locates the nearest structure where it lives and points there (vanilla compass needle);
 *  - biome boss: points to the nearest biome where it can spawn;
 *  - summon boss: the enchantment fades and the compass turns into a book that explains the summoning ritual.
 * Unattuned, it tells which boss comes next in the campaign and what attunes the compass to it.
 */
public class BossCompassItem extends Item {
    public static final String BOSS = "heartforge_boss";
    public static final String NAME = "heartforge_name";
    private static final int COOLDOWN = 100;

    public BossCompassItem(Properties props) {
        super(props);
    }

    public static String boss(ItemStack stack) {
        CustomData cd = stack.get(DataComponents.CUSTOM_DATA);
        return cd == null ? null : cd.copyTag().getString(BOSS);
    }

    private static String bossName(ItemStack stack) {
        CustomData cd = stack.get(DataComponents.CUSTOM_DATA);
        return cd == null ? "" : cd.copyTag().getString(NAME);
    }

    @Override
    public Component getName(ItemStack stack) {
        String n = bossName(stack);
        Component base = super.getName(stack);
        return n.isEmpty() ? base : Component.empty().append(base).append(": " + n).withStyle(ChatFormatting.GOLD);
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        String b = boss(stack);
        return b != null && !b.isEmpty();
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext ctx, List<Component> tooltip, TooltipFlag flag) {
        String b = boss(stack);
        if (b == null || b.isEmpty()) {
            tooltip.add(Component.translatableWithFallback("comamigos_balance.compass.unattuned",
                    "Sem sintonia. Use-a para saber qual é o próximo boss da campanha.").withStyle(ChatFormatting.GRAY));
            tooltip.add(Component.translatableWithFallback("comamigos_balance.compass.how",
                    "Sintonize no Create: Deployer segurando o ingrediente do boss sobre a bússola (Mixer para os bosses do Tier I). Veja no EMI.").withStyle(ChatFormatting.DARK_GRAY));
        } else {
            tooltip.add(Component.translatableWithFallback("comamigos_balance.compass.use",
                    "Use para a agulha buscar o rastro do boss.").withStyle(ChatFormatting.GRAY));
        }
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer sp) || !(level instanceof ServerLevel sl)) return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
        String b = boss(stack);
        if (b == null || b.isEmpty()) {
            nextBossHint(sp);
            return InteractionResultHolder.success(stack);
        }
        BossCompass.Entry e = BossCompass.get(b);
        if (e == null) {
            Msg.chat(sp, Component.literal("A agulha não reconhece esse rastro.").withStyle(ChatFormatting.RED));
            return InteractionResultHolder.fail(stack);
        }
        sp.getCooldowns().addCooldown(this, COOLDOWN);
        if ("summon".equals(e.mode())) {
            sl.playSound(null, sp.blockPosition(), SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.PLAYERS, 1f, 0.6f);
            sl.playSound(null, sp.blockPosition(), SoundEvents.AMETHYST_BLOCK_BREAK, SoundSource.PLAYERS, 0.8f, 0.8f);
            sl.sendParticles(ParticleTypes.ENCHANT, sp.getX(), sp.getY() + 1.2, sp.getZ(), 40, 0.4, 0.5, 0.4, 0.6);
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.compass.fade",
                    "A agulha não acha rastro algum: %s não vive em lugar nenhum, precisa ser chamado. O encanto se desfaz em páginas.",
                    e.name()).withStyle(ChatFormatting.LIGHT_PURPLE));
            return InteractionResultHolder.success(book(e));
        }
        ResourceKey<Level> dim = ResourceKey.create(Registries.DIMENSION, e.dimension());
        if (!sl.dimension().equals(dim)) {
            stack.remove(DataComponents.LODESTONE_TRACKER);
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.compass.other_dim",
                    "A agulha gira sem rumo: o rastro de %s está em %s.", e.name(), dimName(e.dimension())).withStyle(ChatFormatting.GOLD));
            return InteractionResultHolder.success(stack);
        }
        BlockPos from = sp.blockPosition();
        String cacheKey = sp.getUUID() + "|" + e.boss() + "|" + sl.dimension().location();
        Cached c = CACHE.get(cacheKey);
        if (c != null && c.from().distSqr(from) < 256 * 256 && sl.getGameTime() - c.time() < 20 * 60 * 10) {
            point(sp, sl, stack, e, c.found());   // same area, same boss: instant
            return InteractionResultHolder.success(stack);
        }
        Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.compass.searching",
                "A agulha tremula, procurando o rastro de %s...", e.name()).withStyle(ChatFormatting.GRAY));
        if ("biome".equals(e.mode())) {
            // biome search only reads the biome source: done off the server thread so a long search never freezes the world
            var server = sl.getServer();
            java.util.concurrent.CompletableFuture.supplyAsync(() -> findBiome(sl, from, e.targets()), net.minecraft.Util.backgroundExecutor())
                    .thenAcceptAsync(pos -> {
                        CACHE.put(cacheKey, new Cached(from, pos, sl.getGameTime()));
                        if (!sp.hasDisconnected()) point(sp, sl, stack, e, pos);
                    }, server);
        } else if (e.targets().size() == 1 && !e.targets().getFirst().startsWith("#") && sl.registryAccess().registryOrThrow(Registries.STRUCTURE)
                .getHolder(ResourceKey.create(Registries.STRUCTURE, ResourceLocation.parse(e.targets().getFirst())))
                .map(h -> dev.porting.balance.guardian.PlaceSearch.start(sl, h, from, pos -> {
                    CACHE.put(cacheKey, new Cached(from, pos, sl.getGameTime()));
                    if (!sp.hasDisconnected()) point(sp, sl, stack, e, pos);
                })).orElse(false)) {
            return InteractionResultHolder.success(stack);
        } else {
            BlockPos found = findStructure(sl, from, e.targets());   // structure lookups touch chunk data: server thread (like /locate)
            CACHE.put(cacheKey, new Cached(from, found, sl.getGameTime()));
            point(sp, sl, stack, e, found);
        }
        return InteractionResultHolder.success(stack);
    }

    private record Cached(BlockPos from, BlockPos found, long time) {}

    private static final java.util.Map<String, Cached> CACHE = new java.util.concurrent.ConcurrentHashMap<>();

    private static void point(ServerPlayer sp, ServerLevel sl, ItemStack stack, BossCompass.Entry e, BlockPos found) {
        if (found == null) {
            stack.remove(DataComponents.LODESTONE_TRACKER);
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.compass.none",
                    "Nenhum rastro de %s por perto. Viaje para longe e tente de novo.", e.name()).withStyle(ChatFormatting.GRAY));
            return;
        }
        stack.set(DataComponents.LODESTONE_TRACKER, new LodestoneTracker(Optional.of(GlobalPos.of(sl.dimension(), found)), false));
        int dist = (int) Math.sqrt(sp.blockPosition().distSqr(new BlockPos(found.getX(), sp.getBlockY(), found.getZ())));
        sl.playSound(null, sp.blockPosition(), SoundEvents.LODESTONE_COMPASS_LOCK, SoundSource.PLAYERS, 1f, 1f);
        Msg.chat(sp, Component.translatableWithFallback("biome".equals(e.mode()) ? "comamigos_balance.compass.found_biome" : "comamigos_balance.compass.found",
                "A agulha encontra o rastro de %s: cerca de %s blocos.", e.name(), dist).withStyle(ChatFormatting.AQUA));
    }

    private static void nextBossHint(ServerPlayer sp) {
        int tier = Tiers.current(sp.server);
        BossCompass.Entry e = BossCompass.keyBossOfTier(tier);
        if (e == null) {
            Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.compass.no_next",
                    "A bússola não sente nenhum boss da campanha à frente.").withStyle(ChatFormatting.GRAY));
            return;
        }
        Item ing = BuiltInRegistries.ITEM.get(ResourceLocation.parse(e.ingredient()));
        Msg.chat(sp, Component.translatableWithFallback("comamigos_balance.compass.next",
                "O próximo boss da campanha é %s. Sintonize a bússola com: %s.", e.name(), new ItemStack(ing).getHoverName())
                .withStyle(ChatFormatting.GOLD));
    }

    private static Component dimName(ResourceLocation d) {
        return switch (d.toString()) {
            case "minecraft:the_nether" -> Component.literal("o Nether");
            case "minecraft:the_end" -> Component.literal("o End");
            default -> Component.literal("a Superfície");
        };
    }

    static BlockPos findStructure(ServerLevel sl, BlockPos from, List<String> targets) {
        Registry<Structure> reg = sl.registryAccess().registryOrThrow(Registries.STRUCTURE);
        List<Holder<Structure>> list = new ArrayList<>();
        for (String t : targets) {
            if (t.startsWith("#")) {
                reg.getTag(TagKey.create(Registries.STRUCTURE, ResourceLocation.parse(t.substring(1)))).ifPresent(hs -> hs.forEach(list::add));
            } else {
                reg.getHolder(ResourceKey.create(Registries.STRUCTURE, ResourceLocation.parse(t))).ifPresent(list::add);
            }
        }
        if (list.isEmpty()) return null;
        Pair<BlockPos, Holder<Structure>> p = sl.getChunkSource().getGenerator().findNearestMapStructure(sl, HolderSet.direct(list), from, 100, false);
        return p == null ? null : p.getFirst();
    }

    static BlockPos findBiome(ServerLevel sl, BlockPos from, List<String> targets) {
        List<ResourceLocation> ids = new ArrayList<>();
        List<TagKey<Biome>> tags = new ArrayList<>();
        for (String t : targets) {
            if (t.startsWith("#")) tags.add(TagKey.create(Registries.BIOME, ResourceLocation.parse(t.substring(1))));
            else ids.add(ResourceLocation.parse(t));
        }
        Pair<BlockPos, Holder<Biome>> p = sl.findClosestBiome3d(h -> h.unwrapKey().map(k -> ids.contains(k.location())).orElse(false)
                || tags.stream().anyMatch(h::is), from, 6400, 32, 64);
        return p == null ? null : p.getFirst();
    }

    /** A written book's title takes 32 letters and no more: past them the server drops whoever is shown the book, and can't save it. */
    static String title(String boss) {
        String name = boss.replaceAll("\\s*\\([^)]*\\)\\s*$", ""), full = "Ritual: " + name;      // without the "(where it comes from)"
        if (full.length() > WrittenBookContent.TITLE_MAX_LENGTH) full = name;
        return full.length() > WrittenBookContent.TITLE_MAX_LENGTH ? full.substring(0, WrittenBookContent.TITLE_MAX_LENGTH - 1) + "…" : full;
    }

    private static ItemStack book(BossCompass.Entry e) {
        List<Filterable<Component>> pages = new ArrayList<>();
        for (String p : e.book()) pages.add(Filterable.passThrough(Component.literal(p)));
        if (pages.isEmpty()) pages.add(Filterable.passThrough(Component.literal("O rastro de " + e.name() + " se perdeu.")));
        ItemStack book = new ItemStack(Items.WRITTEN_BOOK);
        book.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title(e.name())),
                "Cronista da Forja", 0, pages, true));
        return book;
    }

    /** custom_data written by the attunement recipes (gen_compass.py). */
    public static CompoundTag attunedTag(String boss, String name) {
        CompoundTag t = new CompoundTag();
        t.putString(BOSS, boss);
        t.putString(NAME, name);
        return t;
    }
}
