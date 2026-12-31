package dev.porting.balance.client;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BeehiveBlock;
import net.minecraft.world.level.block.entity.BeehiveBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import snownee.jade.api.BlockAccessor;
import snownee.jade.api.EntityAccessor;
import snownee.jade.api.IBlockComponentProvider;
import snownee.jade.api.IEntityComponentProvider;
import snownee.jade.api.IServerDataProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaCommonRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.WailaPlugin;
import snownee.jade.api.config.IPluginConfig;
import snownee.jade.api.theme.IThemeHelper;

/**
 * What the eye learns from a hive and from a bee (the box Jade draws at the top of the screen). Jade alone counts the
 * bees and the honey; here the hive also says how many fit, who is out in the fields, whether smoke keeps it calm and
 * what stops it, and the bee says where its home and its flower are. Loaded only when Jade is present (it finds the
 * annotation by itself); if this side has no answer from the server, Jade's own two lines stay.
 */
@WailaPlugin
public final class BeesOnSight implements IWailaPlugin {
    private static final ResourceLocation HIVE = id("hive_on_sight"), BEE = id("bee_on_sight");
    private static final ResourceLocation JADE_HIVE = ResourceLocation.withDefaultNamespace("beehive");
    private static final String T = "comamigos_balance.bees.";
    private static final int HOME_RANGE = 32;

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath("comamigos_balance", path);
    }

    @Override
    public void register(IWailaCommonRegistration r) {
        r.registerBlockDataProvider(Hive.INSTANCE, BeehiveBlockEntity.class);
        r.registerEntityDataProvider(OneBee.INSTANCE, Bee.class);
    }

    @Override
    public void registerClient(IWailaClientRegistration r) {
        r.registerBlockComponent(Hive.INSTANCE, BeehiveBlock.class);
        r.registerEntityComponent(OneBee.INSTANCE, Bee.class);
    }

    /** How many bees fit in a hive: 3 by the game's own rule, more when the pack's bees are small. */
    private static int room() {
        if (room < 0) {
            room = BeehiveBlockEntity.MAX_OCCUPANTS;
            try {
                roomField = Class.forName("com.serilum.realisticbees_common_neoforge.config.ConfigHandler").getField("beeHiveBeeSpace");
            } catch (ReflectiveOperationException | LinkageError ignored) {
                // not in this pack
            }
        }
        try {
            return roomField == null ? room : roomField.getInt(null);
        } catch (ReflectiveOperationException e) {
            return room;
        }
    }

    private static int room = -1;
    private static java.lang.reflect.Field roomField;

    private static Component line(String key, ChatFormatting color, Object... args) {
        return Component.translatable(T + key, args).withStyle(color);
    }

    private static Object blocks(CompoundTag d, String key) {
        return IThemeHelper.get().info(d.getInt(key));
    }

    enum Hive implements IBlockComponentProvider, IServerDataProvider<BlockAccessor> {
        INSTANCE;

        @Override
        public void appendServerData(CompoundTag data, BlockAccessor a) {
            if (!(a.getBlockEntity() instanceof BeehiveBlockEntity hive)) return;
            Level level = a.getLevel();
            BlockPos pos = a.getPosition();
            CompoundTag d = new CompoundTag();
            int pollen = 0, young = 0;
            List<BeehiveBlockEntity.Occupant> in = hive.collectComponents().getOrDefault(DataComponents.BEES, List.of());
            for (BeehiveBlockEntity.Occupant o : in) {
                CompoundTag bee = o.entityData().copyTag();
                if (bee.getBoolean("HasNectar")) pollen++;
                if (bee.getInt("Age") < 0) young++;
            }
            d.putInt("in", in.size());
            d.putInt("room", room());
            d.putInt("pollen", pollen);
            d.putInt("young", young);
            d.putInt("out", level.getEntitiesOfClass(Bee.class, new AABB(pos).inflate(HOME_RANGE), b -> pos.equals(b.getHivePos())).size());
            d.putBoolean("smoke", hive.isSedated());
            BlockState s = a.getBlockState();
            if (s.hasProperty(BeehiveBlock.FACING)) {
                Direction front = s.getValue(BeehiveBlock.FACING);
                BlockPos door = pos.relative(front);
                d.putBoolean("shut", !level.getBlockState(door).getCollisionShape(level, door).isEmpty());
            }
            d.putBoolean("rest", level.isNight() || level.isRaining());
            data.put("hf_hive", d);
        }

        @Override
        public void appendTooltip(ITooltip tip, BlockAccessor a, IPluginConfig config) {
            CompoundTag all = a.getServerData();
            BlockState s = a.getBlockState();
            if (!all.contains("hf_hive") || !s.hasProperty(BeehiveBlock.HONEY_LEVEL)) return;
            CompoundTag d = all.getCompound("hf_hive");
            IThemeHelper t = IThemeHelper.get();
            int in = d.getInt("in"), out = d.getInt("out"), honey = s.getValue(BeehiveBlock.HONEY_LEVEL);
            boolean full = honey >= BeehiveBlock.MAX_HONEY_LEVELS;
            tip.remove(JADE_HIVE);
            Object count = in >= d.getInt("room") ? t.success(in) : t.info(in);
            tip.add(Component.translatable(T + (out > 0 ? "hive.count_out" : "hive.count"), count, d.getInt("room"), t.info(out)));
            tip.add(Component.translatable(T + "hive.honey", full ? t.success(honey) : t.info(honey), BeehiveBlock.MAX_HONEY_LEVELS));
            if (full) tip.add(line("hive.ready", ChatFormatting.GREEN));
            if (d.getBoolean("smoke")) tip.add(line("hive.calm", ChatFormatting.GREEN));
            else if (full && in + out > 0) tip.add(line("hive.guarded", ChatFormatting.RED));
            if (d.getBoolean("shut")) tip.add(line("hive.shut", ChatFormatting.RED));
            if (in + out == 0) tip.add(line("hive.empty", ChatFormatting.GRAY));
            if (!a.showDetails() && !a.getPlayer().isShiftKeyDown()) return;      // the pack leaves Jade's own key unbound
            if (d.getInt("pollen") > 0) tip.add(Component.translatable(T + "hive.pollen", blocks(d, "pollen")));
            if (d.getInt("young") > 0) tip.add(Component.translatable(T + "hive.young", blocks(d, "young")));
            if (d.getBoolean("rest") && in > 0) tip.add(line("hive.rest", ChatFormatting.GRAY));
        }

        @Override
        public ResourceLocation getUid() {
            return HIVE;
        }

        /** After Jade's own lines, so that they can be taken out. */
        @Override
        public int getDefaultPriority() {
            return 100;
        }
    }

    enum OneBee implements IEntityComponentProvider, IServerDataProvider<EntityAccessor> {
        INSTANCE;

        @Override
        public void appendServerData(CompoundTag data, EntityAccessor a) {
            if (!(a.getEntity() instanceof Bee bee)) return;
            Level level = a.getLevel();
            CompoundTag d = new CompoundTag();
            BlockPos home = bee.getHivePos();
            if (home != null) {
                d.putInt("home", away(bee, home));
                if (level.isLoaded(home)) {
                    BlockState s = level.getBlockState(home);
                    if (s.hasProperty(BeehiveBlock.HONEY_LEVEL)) d.putInt("honey", s.getValue(BeehiveBlock.HONEY_LEVEL));
                }
            }
            BlockPos flower = bee.getSavedFlowerPos();
            if (flower != null && level.isLoaded(flower)) {
                BlockState s = level.getBlockState(flower);
                if (!s.isAir()) {
                    d.putInt("flower", away(bee, flower));
                    d.putString("flower_name", s.getBlock().getDescriptionId());
                }
            }
            data.put("hf_bee", d);
        }

        private static int away(Bee bee, BlockPos to) {
            return (int) Math.round(Math.sqrt(to.distToCenterSqr(bee.position())));
        }

        @Override
        public void appendTooltip(ITooltip tip, EntityAccessor a, IPluginConfig config) {
            if (!(a.getEntity() instanceof Bee bee)) return;
            if (bee.hasStung()) tip.add(line("bee.stung", ChatFormatting.RED));
            else if (bee.isAngry()) tip.add(line("bee.angry", ChatFormatting.RED));
            if (bee.hasNectar()) tip.add(line("bee.pollen", ChatFormatting.GOLD));
            if (!a.getServerData().contains("hf_bee")) return;
            CompoundTag d = a.getServerData().getCompound("hf_bee");
            if (!d.contains("home")) tip.add(line("bee.homeless", ChatFormatting.GRAY));
            else if (d.contains("honey")) tip.add(Component.translatable(T + "bee.home_honey", blocks(d, "home"), blocks(d, "honey"), BeehiveBlock.MAX_HONEY_LEVELS));
            else tip.add(Component.translatable(T + "bee.home", blocks(d, "home")));
            if (d.contains("flower")) {
                tip.add(Component.translatable(T + "bee.flower", Component.translatable(d.getString("flower_name")), blocks(d, "flower")));
            }
        }

        @Override
        public ResourceLocation getUid() {
            return BEE;
        }
    }
}
