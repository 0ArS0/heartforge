package dev.porting.balance.tier;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.ThrownTrident;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.AbstractFurnaceBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CandleBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerWakeUpEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Watches the feats of the evolutions (those of the Dracônico beyond the third are in DragonTrials). Ids are "form.place", in the order of linhagens.py, which also holds the
 * targets; the words the player reads about each one are in lembrancas.py (TRACK) and must match the numbers here. Most of
 * it looks once per second at whoever still has something to live; the powers of each race call in with their own moments.
 */
final class LineageTrials {
    private LineageTrials() {}

    private static final String D = "draconico", F = "demon", E = "ent", L = "elfo";
    private static final TagKey<Biome> SWAMP = biome("c:is_swamp"), DARK = biome("c:is_dark_forest");
    private static final Set<String> METALS = Set.of("iron", "gold", "copper", "netherite", "silver", "zinc", "tin", "lead", "nickel", "brass", "bronze",
            "steel", "electrum", "manasteel", "terrasteel", "elementium", "iesnium", "neptunium");
    private static final List<TagKey<Item>> METAL_ARMOUR = List.of(item("media"), item("pesada"), item("muito_pesada"));

    /** What an attempt needs to remember only while it goes on. */
    private static final class Try {
        Vec3 last;
        ResourceKey<Level> where;
        int soak, dry, nether, burn, walked, inside;
        long dealt = -9999, taken = -9999, burnt, pact, fireAt, chase, rooted;
        boolean pactHit, emptied, dashed, basking, bathing, mending, raining, ran;
        double peak = Double.NEGATIVE_INFINITY;
        float health;
        BlockPos fire;
        Vec3 roots;
        UUID foe;
        long foeAt, shot;
        boolean shotMissed;
        int misses;
        final Set<UUID> chasers = new HashSet<>();
    }

    private static final Map<UUID, Try> TRIES = new HashMap<>();

    private static Try of(ServerPlayer p) { return TRIES.computeIfAbsent(p.getUUID(), k -> new Try()); }

    private static TagKey<Biome> biome(String id) { return TagKey.create(Registries.BIOME, ResourceLocation.parse(id)); }

