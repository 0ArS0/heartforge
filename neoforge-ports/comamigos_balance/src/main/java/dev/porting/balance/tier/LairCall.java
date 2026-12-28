package dev.porting.balance.tier;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * The Chamado: from the Salão on, dragon bones burnt in the heart with a throat full of fire bring one wild adult dragon (Ice and Fire).
 * It never comes to the lair: it lands in wild ground some hundreds of blocks away, where nobody lives, and has to be hunted there. Nothing is
 * loaded for it: only the place is written down, and the dragon is there when its caller comes near. Bones in the hand point the way.
 */
final class LairCall {
    private LairCall() {}

    static final int BONES = 8, LEVEL = 3, ERA = 5;                                // an adult dragon is the foe of the fifth era
    static final long REST = 7 * 24000L;                                           // one answer every seven days of the world
    static final int NEAR = 400, FAR = 600, STEP = 160, MOVES = 8;                // how far it lands; how it looks for wilder ground
    static final double SEEN = 144;                                                // the caller this close: the dragon is there
    static final long LIVED_IN = 12000;                                            // ground where people spent ten minutes is somebody's home
    private static final String KEY = "hf_lair_call";
    private static final ResourceLocation BONE = ResourceLocation.fromNamespaceAndPath("iceandfire", "dragonbone");
    private static final String[] KINDS = {"fire", "ice", "lightning"};

    static boolean bone(ItemStack s) { return !s.isEmpty() && BuiltInRegistries.ITEM.getKey(s.getItem()).equals(BONE); }

    private static CompoundTag data(ServerPlayer p) { return p.getPersistentData().getCompound(KEY); }

    private static boolean waiting(CompoundTag d, ServerPlayer p) { return d.getBoolean("waiting") && now(p) < d.getLong("until"); }

    private static long now(ServerPlayer p) { return p.server.overworld().getGameTime(); }

