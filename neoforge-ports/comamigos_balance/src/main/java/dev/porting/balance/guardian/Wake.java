package dev.porting.balance.guardian;

import com.mojang.serialization.Codec;
import dev.porting.balance.ComamigosBalance;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.fluids.BaseFlowingFluid;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.FluidType;
import net.neoforged.neoforge.fluids.SimpleFluidContent;
import net.neoforged.neoforge.fluids.capability.templates.FluidHandlerItemStack;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * The wake of the unburied: what it takes to have one of the guardians stand up again. His heart, a lamp that burns the oil of a heart, and people who
 * keep five flames alive through the wind. The lamp is made around his heart and comes out burning with it; after that it drinks the oil of a heart crushed
 * under the press of Create (data/.../recipe/wake), two nights for each. The oil remembers whose it is, and it is he who comes. The lamp is never used up: it cools.
 */
public final class Wake {
    private Wake() {}

    /** What one lamp holds and one wake burns. A heart under the press gives twice as much. */
    public static final int FULL = 500;
    /** Ticks a lamp cools after a wake: five days of the world. After one that failed (the oil is still in it): ten minutes. */
    public static final int COOLS = 120000, COOLS_FAILED = 12000;

    private static final DeferredRegister<FluidType> FLUID_TYPES = DeferredRegister.create(NeoForgeRegistries.FLUID_TYPES, ComamigosBalance.MOD_ID);
    private static final DeferredRegister<Fluid> FLUIDS = DeferredRegister.create(Registries.FLUID, ComamigosBalance.MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ComamigosBalance.MOD_ID);
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ComamigosBalance.MOD_ID);
    private static final DeferredRegister<DataComponentType<?>> PARTS = DeferredRegister.create(Registries.DATA_COMPONENT_TYPE, ComamigosBalance.MOD_ID);

    public static final DeferredHolder<FluidType, FluidType> OIL_TYPE = FLUID_TYPES.register("oleo_de_coracao",
            () -> new FluidType(FluidType.Properties.create().density(1200).viscosity(3000).temperature(310).lightLevel(5)) {
                @Override public ItemStack getBucket(FluidStack f) { return bucket(f.get(Wake.OF)); }
                @Override public Component getDescription(FluidStack f) { return f.has(Wake.OF) ? WakeLamp.text("oleo_de", name(f.get(Wake.OF))) : super.getDescription(f); }
            });
    public static final DeferredHolder<Fluid, BaseFlowingFluid.Source> OIL = FLUIDS.register("oleo_de_coracao", () -> new BaseFlowingFluid.Source(oil()));
    public static final DeferredHolder<Fluid, BaseFlowingFluid.Flowing> OIL_FLOWING = FLUIDS.register("oleo_de_coracao_corrente", () -> new BaseFlowingFluid.Flowing(oil()));

    /** It is only ever carried in pipes, basins, buckets and lamps: there is no such liquid lying in the world. */
    private static BaseFlowingFluid.Properties oil() { return new BaseFlowingFluid.Properties(OIL_TYPE, OIL, OIL_FLOWING).bucket(() -> Wake.BUCKET.get()); }

    public static final DeferredHolder<DataComponentType<?>, DataComponentType<SimpleFluidContent>> HOLDS = PARTS.register("candeia_oleo",
            () -> DataComponentType.<SimpleFluidContent>builder().persistent(SimpleFluidContent.CODEC).networkSynchronized(SimpleFluidContent.STREAM_CODEC).build());
    /** Whose heart the oil came out of: one of {@link #NAMES}. On the oil, and on the bucket that carries it. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<String>> OF = PARTS.register("oleo_de",
            () -> DataComponentType.<String>builder().persistent(Codec.STRING).networkSynchronized(ByteBufCodecs.STRING_UTF8).build());
    /** Game time at which the wick is cold again. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Long>> COLD_AT = PARTS.register("candeia_fria",
            () -> DataComponentType.<Long>builder().persistent(Codec.LONG).networkSynchronized(ByteBufCodecs.VAR_LONG).build());

    public static final DeferredItem<WakeLamp> LAMP = ITEMS.registerItem("candeia", WakeLamp::new, new Item.Properties().stacksTo(1).fireResistant().rarity(Rarity.EPIC));
    /** For who has no pipes: it goes from the basin to the spout, and is not poured on the ground. */
    public static final DeferredItem<BucketItem> BUCKET = ITEMS.registerItem("balde_de_oleo_de_coracao", p -> new BucketItem(OIL.get(), p) {
        @Override public InteractionResultHolder<ItemStack> use(Level level, Player who, InteractionHand hand) { return InteractionResultHolder.pass(who.getItemInHand(hand)); }
        @Override public void appendHoverText(ItemStack s, TooltipContext ctx, List<Component> out, TooltipFlag flag) {
            if (s.has(OF)) out.add(WakeLamp.text("de", name(s.get(OF))).withStyle(ChatFormatting.GRAY));
        }
        @Override public boolean emptyContents(Player who, Level level, BlockPos at, BlockHitResult hit, ItemStack bucket) { return false; }
    }, new Item.Properties().craftRemainder(Items.BUCKET).stacksTo(1));
    /** One night of oil, half a heart: what the heart of the third age asks for. A glass bottle on the basin fills one, and so does the spout. */
    public static final DeferredItem<Item> FLASK = ITEMS.registerItem("frasco_de_oleo_de_coracao", p -> new Item(p) {
        @Override public void appendHoverText(ItemStack s, TooltipContext ctx, List<Component> out, TooltipFlag flag) {
            if (s.has(OF)) out.add(WakeLamp.text("de", name(s.get(OF))).withStyle(ChatFormatting.GRAY));
        }
    }, new Item.Properties().craftRemainder(Items.GLASS_BOTTLE).stacksTo(16));
    public static final DeferredHolder<EntityType<?>, EntityType<Vigil>> VIGIL = ENTITIES.register("vigilia", () ->
            EntityType.Builder.<Vigil>of(Vigil::new, MobCategory.MISC).sized(0.6f, 2.4f).fireImmune().clientTrackingRange(6).updateInterval(4).build("vigilia"));

    private static final Map<String, Supplier<EntityType<Guardian>>> WHO = new LinkedHashMap<>();
    static {
        WHO.put("cavaleiro", Guardians.KNIGHT);
        WHO.put("sineiro", Guardians.RINGER);
        WHO.put("coroado", Guardians.CROWNED);
        WHO.put("espantalho", Guardians.STRAW);
        WHO.put("rei", Guardians.KING);
        WHO.put("atlante", Guardians.SKY);
    }
    public static final List<String> NAMES = List.copyOf(WHO.keySet());

    static EntityType<Guardian> body(String who) { return WHO.get(who).get(); }

    static Component name(String who) { return WHO.containsKey(who) ? body(who).getDescription() : Component.empty(); }

    /** Whoever the lamp would call tonight, or null: dry, or with oil that came out of nobody. */
    static String whose(ItemStack lamp) {
        SimpleFluidContent in = lamp.getOrDefault(HOLDS, SimpleFluidContent.EMPTY);
        String who = in.get(OF);
        return in.getAmount() >= FULL && who != null && WHO.containsKey(who) ? who : null;
    }

    public static boolean full(ItemStack lamp) { return whose(lamp) != null; }

    private static FluidStack oil(String who, int amount) {
        FluidStack f = new FluidStack(OIL.get(), amount);
        if (who != null) f.set(OF, who);
        return f;
    }

    static void fill(ItemStack lamp, String who) { lamp.set(HOLDS, SimpleFluidContent.copyOf(oil(who, FULL))); }

    /** A lamp ready for the night with the oil of this one, for who builds. */
    public static ItemStack lamp(String who) {
        ItemStack lamp = new ItemStack(LAMP.get());
        fill(lamp, who);
        return lamp;
    }

    public static ItemStack bucket(String who) {
        ItemStack bucket = new ItemStack(BUCKET.get());
        if (who != null) bucket.set(OF, who);
        return bucket;
    }

    public static ItemStack flask(String who) {
        ItemStack flask = new ItemStack(FLASK.get());
        if (who != null) flask.set(OF, who);
        return flask;
    }

    /** A glass bottle held to whatever has a night of oil in it: basin, tank, drain. */
    private static void bottle(PlayerInteractEvent.RightClickBlock e) {
        if (!e.getItemStack().is(Items.GLASS_BOTTLE)) return;
        IFluidHandler in = e.getLevel().getCapability(Capabilities.FluidHandler.BLOCK, e.getPos(), e.getFace());
        if (in == null) return;
        for (int t = 0; t < in.getTanks(); t++) {
            FluidStack f = in.getFluidInTank(t);
            if (!f.is(OIL.get()) || !f.has(OF)) continue;
            FluidStack some = f.copyWithAmount(FULL);
            if (in.drain(some, IFluidHandler.FluidAction.SIMULATE).getAmount() < FULL) continue;
            e.setCanceled(true);
            e.setCancellationResult(InteractionResult.sidedSuccess(e.getLevel().isClientSide));
            if (e.getLevel().isClientSide) return;
            in.drain(some, IFluidHandler.FluidAction.EXECUTE);
            e.getEntity().setItemInHand(e.getHand(), ItemUtils.createFilledResult(e.getItemStack(), e.getEntity(), flask(f.get(OF))));
            e.getLevel().playSound(null, e.getPos(), SoundEvents.BOTTLE_FILL, SoundSource.PLAYERS, 1, 0.8f);
            return;
        }
    }

    static ResourceLocation id(String path) { return ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, path); }

    public static void register(IEventBus modBus) {
        FLUID_TYPES.register(modBus);
        FLUIDS.register(modBus);
        PARTS.register(modBus);
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        NeoForge.EVENT_BUS.addListener(PlayerInteractEvent.RightClickBlock.class, Wake::bottle);
        modBus.addListener(RegisterCapabilitiesEvent.class, e -> e.registerItem(Capabilities.FluidHandler.ITEM, (stack, none) -> new net.neoforged.neoforge.fluids.capability.wrappers.FluidBucketWrapper(stack) {   // a class of its own: Create refuses the plain one in a bucket that is not plain
            @Override public FluidStack getFluid() { return container.is(BUCKET.get()) ? oil(container.get(OF), FluidType.BUCKET_VOLUME) : super.getFluid(); }
        }, BUCKET.get()));
        modBus.addListener(RegisterCapabilitiesEvent.class, e -> e.registerItem(Capabilities.FluidHandler.ITEM, (stack, none) -> new FluidHandlerItemStack(HOLDS, stack, FULL) {
            @Override public boolean isFluidValid(int tank, FluidStack f) { return f.is(OIL.get()) && f.has(OF); }
            @Override public boolean canFillFluidType(FluidStack f) { return isFluidValid(0, f) && f.getAmount() >= FULL; }      // a whole night or nothing: no lamp is left with a little of one and no room for another
            @Override public boolean canDrainFluidType(FluidStack f) { return false; }       // what goes into a lamp only comes out burning
        }, LAMP.get()));
    }
}
