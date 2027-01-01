package dev.porting.balance.guardian;

import com.mojang.serialization.Codec;
import dev.porting.balance.ComamigosBalance;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.Capabilities;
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
 * keep five flames alive through the wind. The heart goes back to him (and he leaves it again when he falls); the oil is what it costs, and it comes
 * out of another heart crushed under the press of Create (data/.../recipe/wake). The lamp is never used up: it cools.
 */
public final class Wake {
    private Wake() {}

    /** What one lamp holds, what one heart gives, and what one wake burns. A wake that the wind put out leaves half of it. */
    public static final int FULL = 1000, LEFT = 500;
    /** Ticks a lamp cools after a wake: five days of the world. After one that failed: two minutes. */
    public static final int COOLS = 120000, COOLS_FAILED = 2400;
    public static final TagKey<Item> HEARTS = TagKey.create(Registries.ITEM, id("unburied_hearts"));

    private static final DeferredRegister<FluidType> FLUID_TYPES = DeferredRegister.create(NeoForgeRegistries.FLUID_TYPES, ComamigosBalance.MOD_ID);
    private static final DeferredRegister<Fluid> FLUIDS = DeferredRegister.create(Registries.FLUID, ComamigosBalance.MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ComamigosBalance.MOD_ID);
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ComamigosBalance.MOD_ID);
    private static final DeferredRegister<DataComponentType<?>> PARTS = DeferredRegister.create(Registries.DATA_COMPONENT_TYPE, ComamigosBalance.MOD_ID);

    public static final DeferredHolder<FluidType, FluidType> OIL_TYPE = FLUID_TYPES.register("oleo_de_coracao",
            () -> new FluidType(FluidType.Properties.create().density(1200).viscosity(3000).temperature(310).lightLevel(5)));
    public static final DeferredHolder<Fluid, BaseFlowingFluid.Source> OIL = FLUIDS.register("oleo_de_coracao", () -> new BaseFlowingFluid.Source(oil()));
    public static final DeferredHolder<Fluid, BaseFlowingFluid.Flowing> OIL_FLOWING = FLUIDS.register("oleo_de_coracao_corrente", () -> new BaseFlowingFluid.Flowing(oil()));

    /** It is only ever carried in pipes, basins and lamps: there is no such liquid lying in the world, nor in a bucket. */
    private static BaseFlowingFluid.Properties oil() { return new BaseFlowingFluid.Properties(OIL_TYPE, OIL, OIL_FLOWING); }

    public static final DeferredHolder<DataComponentType<?>, DataComponentType<SimpleFluidContent>> HOLDS = PARTS.register("candeia_oleo",
            () -> DataComponentType.<SimpleFluidContent>builder().persistent(SimpleFluidContent.CODEC).networkSynchronized(SimpleFluidContent.STREAM_CODEC).build());
    /** Game time at which the wick is cold again. */
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Long>> COLD_AT = PARTS.register("candeia_fria",
            () -> DataComponentType.<Long>builder().persistent(Codec.LONG).networkSynchronized(ByteBufCodecs.VAR_LONG).build());

    public static final DeferredItem<WakeLamp> LAMP = ITEMS.registerItem("candeia", WakeLamp::new, new Item.Properties().stacksTo(1).fireResistant().rarity(Rarity.EPIC));
    public static final DeferredHolder<EntityType<?>, EntityType<Vigil>> VIGIL = ENTITIES.register("vigilia", () ->
            EntityType.Builder.<Vigil>of(Vigil::new, MobCategory.MISC).sized(0.6f, 2.4f).fireImmune().clientTrackingRange(6).updateInterval(4).build("vigilia"));

    private static final Map<String, Supplier<EntityType<Guardian>>> WHO = new LinkedHashMap<>();
    static {
        WHO.put("cavaleiro", Guardians.KNIGHT);
        WHO.put("sineiro", Guardians.RINGER);
        WHO.put("coroado", Guardians.CROWNED);
        WHO.put("espantalho", Guardians.STRAW);
        WHO.put("rei", Guardians.KING);
    }
    public static final List<String> NAMES = List.copyOf(WHO.keySet());

    /** Whose heart it is, or null. */
    static String whose(ItemStack heart) {
        ResourceLocation at = BuiltInRegistries.ITEM.getKey(heart.getItem());
        String path = at.getPath();
        return heart.is(HEARTS) && path.endsWith("_heart") && WHO.containsKey(path.substring(0, path.length() - 6)) ? path.substring(0, path.length() - 6) : null;
    }

    static EntityType<Guardian> body(String who) { return WHO.get(who).get(); }

    static Item heart(String who) { return BuiltInRegistries.ITEM.get(id(who + "_heart")); }

    static int oil(ItemStack lamp) { return lamp.getOrDefault(HOLDS, SimpleFluidContent.EMPTY).getAmount(); }

    public static boolean full(ItemStack lamp) { return oil(lamp) >= FULL; }

    static void oil(ItemStack lamp, int amount) {
        if (amount <= 0) lamp.remove(HOLDS);
        else lamp.set(HOLDS, SimpleFluidContent.copyOf(new FluidStack(OIL.get(), Math.min(FULL, amount))));
    }

    static ResourceLocation id(String path) { return ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, path); }

    public static void register(IEventBus modBus) {
        FLUID_TYPES.register(modBus);
        FLUIDS.register(modBus);
        PARTS.register(modBus);
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        modBus.addListener(RegisterCapabilitiesEvent.class, e -> e.registerItem(Capabilities.FluidHandler.ITEM, (stack, none) -> new FluidHandlerItemStack(HOLDS, stack, FULL) {
            @Override public boolean isFluidValid(int tank, FluidStack f) { return f.is(OIL.get()); }
            @Override public boolean canFillFluidType(FluidStack f) { return f.is(OIL.get()); }
            @Override public boolean canDrainFluidType(FluidStack f) { return false; }       // what goes into a lamp only comes out burning
        }, LAMP.get()));
    }
}