    private static TagKey<Item> item(String weight) {
        return TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath("comamigos_balance", "elfo_peso/" + weight));
    }

    private static boolean open(ServerPlayer p, String race, String id) { return LineageMemories.open(p, race, id); }

    private static void set(ServerPlayer p, String id, int n) { LineageMemories.set(p, id, n); }

    private static void most(ServerPlayer p, String id, int n) { if (n > LineageMemories.get(p, id)) set(p, id, n); }

    private static int get(ServerPlayer p, String id) { return LineageMemories.get(p, id); }

    /** One more second of something that may not stop. */
    private static void hold(ServerPlayer p, String id, boolean still) { set(p, id, still ? get(p, id) + 1 : 0); }

    // ---- the world around
    private static long time(ServerPlayer p) { return p.server.getTickCount(); }

    static boolean night(ServerPlayer p) {
        long t = p.server.overworld().getDayTime() % 24000;
        return t >= 13000 && t < 23000;
    }

    static boolean sky(ServerPlayer p) {
        return p.level().dimensionType().hasSkyLight() && p.level().canSeeSky(BlockPos.containing(p.getEyePosition()));
    }

    static String land(ServerPlayer p) {
        return p.level().getBiome(p.blockPosition()).unwrapKey().map(k -> k.location().toString()).orElse("?");
    }

    private static boolean fighting(ServerPlayer p, Try t, int seconds) { return time(p) - Math.max(t.dealt, t.taken) <= seconds * 20L; }

    private static boolean burning(BlockState s) {
        return s.is(BlockTags.FIRE) || (s.is(BlockTags.CAMPFIRES) || s.getBlock() instanceof AbstractFurnaceBlock)
                && s.hasProperty(BlockStateProperties.LIT) && s.getValue(BlockStateProperties.LIT);
    }

    /** The first block like that within a box around, or null. */
    static BlockPos find(ServerPlayer p, BlockPos c, int r, int h, Predicate<BlockState> what) {
        for (BlockPos b : BlockPos.betweenClosed(c.offset(-r, -h, -r), c.offset(r, h, r))) if (what.test(p.level().getBlockState(b))) return b.immutable();
        return null;
    }

    /** Wings open, of any kind. */
    static boolean winged(ServerPlayer p) { return p.isFallFlying() || ModList.get().isLoaded("fantasticwings") && Wings.open(p); }

    private static final class Wings {
        static boolean open(ServerPlayer p) {
            var cap = fuzs.fantasticwings.init.ModRegistry.FLIGHT_CAPABILITY.get(p);
            return cap != null && cap.isFlying();
        }
    }

    /** Structures the character stands in, by name. */
    private static Set<String> places(ServerPlayer p) {
        Set<String> out = new HashSet<>();
        var m = p.serverLevel().structureManager();
        var names = p.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var s : m.getAllStructuresAt(p.blockPosition()).keySet())
            if (m.getStructureWithPieceAt(p.blockPosition(), s).isValid()) out.add(String.valueOf(names.getKey(s)));
        return out;
    }

    private static String place(ServerPlayer p, String... words) {
        for (String s : places(p)) for (String w : words) if (s.substring(s.indexOf(':') + 1).contains(w)) return s;
        return null;
    }

    /** A soul fire with four lit candles around: how many candles there are, or -1 without the fire. */
    private static int altar(ServerPlayer p) {
        BlockPos fire = find(p, p.blockPosition(), 5, 3, s -> s.is(Blocks.SOUL_FIRE) || s.is(Blocks.SOUL_CAMPFIRE) && s.getValue(BlockStateProperties.LIT));
        if (fire == null) return -1;
        int n = 0;
        for (BlockPos b : BlockPos.betweenClosed(fire.offset(-4, -2, -4), fire.offset(4, 2, 4))) {
            BlockState s = p.level().getBlockState(b);
            if (s.getBlock() instanceof CandleBlock && s.getValue(CandleBlock.LIT)) n += s.getValue(CandleBlock.CANDLES);
        }
        return n;
    }

    /** The same place on one more day in a row; another place, or a day missed, starts over. */
    private static void again(ServerPlayer p, String id) {
        CompoundTag m = LineageMemories.notes(p, id);
        long today = LineageMemories.day(p);
        BlockPos at = BlockPos.of(m.getLong("place"));
        boolean same = m.contains("place") && at.closerThan(p.blockPosition(), 12);
        if (same && m.getLong("last") == today) return;
        boolean next = same && m.getLong("last") == today - 1;
        if (!next) m.putLong("place", p.blockPosition().asLong());
        m.putLong("last", today);
        set(p, id, next ? get(p, id) + 1 : 1);
    }

    private static boolean holdsLight(ServerPlayer p) { return light(p.getMainHandItem()) || light(p.getOffhandItem()); }

    private static boolean light(ItemStack s) { return s.getItem() instanceof BlockItem b && b.getBlock().defaultBlockState().getLightEmission() > 0; }

    private static List<Mob> hunters(ServerPlayer p, double r) {
        return p.serverLevel().getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(r), m -> m instanceof Enemy && m.isAlive() && m.getTarget() == p);
    }

    // ---- registration
    static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            TRIES.remove(e.getEntity().getUUID());
            if (e.getEntity() instanceof ServerPlayer p) DragonTrials.stop(p);
        });
        bus.addListener(EventPriority.LOWEST, LivingDeathEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p) stop(p);
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            long t = e.getServer().getTickCount();
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) {
                LineageMemories.Now n = LineageMemories.now(p);
                if (!n.on || n.race.isEmpty() || n.race.equals("fallen") || n.tier >= LineageBook.last(n.race) || !p.isAlive()) continue;
                if (n.race.equals(D)) {
                    fall(p, of(p));
                    if (n.tier >= 3) DragonTrials.tick(p);
                }
                if ((t + p.getId()) % 20 == 0) second(p, of(p), n.race, t / 20);
            }
        });
        bus.addListener(PlayerEvent.PlayerChangedDimensionEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p && open(p, D, "1.3") && e.getFrom() == Level.NETHER) {
                boolean gate = find(p, p.blockPosition(), 3, 3, s -> s.is(Blocks.NETHER_PORTAL)) != null;
                set(p, "1.3", get(p, "1.3") == 1 && gate ? 2 : 0);
            }
        });
        bus.addListener(PlayerWakeUpEvent.class, e -> { if (e.getEntity() instanceof ServerPlayer p) wake(p); });
        bus.addListener(LivingDamageEvent.Post.class, LineageTrials::blow);
        bus.addListener(LivingEntityUseItemEvent.Finish.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p && (e.getItem().has(net.minecraft.core.component.DataComponents.FOOD)
                    || e.getItem().has(net.minecraft.core.component.DataComponents.POTION_CONTENTS))) fed(p);
        });
        bus.addListener(EventPriority.LOWEST, BlockEvent.EntityPlaceEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p) placed(p, e.getPos(), e.getPlacedBlock());
        });
        bus.addListener(EventPriority.LOWEST, BlockEvent.BreakEvent.class, e -> {
            if (e.getPlayer() instanceof ServerPlayer p && open(p, L, "2.2") && lookout(p, "2.2", e.getPos()) && PlacedBlocks.has(p.serverLevel(), e.getPos()))
                LineageMemories.add(p, "2.2", -1);
        });
        bus.addListener(EventPriority.LOWEST, ProjectileImpactEvent.class, LineageTrials::arrow);
    }

    private static void stop(ServerPlayer p) {
        TRIES.remove(p.getUUID());
        DragonTrials.stop(p);
        LineageMemories.undo(p);
    }

    // ---- once per second
    private static void second(ServerPlayer p, Try t, String race, long sec) {
        if (p.isSpectator() || p.isCreative()) return;
        Vec3 at = p.position();
        boolean here = p.level().dimension() == t.where;
        double moved = here && t.last != null ? at.distanceTo(t.last) : 0;
        if (moved > 80) {                                      // no body goes that far in a second: carried by magic
            stop(p);
            t = of(p);
        }
        t.last = at;
        t.where = p.level().dimension();
        t.walked = winged(p) || p.isPassenger() || moved > 14 ? 0 : t.walked + 1;
        switch (race) {
            case D -> {
                dragon(p, t, sec);
                if (LineageMemories.now(p).tier >= 3) DragonTrials.second(p);
            }
            case F -> fiend(p, t, sec);
            case E -> ent(p, t, sec);
            default -> elf(p, t, sec, moved);
        }
        t.health = p.getHealth();
    }

    private static void netherLands(ServerPlayer p, String race, String id) {
        if (p.level().dimension() == Level.NETHER && open(p, race, id)) LineageMemories.once(p, id, land(p));
    }

    private static void dragon(ServerPlayer p, Try t, long sec) {
        boolean nether = p.level().dimension() == Level.NETHER;
        if (open(p, D, "1.0")) hold(p, "1.0", p.isInLava());
        if (open(p, D, "1.1")) {
            int step = get(p, "1.1");
            if (p.isInWater()) {
                t.dry = 0;
                if (++t.soak >= 3) set(p, "1.1", 1);
            } else {
                t.soak = 0;
                if (step == 1 && !p.isInWaterRainOrBubble()) {
                    t.dry = find(p, p.blockPosition(), 5, 3, LineageTrials::burning) != null ? t.dry + 1 : 0;
                    if (t.dry >= 10) set(p, "1.1", 2);
                }
            }
        }
        t.nether = nether ? t.nether + 1 : 0;
        if (t.nether >= 180 && open(p, D, "1.3")) set(p, "1.3", 1);
        if (open(p, D, "2.0")) {
            float f = DragonBreath.fuel(p);
            if (f < 1f) t.emptied = true;
            set(p, "2.0", t.emptied ? f >= DragonBreath.GLAND_MAX - 0.01f ? 50 : Math.min(49, (int) f) : 0);
        }
        if (sec % 5 == 0 && open(p, D, "2.2")) treasure(p);
        if (sec % 3 == 0 && open(p, D, "2.3") && t.walked >= 20) summit(p);
        if (open(p, D, "3.0")) {
            boolean cold = p.level().dimension() == Level.OVERWORLD && p.level().getBiome(p.blockPosition()).value().coldEnoughToSnow(p.blockPosition());
            if (!cold || p.isFullyFrozen() || !night(p)) set(p, "3.0", 0);   // one single night: the dawn takes it back
            else if (sky(p) && !p.isSleeping()) LineageMemories.add(p, "3.0", 1);
        }
        if (open(p, D, "3.1")) hold(p, "3.1", p.getHealth() <= 6 && fighting(p, t, 10));
        netherLands(p, D, "3.3");
        if (open(p, D, "3.4") && (p.onGround() || p.isInWater()) && get(p, "3.4") > 0) {
            LineageMemories.notes(p, "3.4").remove("set");
            set(p, "3.4", 0);
        }
    }

    /** Metals under the roof where he sleeps. */
    private static void treasure(ServerPlayer p) {
        BlockPos bed = p.getRespawnPosition();
        if (bed == null || p.getRespawnDimension() != p.level().dimension() || !bed.closerThan(p.blockPosition(), 16) || sky(p)) return;
        Set<String> seen = new HashSet<>();
        for (BlockPos b : BlockPos.betweenClosed(p.blockPosition().offset(-5, -3, -5), p.blockPosition().offset(5, 3, 5))) {
            BlockState s = p.level().getBlockState(b);
            if (s.isAir()) continue;
            String id = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
            if (id.matches("(waxed_)?((exposed|weathered|oxidized)_copper|copper_block)")) seen.add("copper");
            s.getTags().forEach(k -> {
                String path = k.location().getPath();
                if (path.startsWith("storage_blocks/") && METALS.contains(path.substring(15))) seen.add(path.substring(15));
            });
        }
        most(p, "2.2", seen.size());
    }

    /** The highest ground around, reached on foot and not raised by hand. */
    private static void summit(ServerPlayer p) {
        ServerLevel l = p.serverLevel();
        if (!p.onGround() || p.getY() < 90 || !l.dimensionType().hasSkyLight() || l.dimensionType().hasCeiling() || !sky(p) || PlacedBlocks.has(l, p.getOnPos())) return;
        int top = Integer.MIN_VALUE, low = Integer.MAX_VALUE;
        for (int x = -40; x <= 40; x += 8) for (int z = -40; z <= 40; z += 8) {
            BlockPos b = p.blockPosition().offset(x, 0, z);
            if (!l.hasChunkAt(b)) return;
            int h = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, b.getX(), b.getZ());
            top = Math.max(top, h);
            low = Math.min(low, h);
        }
        if (p.getY() >= top - 1 && p.getY() - low >= 15) LineageMemories.once(p, "2.3", land(p));
    }

    /** Every tick: how far he fell, and whether the wings broke the fall. */
    private static void fall(ServerPlayer p, Try t) {
        if (p.onGround() || p.isInWaterOrBubble() || p.isInLava() || p.isPassenger() || p.getAbilities().flying || winged(p) || p.onClimbable()) {
            if (t.dashed && open(p, D, "2.1")) set(p, "2.1", p.onGround() && t.peak - p.getY() >= 40 ? 40 : 0);
            t.dashed = false;
            t.peak = Double.NEGATIVE_INFINITY;
        } else {
            t.peak = Math.max(t.peak, p.getY());
            if (t.dashed && p.tickCount % 10 == 0 && open(p, D, "2.1")) set(p, "2.1", Math.min(39, (int) (t.peak - p.getY())));
        }
    }

    private static void fiend(ServerPlayer p, Try t, long sec) {
        boolean nether = p.level().dimension() == Level.NETHER;
        if (open(p, F, "1.0")) hold(p, "1.0", p.isInLava());
        if (t.pact > 0) {
            int gone = (int) ((time(p) - t.pact) / 20);
            if (open(p, F, "1.1")) set(p, "1.1", gone < 20 ? gone : t.pactHit ? 20 : 0);
            if (gone >= 20) t.pact = 0;
        }
        if (nether && sec % 5 == 0 && open(p, F, "1.3") && place(p, "fortress") != null) set(p, "1.3", 1);
        if (t.fire != null) {
            if (time(p) - t.fireAt > 300) t.fire = null;
            else if (t.pact == 0 && open(p, F, "1.4"))
                for (LivingEntity m : p.level().getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(t.fire).inflate(3), m -> m instanceof Enemy && m.isOnFire()))
                    LineageMemories.once(p, "1.4", m.getStringUUID());
        }
        if (open(p, F, "2.0")) hold(p, "2.0", nether);
        if (open(p, F, "2.1") && get(p, "2.1") == 1) {
            if (!fighting(p, t, 15)) set(p, "2.1", 0);
            else if (!DousedEmber.doused(p)) set(p, "2.1", 2);
        }
        if (sec % 3 == 0 && open(p, F, "2.2")) most(p, "2.2", altar(p));
        netherLands(p, F, "2.3");
        if (open(p, F, "3.0")) {
            if (!p.isInLava()) t.bathing = false;
            else if (p.getHealth() <= p.getMaxHealth() / 2) t.bathing = true;
            set(p, "3.0", !t.bathing ? 0 : p.getHealth() >= p.getMaxHealth() ? 100 : (int) (99 * p.getHealth() / p.getMaxHealth()));
        }
        if (sec % 5 == 0 && night(p) && open(p, F, "3.2") && altar(p) >= 4) again(p, "3.2");
        if (nether && open(p, F, "3.3")) {
            if (place(p, "bastion") != null) {
                if (p.isSprinting()) t.ran = true;
                if (t.ran) set(p, "3.3", 0);
                else if (++t.inside >= 30) set(p, "3.3", 1);
            } else {
                if (get(p, "3.3") == 1) set(p, "3.3", 2);
                t.ran = false;
                t.inside = 0;
            }
        }
    }

    private static void ent(ServerPlayer p, Try t, long sec) {
        int water = EntRace.water(p), food = p.getFoodData().getFoodLevel();
        boolean rooted = EntRace.rooted(p);
        if (open(p, E, "1.0")) {
            if (food <= 10) t.basking = true;
            set(p, "1.0", t.basking ? food : 0);
        }
        if (p.isOnFire()) {
            t.burn++;
            t.burnt = time(p);
        } else {
            if (t.burn >= 2 && time(p) - t.burnt <= 40 && p.isInWater() && p.getHealth() >= p.getMaxHealth() / 2 && open(p, E, "1.1")) set(p, "1.1", 1);
            if (time(p) - t.burnt > 40) t.burn = 0;
        }
        if (sec % 5 == 0 && (open(p, E, "1.2") || open(p, E, "2.2"))) grove(p);
        if (open(p, E, "2.0")) hold(p, "2.0", water >= 50);
        if (rooted && time(p) - t.taken <= 100 && open(p, E, "2.1")) LineageMemories.add(p, "2.1", 1);
        if (EntRace.inForest(p) && open(p, E, "2.3")) LineageMemories.once(p, "2.3", land(p));
        if (open(p, E, "2.4")) {
            if (p.getHealth() <= p.getMaxHealth() / 2) t.mending = true;
            else if (p.getHealth() > t.health && !rooted && !EntRace.still(p)) t.mending = false;
            set(p, "2.4", !t.mending ? 0 : p.getHealth() >= p.getMaxHealth() ? 100 : (int) (99 * p.getHealth() / p.getMaxHealth()));
        }
        if (open(p, E, "3.0")) {
            if (water <= 20) t.raining = true;
            if (p.isInWaterOrBubble()) t.raining = false;
            set(p, "3.0", t.raining ? water : 0);
        }
        if (open(p, E, "3.1")) hold(p, "3.1", water <= 15 && fighting(p, t, 10));
        if (sec % 5 == 0 && !night(p) && open(p, E, "3.2")) {
            Set<Object> kinds = new HashSet<>();
            for (BlockPos b : BlockPos.betweenClosed(p.blockPosition().offset(-6, -2, -6), p.blockPosition().offset(6, 3, 6))) {
                BlockState s = p.level().getBlockState(b);
                if (s.is(BlockTags.FLOWERS) && !s.is(BlockTags.LEAVES)) kinds.add(s.getBlock());
            }
            if (kinds.size() >= 5) again(p, "3.2");
        }
        if (open(p, E, "3.3")) {
            var b = p.level().getBiome(p.blockPosition());
            String name = land(p);
            if (b.is(SWAMP) || name.contains("swamp")) LineageMemories.once(p, "3.3", "swamp");
            if (b.is(BiomeTags.IS_JUNGLE)) LineageMemories.once(p, "3.3", "jungle");
            if (b.is(DARK) || name.contains("dark_forest")) LineageMemories.once(p, "3.3", "dark");
        }
        if (t.roots != null && open(p, E, "3.4") && get(p, "3.4") == 1 && p.position().distanceTo(t.roots) >= 16) set(p, "3.4", 2);
    }

    /** Saplings this Ent planted: which became trees, and which kinds stand together. */
    private static void grove(ServerPlayer p) {
        CompoundTag d = LineageMemories.data(p), young = d.getCompound("young"), grown = d.getCompound("grown");
        String dim = p.level().dimension().location() + "|";
        for (String k : List.copyOf(young.getAllKeys())) {
            if (!k.startsWith(dim)) continue;
            BlockPos b = BlockPos.of(Long.parseLong(k.substring(dim.length())));
            if (!p.level().isLoaded(b)) continue;
            BlockState s = p.level().getBlockState(b);
            if (s.is(BlockTags.SAPLINGS)) continue;
            String kind = young.getString(k);
            young.remove(k);
            if (!s.is(BlockTags.LOGS)) continue;
            if (open(p, E, "1.2")) LineageMemories.add(p, "1.2", 1);
            if (!open(p, E, "2.2")) continue;
            grown.putString(k, kind);
            Set<String> kinds = new HashSet<>();
            for (String g : grown.getAllKeys())
                if (g.startsWith(dim) && BlockPos.of(Long.parseLong(g.substring(dim.length()))).closerThan(b, 24)) kinds.add(grown.getString(g));
            most(p, "2.2", kinds.size());
        }
        d.put("young", young);
        d.put("grown", grown);
    }

    private static void elf(ServerPlayer p, Try t, long sec, double moved) {
        if (open(p, L, "1.0")) {
            boolean metal = false;
            for (EquipmentSlot s : List.of(EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET))
                for (TagKey<Item> k : METAL_ARMOUR) metal |= p.getItemBySlot(s).is(k);
            if (metal) set(p, "1.0", 0);
            else if (night(p) && p.isSprinting() && moved > 2 && !p.isPassenger()) LineageMemories.add(p, "1.0", 1);
        }
        if (open(p, L, "1.1")) chase(p, t);
        long clock = p.server.overworld().getDayTime() % 24000;
        if (open(p, L, "1.3") && clock >= 12800 && clock < 14500 && p.level().dimension() == Level.OVERWORLD && sky(p)
                && p.getLookAngle().x > 0.7 && p.getLookAngle().y > -0.2) {
            CompoundTag m = LineageMemories.notes(p, "1.3");
            if (m.getLong("night") != LineageMemories.day(p) + 1 && LineageMemories.once(p, "1.3", land(p))) m.putLong("night", LineageMemories.day(p) + 1);
        }
        if (open(p, L, "2.0")) {
            boolean dark = p.level().getBiome(p.blockPosition()).is(DARK) || land(p).contains("dark_forest");
            int far = LineageMemories.notes(p, "2.0").getInt("far");
            far = dark && !holdsLight(p) && !p.isPassenger() ? far + (int) Math.round(Math.min(moved, 8) * 10) : 0;
            LineageMemories.notes(p, "2.0").putInt("far", far);
            set(p, "2.0", far / 10);
        }
        if (sec % 5 == 0 && open(p, L, "2.3")) {
            String s = place(p, "ruin", "temple", "tower", "pyramid", "tomb", "crypt");
            if (s != null) LineageMemories.once(p, "2.3", s);
        }
        if (open(p, L, "3.0") && p.level().dimension() == Level.OVERWORLD) {
            if (get(p, "3.0") == 1 && holdsLight(p)) set(p, "3.0", 0);
            else if (get(p, "3.0") == 1 && sky(p)) set(p, "3.0", 2);
            else if (p.getY() < 0 && !sky(p) && !holdsLight(p)) set(p, "3.0", 1);
        }
        if (open(p, L, "3.1")) hold(p, "3.1", time(p) - t.taken > 20 && hunters(p, 12).size() >= 3);
        CompoundTag d = LineageMemories.data(p);
        if (sec % 5 == 0 && d.contains("place2.2") && open(p, L, "3.2")) {
            BlockPos c = BlockPos.of(d.getLong("place2.2"));
            if (c.closerThan(p.blockPosition(), 12)) {
                int flowers = 0;
                boolean lit = false;
                for (BlockPos b : BlockPos.betweenClosed(c.offset(-8, -4, -8), c.offset(8, 6, 8))) {
                    BlockState s = p.level().getBlockState(b);
                    if (s.is(BlockTags.FLOWERS) && !s.is(BlockTags.LEAVES)) flowers++;
                    lit |= s.getLightEmission(p.level(), b) >= 7;
                }
                set(p, "3.2", lit ? flowers : Math.min(7, flowers));
            }
        }
        if (open(p, L, "3.3") && night(p) && p.level().dimension() == Level.OVERWORLD && p.level().getMoonPhase() == 0 && p.getY() >= 150 && p.onGround() && sky(p)) set(p, "3.3", 1);
    }

    private static void chase(ServerPlayer p, Try t) {
        if (t.chasers.isEmpty()) {
            List<Mob> now = hunters(p, 24);
            if (now.size() < 3) {
                set(p, "1.1", Math.min(2, now.size()));
                return;
            }
            for (Mob m : now) t.chasers.add(m.getUUID());
            t.chase = time(p);
            return;
        }
        boolean blood = Math.max(t.dealt, t.taken) >= t.chase;
        if (blood || time(p) - t.chase > 2400) {
            t.chasers.clear();
            set(p, "1.1", 0);
            return;
        }
        for (UUID u : t.chasers) if (p.serverLevel().getEntity(u) instanceof Mob m && m.isAlive() && m.getTarget() == p) return;
        if (time(p) - t.chase >= 100) set(p, "1.1", 3);        // shaken off, and not in the same breath
        t.chasers.clear();
    }

    // ---- moments
    private static void wake(ServerPlayer p) {
        BlockPos bed = p.getSleepingPos().orElse(null);
        long clock = p.server.overworld().getDayTime() % 24000;
        if (bed == null || !p.isSleepingLongEnough() || clock > 1000 && clock < 23000) return;   // got up before dawn
        Level l = p.level();
        if (open(p, D, "1.2")) {
            CompoundTag m = LineageMemories.notes(p, "1.2");
            if (!l.canSeeSky(bed.above()) && find(p, bed, 6, 3, LineageTrials::burning) != null) {
                boolean same = m.contains("place") && BlockPos.of(m.getLong("place")).closerThan(bed, 16);
                if (!same) m.putLong("place", bed.asLong());
                set(p, "1.2", same ? get(p, "1.2") + 1 : 1);
            }
        }
        if (open(p, F, "1.2")) {
            CompoundTag m = LineageMemories.notes(p, "1.2");
            BlockPos old = m.contains("place") ? BlockPos.of(m.getLong("place")) : null;
            if (old != null && old.closerThan(bed, 8) && burning(l.getBlockState(old))) LineageMemories.add(p, "1.2", 1);
            else {
                BlockPos fire = find(p, bed, 6, 3, LineageTrials::burning);
                if (fire != null) m.putLong("place", fire.asLong());
                set(p, "1.2", fire != null ? 1 : 0);
            }
        }
        if (open(p, D, "3.2") && bed.getY() >= 150 && l.canSeeSky(bed.above())) set(p, "3.2", 1);
        if (open(p, L, "1.2") && l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, bed.getX(), bed.getZ()) <= bed.getY() + 1) LineageMemories.add(p, "1.2", 1);
    }

    private static void blow(LivingDamageEvent.Post e) {
        if (e.getNewDamage() <= 0) return;
        if (e.getSource().getEntity() instanceof ServerPlayer p && e.getEntity() != p) {
            Try t = of(p);
            boolean melee = e.getSource().getDirectEntity() == p, foe = e.getEntity() instanceof Enemy;
            t.dealt = time(p);
            t.pactHit |= foe;
            t.emptied = false;
            if (open(p, D, "1.1")) set(p, "1.1", get(p, "1.1") == 2 ? foe ? 3 : 2 : 0);
            if (open(p, E, "3.4") && get(p, "3.4") == 1) set(p, "3.4", 0);
            if (e.getSource().getDirectEntity() instanceof AbstractArrow a && !(a instanceof ThrownTrident)) {
                if (open(p, L, "2.4")) most(p, "2.4", (int) p.distanceTo(e.getEntity()));
                if (e.getEntity().getUUID().equals(t.foe) && time(p) - t.foeAt <= 200 && open(p, L, "2.1")) {
                    LineageMemories.once(p, "2.1", t.foe.toString());
                    t.foe = null;
                }
            } else if (melee) {
                t.foe = null;
                if (open(p, L, "3.4") && get(p, "3.4") > 0) {
                    LineageMemories.notes(p, "3.4").remove("set");
                    set(p, "3.4", 0);
                }
            }
        }
        if (e.getEntity() instanceof ServerPlayer p && e.getSource().getEntity() instanceof LivingEntity a && a != p) {
            Try t = of(p);
            t.taken = time(p);
            t.emptied = false;
            if (e.getSource().getDirectEntity() == a && a instanceof Enemy) {
                t.foe = a.getUUID();
                t.foeAt = time(p);
            }
        }
    }

    /** Ate or drank: whatever had to come from the body alone starts over. */
    private static void fed(ServerPlayer p) {
        DragonTrials.fed(p);
        Try t = of(p);
        t.basking = t.bathing = t.mending = t.raining = false;
    }

    private static boolean lookout(ServerPlayer p, String id, BlockPos b) {
        CompoundTag m = LineageMemories.notes(p, id);
        if (!m.contains("place")) return false;
        BlockPos c = BlockPos.of(m.getLong("place"));
        return b.getY() >= 120 && Math.abs(c.getX() - b.getX()) <= 16 && Math.abs(c.getZ() - b.getZ()) <= 16;
    }

    private static void placed(ServerPlayer p, BlockPos b, BlockState s) {
        if (s.is(BlockTags.SAPLINGS) && (open(p, E, "1.2") || open(p, E, "2.2"))) {
            CompoundTag d = LineageMemories.data(p), young = d.getCompound("young");
            if (young.size() < 128) young.putString(p.level().dimension().location() + "|" + b.asLong(), BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString());
            d.put("young", young);
        }
        if (b.getY() >= 120 && open(p, L, "2.2")) {
            if (lookout(p, "2.2", b)) LineageMemories.add(p, "2.2", 1);
            else {
                LineageMemories.notes(p, "2.2").putLong("place", b.asLong());
                set(p, "2.2", 1);
            }
        }
        if (s.getLightEmission(p.level(), b) > 0 && open(p, L, "3.0")) set(p, "3.0", 0);
    }

    /** Ten shots in living targets with two misses at most; a volley is one shot, and one arrow in the flesh is enough. */
    private static void arrow(ProjectileImpactEvent e) {
        if (!(e.getProjectile() instanceof AbstractArrow a) || a instanceof ThrownTrident || !(a.getOwner() instanceof ServerPlayer p) || !open(p, L, "1.4")) return;
        boolean hit = e.getRayTraceResult() instanceof EntityHitResult r && r.getEntity() instanceof LivingEntity && r.getEntity() != p;
        if (!hit && e.getRayTraceResult().getType() != HitResult.Type.BLOCK) return;
        Try t = of(p);
        long shot = time(p) - a.tickCount;
        if (Math.abs(shot - t.shot) <= 2) {                    // same volley, or the arrow touching something again
            if (!hit || !t.shotMissed) return;
            t.misses--;
        }
        t.shot = shot;
        t.shotMissed = !hit;
        if (hit) LineageMemories.add(p, "1.4", 1);
        else if (++t.misses > 2) {
            t.misses = 0;
            set(p, "1.4", 0);
        }
    }

    // ---- called by the powers
    static void cooked(ServerPlayer p, int n) { if (open(p, D, "1.4")) LineageMemories.add(p, "1.4", n); }

    static void dashed(ServerPlayer p) {
        if (!p.onGround()) of(p).dashed = true;
    }

    static void breathed(ServerPlayer p, LivingEntity e) {
        DragonTrials.breathed(p, e);
        if (p.onGround() || !(e instanceof Enemy)) return;
        if (winged(p)) {
            if (open(p, D, "3.4")) LineageMemories.once(p, "3.4", e.getStringUUID());
        } else if (open(p, D, "2.4") && p.getDeltaMovement().y < -0.1 && of(p).peak - p.getY() > 2) set(p, "2.4", 1);
    }

    static void pact(ServerPlayer p) {
        Try t = of(p);
        t.pact = time(p);
        t.pactHit = false;
        if (!night(p) || !open(p, F, "2.4")) return;
        CompoundTag m = LineageMemories.notes(p, "2.4");
        boolean same = m.getLong("night") == LineageMemories.day(p) + 1;
        m.putLong("night", LineageMemories.day(p) + 1);
        set(p, "2.4", same ? get(p, "2.4") + 1 : 1);
    }

    static void touched(ServerPlayer p, BlockPos fire) {
        Try t = of(p);
        t.fire = fire;
        t.fireAt = time(p);
    }

    /** The storm put the ember out. */
    static void doused(ServerPlayer p) { if (open(p, F, "2.1") && fighting(p, of(p), 10)) set(p, "2.1", 1); }

    /** The Ignição burnt to its end. */
    static void burnt(ServerPlayer p) {
        if (p.getHealth() <= 6 && open(p, F, "3.1")) set(p, "3.1", 1);
        if (open(p, F, "3.4")) set(p, "3.4", p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(8),
                m -> m instanceof Enemy && m.isAlive() && m.isOnFire()).size());
    }

    static void grew(ServerPlayer p, BlockState plant) {
        if (open(p, E, "1.3") && !plant.is(Blocks.GRASS_BLOCK)) LineageMemories.once(p, "1.3", BuiltInRegistries.BLOCK.getKey(plant.getBlock()).toString());
    }

    static void drank(ServerPlayer p) { of(p).raining = false; }

    static void caught(ServerPlayer p, int n) {
        if (open(p, E, "1.4")) set(p, "1.4", n);
        if (n >= 5 && open(p, E, "3.4")) {
            of(p).roots = p.position();
            set(p, "3.4", 1);
        }
    }

    static void marked(ServerPlayer p, LivingEntity e) {
        if (!night(p) || !open(p, L, "3.4")) return;
        CompoundTag m = LineageMemories.notes(p, "3.4");
        long tonight = LineageMemories.day(p) + 1;
        if (m.getLong("night") != tonight) m.remove("set");
        m.putLong("night", tonight);
        LineageMemories.once(p, "3.4", e.getStringUUID());
    }
}
