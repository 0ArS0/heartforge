package dev.porting.balance.client;

import dev.porting.balance.tier.BeeSight;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.level.block.BeehiveBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.network.PacketDistributor;
import snownee.jade.api.BlockAccessor;
import snownee.jade.api.EntityAccessor;
import snownee.jade.api.IBlockComponentProvider;
import snownee.jade.api.IEntityComponentProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.WailaPlugin;
import snownee.jade.api.config.IPluginConfig;
import snownee.jade.api.theme.IThemeHelper;

/**
 * What the eye learns from a hive and from a bee (the box Jade draws at the top of the screen). Jade alone counts the
 * bees and the honey; here the hive also says how many fit, who is out in the fields, whether smoke keeps it calm and
 * what stops it, and the bee says where its home and its flower are. Loaded only when Jade is present (it finds the
 * annotation by itself). What only the server knows comes by our own messages (tier/BeeSight), never through Jade, which
 * must stay off the server; while there is no answer, Jade's own lines stay.
 */
@WailaPlugin
public final class BeesOnSight implements IWailaPlugin {
    private static final ResourceLocation HIVE = id("hive_on_sight"), BEE = id("bee_on_sight");
    private static final ResourceLocation JADE_HIVE = ResourceLocation.withDefaultNamespace("beehive");
    private static final String T = "comamigos_balance.bees.";
    private static final long ASK_MS = 500, STALE_MS = 3000;

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath("comamigos_balance", path);
    }

    @Override
    public void registerClient(IWailaClientRegistration r) {
        r.registerBlockComponent(Hive.INSTANCE, BeehiveBlock.class);
        r.registerEntityComponent(OneBee.INSTANCE, Bee.class);
    }

    private static BeeSight.Look wanted;
    private static long wantedAt;

    /** What the server last said of this hive or bee (null while it has not), asking again twice a second. */
    private static CompoundTag ask(BeeSight.Look what) {
        long now = System.currentTimeMillis();
        if (!what.equals(wanted) || now - wantedAt >= ASK_MS) {
            var net = Minecraft.getInstance().getConnection();
            if (net == null || !net.hasChannel(BeeSight.Look.TYPE)) return null;     // a server that does not know the question
            wanted = what;
            wantedAt = now;
            PacketDistributor.sendToServer(what);
        }
        BeeSight.Seen seen = BeeSight.last;
        return seen != null && seen.what().equals(what) && now - BeeSight.lastAt < STALE_MS ? seen.tag() : null;
    }

    private static Component line(String key, ChatFormatting color, Object... args) {
        return Component.translatable(T + key, args).withStyle(color);
    }

    private static Object blocks(CompoundTag d, String key) {
        return IThemeHelper.get().info(d.getInt(key));
    }

    enum Hive implements IBlockComponentProvider {
        INSTANCE;

        @Override
        public void appendTooltip(ITooltip tip, BlockAccessor a, IPluginConfig config) {
            BlockState s = a.getBlockState();
            CompoundTag d = ask(new BeeSight.Look(a.getPosition(), -1));
            if (d == null || !s.hasProperty(BeehiveBlock.HONEY_LEVEL)) return;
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

    enum OneBee implements IEntityComponentProvider {
        INSTANCE;

        @Override
        public void appendTooltip(ITooltip tip, EntityAccessor a, IPluginConfig config) {
            if (!(a.getEntity() instanceof Bee bee)) return;
            if (bee.hasStung()) tip.add(line("bee.stung", ChatFormatting.RED));
            else if (bee.isAngry()) tip.add(line("bee.angry", ChatFormatting.RED));
            if (bee.hasNectar()) tip.add(line("bee.pollen", ChatFormatting.GOLD));
            CompoundTag d = ask(new BeeSight.Look(BlockPos.ZERO, bee.getId()));
            if (d == null) return;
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