    static void events(IEventBus bus) {
        bus.addListener(PlayerEvent.Clone.class, e -> {
            CompoundTag old = e.getOriginal().getPersistentData().getCompound(KEY);
            if (!old.isEmpty()) e.getEntity().getPersistentData().put(KEY, old.copy());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            int t = e.getServer().getTickCount();
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) if ((t + p.getId()) % 20 == 10) second(p);
        });
    }

    /** Bones held out to the heart: everything is checked before anything burns. */
    static void offer(ServerPlayer p, int level, BlockPos heart, ItemStack held) {
        CompoundTag d = data(p);
        ServerLevel l = p.serverLevel();
        if (level < LEVEL) { Lair.say(p, "call_small", Lair.name(Kin.DRACONIC, LEVEL)); return; }
        if (Tiers.current(p.server) < ERA) { Lair.say(p, "call_young"); return; }
        if (l.dimension() != Level.OVERWORLD) { Lair.say(p, "call_sky"); return; }
        if (waiting(d, p)) { point(p, d); return; }
        long left = d.getLong("until") - now(p);
        if (left > 0) { Lair.say(p, "call_rest", (left + 23999) / 24000); return; }
        if (held.getCount() < BONES) { Lair.say(p, "call_bones", BONES); return; }
        if (DragonBreath.mix(p) < 95) { Lair.say(p, "call_fire"); return; }
        DragonBreath.spendMix(p, DragonBreath.mix(p));
        if (!p.isCreative()) held.shrink(BONES);
        RandomSource r = p.getRandom();
        double a = r.nextDouble() * Math.PI * 2, far = NEAR + r.nextInt(FAR - NEAR);
        d = new CompoundTag();
        d.putLong("until", now(p) + REST);
        d.putBoolean("waiting", true);
        d.putDouble("dx", Math.cos(a));
        d.putDouble("dz", Math.sin(a));
        d.putInt("x", heart.getX() + (int) (Math.cos(a) * far));
        d.putInt("z", heart.getZ() + (int) (Math.sin(a) * far));
        p.getPersistentData().put(KEY, d);
        double x = heart.getX() + 0.5, y = heart.getY() + 1, z = heart.getZ() + 0.5;
        for (int i = 0; i < 40; i++) l.sendParticles(ParticleTypes.FLAME, x, y + i * 0.6, z, 4, 0.25, 0.3, 0.25, 0.02);
        l.sendParticles(ParticleTypes.CAMPFIRE_SIGNAL_SMOKE, x, y + 6, z, 30, 0.6, 5, 0.6, 0.02);
        l.playSound(null, heart, SoundEvents.ENDER_DRAGON_GROWL, SoundSource.BLOCKS, 6f, 0.5f);
        l.playSound(null, heart, SoundEvents.FIRECHARGE_USE, SoundSource.BLOCKS, 1.5f, 0.5f);
        Lair.say(p, "call_made", side(p, d));
    }

    /** From him to where it landed: one of the four winds. */
    private static Component side(ServerPlayer p, CompoundTag d) {
        double dx = d.getInt("x") - p.getX(), dz = d.getInt("z") - p.getZ();
        return Component.translatable("comamigos_balance.lair." + (Math.abs(dx) > Math.abs(dz) ? dx > 0 ? "east" : "west" : dz > 0 ? "south" : "north"));
    }

    private static double away(ServerPlayer p, CompoundTag d) { return Math.hypot(d.getInt("x") - p.getX(), d.getInt("z") - p.getZ()); }

    private static void point(ServerPlayer p, CompoundTag d) { Lair.say(p, "call_point", side(p, d), Math.max(50, Math.round(away(p, d) / 50) * 50)); }

    private static void second(ServerPlayer p) {
        CompoundTag d = data(p);
        if (!waiting(d, p) || p.level().dimension() != Level.OVERWORLD || !p.isAlive()) return;
        if (away(p, d) <= SEEN) land(p, d);
        else if (now(p) > d.getLong("until") - REST + 100 && (bone(p.getMainHandItem()) || bone(p.getOffhandItem()))) point(p, d);   // the answer is read first
    }

    /** It is close enough to be there. If people live around, or it is all water, it had landed further on. */
    private static void land(ServerPlayer p, CompoundTag d) {
        ServerLevel l = p.serverLevel();
        BlockPos goal = new BlockPos(d.getInt("x"), 0, d.getInt("z"));
        if (!l.isLoaded(goal) || !l.isPositionEntityTicking(goal)) return;
        BlockPos at = lived(l, goal) ? null : ground(l, goal, p.getRandom());
        if (at == null) {
            int moves = d.getInt("moves") + 1;
            int x = goal.getX() + (int) (d.getDouble("dx") * STEP), z = goal.getZ() + (int) (d.getDouble("dz") * STEP);
            if (moves > MOVES || !l.getWorldBorder().isWithinBounds(new BlockPos(x, 0, z))) { lose(p); return; }
            d.putInt("moves", moves);
            d.putInt("x", x);
            d.putInt("z", z);
            p.getPersistentData().put(KEY, d);
            Lair.say(p, "call_moved", side(p, d));
            return;
        }
        if (!spawn(l, at, p.getRandom())) { lose(p); return; }
        d.putBoolean("waiting", false);
        p.getPersistentData().put(KEY, d);
        l.playSound(null, p.blockPosition(), SoundEvents.ENDER_DRAGON_GROWL, SoundSource.HOSTILE, 1.2f, 0.6f);
        Lair.say(p, "call_here", side(p, d));
    }

    /** No dragon after all: the bones and the call are his again. */
    private static void lose(ServerPlayer p) {
        p.getPersistentData().remove(KEY);
        BuiltInRegistries.ITEM.getOptional(BONE).ifPresent(i -> p.getInventory().placeItemBackInInventory(new ItemStack(i, BONES)));
        Lair.say(p, "call_lost");
    }

    private static boolean lived(ServerLevel l, BlockPos goal) {
        int cx = goal.getX() >> 4, cz = goal.getZ() >> 4;
        for (int x = -4; x <= 4; x++)
            for (int z = -4; z <= 4; z++) {
                LevelChunk c = l.getChunkSource().getChunkNow(cx + x, cz + z);
                if (c != null && c.getInhabitedTime() > LIVED_IN) return true;
            }
        return false;
    }

    /** Dry, open ground near the place. */
    private static BlockPos ground(ServerLevel l, BlockPos goal, RandomSource r) {
        for (int i = 0; i < 24; i++) {
            int x = goal.getX() + (i == 0 ? 0 : r.nextInt(49) - 24), z = goal.getZ() + (i == 0 ? 0 : r.nextInt(49) - 24);
            if (!l.isLoaded(new BlockPos(x, 0, z))) continue;
            BlockPos at = new BlockPos(x, l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z), z);
            if (l.getFluidState(at.below()).isEmpty() && l.noCollision(new net.minecraft.world.phys.AABB(at).inflate(3, 0, 3).expandTowards(0, 4, 0).move(0, 1, 0))) return at;
        }
        return null;
    }

    private static TagKey<Biome> roost(String kind) { return TagKey.create(Registries.BIOME, ResourceLocation.fromNamespaceAndPath("iceandfire", "structure_gen/" + kind + "_roost")); }

    /** An adult (75 to 94 days), of the blood that belongs to that land. The mod is optional: it is reached by name. */
    private static boolean spawn(ServerLevel l, BlockPos at, RandomSource r) {
        Holder<Biome> land = l.getBiome(at);
        String kind = KINDS[r.nextInt(3)];
        if (!land.is(roost(kind))) for (String k : KINDS) if (land.is(roost(k))) { kind = k; break; }
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.fromNamespaceAndPath("iceandfire", kind + "_dragon")).orElse(null);
        if (type == null || !(type.create(l) instanceof Mob m)) return false;
        try {
            m.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, r.nextFloat() * 360, 0);
            net.neoforged.neoforge.event.EventHooks.finalizeMobSpawn(m, l, l.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
            Class<?> c = m.getClass();
            int days = (int) c.getMethod("getAgeInDays").invoke(m), want = 75 + r.nextInt(20);
            if (days < want) c.getMethod("growDragon", int.class).invoke(m, want - days);
            c.getMethod("setHunger", int.class).invoke(m, 50);
            Class<?> home = Class.forName("com.iafenvoy.iceandfire.entity.util.HomePosition");
            c.getField("homePos").set(m, home.getConstructor(BlockPos.class, Level.class).newInstance(at, l));
            c.getField("hasHomePosition").setBoolean(m, true);
        } catch (ReflectiveOperationException e) {
            com.mojang.logging.LogUtils.getLogger().error("the lair's call could not shape its dragon", e);
            m.discard();
            return false;
        }
        m.setHealth(m.getMaxHealth());
        return l.addFreshEntity(m);
    }
}
