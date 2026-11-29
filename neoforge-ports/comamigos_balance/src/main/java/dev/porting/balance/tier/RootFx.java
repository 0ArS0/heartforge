package dev.porting.balance.tier;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Visuals for the Ent's Raízes Predatórias: block displays (no real blocks are placed) that grow out of the ground with
 * client-side interpolation, shrink back and vanish. A small scheduler runs the expanding wave tick by tick.
 * Displays carry the tag {@link #TAG}; any left over after a restart is removed when it loads.
 */
final class RootFx {
    private RootFx() {}

    static final String TAG = "hf_root_fx";
    private record Job(ServerLevel level, long at, Runnable run) {}
    private static final List<Job> JOBS = new ArrayList<>();
    private static final Set<UUID> LIVE = new HashSet<>();

    static void register(IEventBus bus) {
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (JOBS.isEmpty()) return;
            List<Job> due = new ArrayList<>();
            for (Iterator<Job> it = JOBS.iterator(); it.hasNext(); ) {
                Job j = it.next();
                if (j.level.getGameTime() >= j.at) {
                    due.add(j);
                    it.remove();
                }
            }
            for (Job j : due) j.run.run();
        });
        bus.addListener(EntityJoinLevelEvent.class, e -> {   // stray roots from before a restart
            Entity en = e.getEntity();
            if (!e.getLevel().isClientSide && en.getTags().contains(TAG) && !LIVE.contains(en.getUUID())) e.setCanceled(true);
        });
    }

    static void later(ServerLevel l, int ticks, Runnable r) {
        JOBS.add(new Job(l, l.getGameTime() + Math.max(0, ticks), r));
    }

    /** Top of the ground near (x, y, z): y of the first walkable surface from 2 above to 4 below, or NaN. */
    static double ground(ServerLevel l, double x, double y, double z) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(Mth.floor(x), Mth.floor(y) + 2, Mth.floor(z));
        for (int i = 0; i < 7; i++, p.move(Direction.DOWN)) {
            BlockState below = l.getBlockState(p.below());
            if (below.isFaceSturdy(l, p.below(), Direction.UP) && !l.getBlockState(p).isSolid() && l.getFluidState(p).isEmpty())
                return p.getY();
        }
        return Double.NaN;
    }

    private static ListTag floats(float... v) {
        ListTag t = new ListTag();
        for (float f : v) t.add(FloatTag.valueOf(f));
        return t;
    }

    /** Transformation for a block of size (sx, sy, sz) centred on the entity in x/z; flipped = upside down (hanging roots). */
    private static CompoundTag shape(float sx, float sy, float sz, boolean flipped) {
        CompoundTag tr = new CompoundTag();
        tr.put("left_rotation", flipped ? floats(1, 0, 0, 0) : floats(0, 0, 0, 1));   // 180 deg round x
        tr.put("right_rotation", floats(0, 0, 0, 1));
        tr.put("scale", floats(sx, sy, sz));
        tr.put("translation", flipped ? floats(-sx / 2, sy, sz / 2) : floats(-sx / 2, 0, -sz / 2));
        return tr;
    }

    /**
     * A root that grows from a sliver to full size in {@code grow} ticks, stays {@code hold} ticks, shrinks back in
     * {@code grow} ticks and is removed.
     */
    static void grow(ServerLevel l, double x, double y, double z, float yaw, String block, boolean flipped,
                     float sx, float sy, float sz, int grow, int hold) {
        grow(l, x, y, z, yaw, block, flipped, sx, sy, sz, grow, hold, false);
    }

    /** lit = drawn at full brightness (fire, molten rock). */
    static void grow(ServerLevel l, double x, double y, double z, float yaw, String block, boolean flipped,
                     float sx, float sy, float sz, int grow, int hold, boolean lit) {
        CompoundTag tag = new CompoundTag();
        tag.putString("id", "minecraft:block_display");
        CompoundTag bs = new CompoundTag();
        bs.putString("Name", block);
        tag.put("block_state", bs);
        tag.put("transformation", shape(sx * 0.2f, 0.01f, sz * 0.2f, flipped));
        ListTag tags = new ListTag();
        tags.add(net.minecraft.nbt.StringTag.valueOf(TAG));
        tag.put("Tags", tags);
        tag.putFloat("view_range", 0.6f);
        if (lit) {
            CompoundTag br = new CompoundTag();
            br.putInt("sky", 15);
            br.putInt("block", 15);
            tag.put("brightness", br);
        }
        Entity e = EntityType.loadEntityRecursive(tag, l, en -> {
            en.moveTo(x, y, z, yaw, 0);
            return en;
        });
        if (e == null) return;
        LIVE.add(e.getUUID());
        l.addFreshEntity(e);
        later(l, 1, () -> morph(e, shape(sx, sy, sz, flipped), grow));
        later(l, 1 + grow + hold, () -> morph(e, shape(sx * 0.2f, 0.01f, sz * 0.2f, flipped), grow));
        later(l, 2 + 2 * grow + hold, () -> {
            LIVE.remove(e.getUUID());
            e.discard();
        });
    }

    private static void morph(Entity e, CompoundTag transformation, int ticks) {
        if (e.isRemoved()) return;
        CompoundTag d = e.saveWithoutId(new CompoundTag());
        d.put("transformation", transformation);
        d.putInt("interpolation_duration", ticks);
        d.putInt("start_interpolation", 0);
        e.load(d);
    }

    /** Flat mat of roots on the ground at one spot of the wave. */
    static void mat(ServerLevel l, double x, double y, double z, RandomSource r, int hold) {
        float s = 0.8f + r.nextFloat() * 0.45f;
        grow(l, x, y + 0.01 + r.nextFloat() * 0.02, z, r.nextFloat() * 360f, "minecraft:mangrove_roots", false,
                s, 0.1f + r.nextFloat() * 0.12f, s, 6, hold);
    }

    /** Roots shooting out of the ground round a caught creature. */
    static void grab(ServerLevel l, Entity m, RandomSource r, int hold) {
        double y = m.getY();
        float w = Math.max(0.5f, m.getBbWidth());
        float h = Math.min(2.2f, 0.6f + m.getBbHeight() * 0.6f);
        int n = 5;
        for (int i = 0; i < n; i++) {
            double a = (Math.PI * 2 * i) / n + r.nextDouble() * 0.6;
            double d = w * 0.45 + r.nextDouble() * 0.2;
            grow(l, m.getX() + Math.cos(a) * d, y, m.getZ() + Math.sin(a) * d, r.nextFloat() * 360f,
                    "minecraft:hanging_roots", true, 0.7f, h * (0.75f + r.nextFloat() * 0.4f), 0.7f, 5, hold);
        }
        grow(l, m.getX(), y + 0.02, m.getZ(), r.nextFloat() * 360f, "minecraft:mangrove_roots", false,
                w + 0.6f, 0.3f, w + 0.6f, 4, hold);
    }
}
