package dev.porting.balance.guardian;

import dev.porting.balance.ComamigosBalance;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The guardians of the dead places: what exists of them in the game. */
public final class Guardians {
    private Guardians() {}

    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ComamigosBalance.MOD_ID);
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, ComamigosBalance.MOD_ID);
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ComamigosBalance.MOD_ID);
    private static final DeferredRegister<BlockEntityType<?>> TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ComamigosBalance.MOD_ID);
    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> HEARD = new LinkedHashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> KNIGHT = ENTITIES.register("cavaleiro_sem_juramento", () ->
            EntityType.Builder.<Guardian>of((t, l) -> new Guardian(t, l, Guardian.Kind.KNIGHT), MobCategory.MONSTER).sized(2.3f, 3.9f).eyeHeight(3.5f).fireImmune()
                    .clientTrackingRange(8).updateInterval(1).build("cavaleiro_sem_juramento"));
    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> RINGER = ENTITIES.register("sineiro_afogado", () ->
            EntityType.Builder.<Guardian>of((t, l) -> new Guardian(t, l, Guardian.Kind.RINGER), MobCategory.MONSTER).sized(3.0f, 5.0f).eyeHeight(4.1f)
                    .clientTrackingRange(8).updateInterval(1).build("sineiro_afogado"));

    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> CROWNED = ENTITIES.register("coroado_do_inverno", () ->
            EntityType.Builder.<Guardian>of((t, l) -> new Guardian(t, l, Guardian.Kind.CROWNED), MobCategory.MONSTER).sized(2.8f, 4.3f).eyeHeight(3.9f)
                    .clientTrackingRange(8).updateInterval(1).build("coroado_do_inverno"));

    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> STRAW = ENTITIES.register("guarda_da_seara", () ->
            EntityType.Builder.<Guardian>of((t, l) -> new Guardian(t, l, Guardian.Kind.STRAW), MobCategory.MONSTER).sized(2.0f, 6.6f).eyeHeight(6.0f)
                    .clientTrackingRange(8).updateInterval(1).build("guarda_da_seara"));
    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> KING = ENTITIES.register("rei_nao_posto", () ->
            EntityType.Builder.<Guardian>of((t, l) -> new Guardian(t, l, Guardian.Kind.KING), MobCategory.MONSTER).sized(3.4f, 7.0f).eyeHeight(6.4f)
                    .clientTrackingRange(8).updateInterval(1).build("rei_nao_posto"));

    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> SKY = last("o_peso_do_ceu", Guardian.Kind.SKY, 3.0f, 9.0f, 8.0f);
    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> STONE = last("o_que_dormia_na_pedra", Guardian.Kind.STONE, 2.4f, 9.6f, 7.0f);
    public static final DeferredHolder<EntityType<?>, EntityType<Guardian>> FORGE = last("a_forja_de_coracoes", Guardian.Kind.FORGE, 4.0f, 9.6f, 8.0f);

    private static DeferredHolder<EntityType<?>, EntityType<Guardian>> last(String name, Guardian.Kind kind, float wide, float high, float eye) {
        return ENTITIES.register(name, () -> EntityType.Builder.<Guardian>of((t, l) -> new Guardian(t, l, kind), MobCategory.MONSTER).sized(wide, high).eyeHeight(eye).fireImmune()
                .clientTrackingRange(10).updateInterval(1).build(name));
    }

    private static BlockBehaviour.Properties hidden() {
        return BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(-1, 3600000).sound(SoundType.STONE).noLootTable().isValidSpawn((s, l, p, e) -> false)
                .pushReaction(net.minecraft.world.level.material.PushReaction.BLOCK);
    }

    public static final DeferredBlock<Seat.SeatBlock> SEAT_KNIGHT = BLOCKS.registerBlock("assento_cavaleiro", Seat.SeatBlock::new, hidden());
    public static final DeferredBlock<Seat.SeatBlock> SEAT_RINGER = BLOCKS.registerBlock("assento_sineiro", Seat.SeatBlock::new, hidden());
    public static final DeferredBlock<Seat.SeatBlock> SEAT_CROWNED = BLOCKS.registerBlock("assento_coroado", Seat.SeatBlock::new, hidden());
    public static final DeferredBlock<Seat.SeatBlock> SEAT_STRAW = BLOCKS.registerBlock("assento_seara", Seat.SeatBlock::new, hidden());
    public static final DeferredBlock<Seat.SeatBlock> SEAT_KING = BLOCKS.registerBlock("assento_rei", Seat.SeatBlock::new, hidden());
    public static final DeferredBlock<Seat.SeatBlock> SEAT_SKY = BLOCKS.registerBlock("assento_atlante", Seat.SeatBlock::new, hidden());
    public static final DeferredBlock<Rift> RIFT = BLOCKS.registerBlock("fenda", Rift::new, BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(-1, 3600000).noLootTable().noCollission().noOcclusion().lightLevel(s -> 13)
            .pushReaction(net.minecraft.world.level.material.PushReaction.BLOCK));
    public static final DeferredBlock<Seat.SeatBlock> SEAT_FORGE = BLOCKS.registerBlock("assento_forja", Seat.SeatBlock::new, hidden());
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<Seat>> SEAT_TYPE = TYPES.register("assento",
            () -> BlockEntityType.Builder.of(Seat::new, SEAT_KNIGHT.get(), SEAT_RINGER.get(), SEAT_CROWNED.get(), SEAT_STRAW.get(), SEAT_KING.get(), SEAT_SKY.get(), SEAT_FORGE.get()).build(null));

    private static final DeferredRegister<StructureType<?>> STRUCTURES = DeferredRegister.create(Registries.STRUCTURE_TYPE, ComamigosBalance.MOD_ID);
    private static final DeferredRegister<StructurePieceType> PIECES = DeferredRegister.create(Registries.STRUCTURE_PIECE, ComamigosBalance.MOD_ID);
    public static final DeferredHolder<StructureType<?>, StructureType<Place>> PLACE = STRUCTURES.register("morada", () -> () -> Place.CODEC);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> PLACE_PIECE = PIECES.register("morada", () -> Place.Piece::new);

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        DeferredHolder<SoundEvent, SoundEvent> s = SOUNDS.register("guardian." + name, id -> SoundEvent.createVariableRangeEvent(id));
        HEARD.put(name, s);
        return s;
    }

    /** far = what is heard (and almost only felt) from a distance; the others are heard close. */
    public static final DeferredHolder<SoundEvent, SoundEvent> HOOF = sound("casco"), STEP = sound("passo"), FAR = sound("longe"), WATER = sound("agua"), CUT = sound("corte"),
            CRASH = sound("baque"), CHAIN = sound("corrente"), BELL = sound("sino"), BELL_DULL = sound("sino_surdo"), IRON = sound("ferro"), FLESH = sound("carne"),
            EMBERS = sound("brasas"), HORN = sound("trompa"), CALL = sound("desafio");
    static {                                                                      // called by name, from the table of the client (GuardianSounds)
        for (String s : ("relincho bufo esforco brado espada risco fogo roda chama gemido zunido arrasto mergulho borbulha jorro cheia onda "
                + "bramido bramido_curto ronco patada bufada pata cava gelo gelos nevasca sopro puxa_ar galhada sineta coracao degelo "
                + "estaca raiz palha range parte latas grasno bando asas foice gira uivo uivo_curto rosno lamento lamento_curto suspiro marcha viga jarro caco areia engole seca taca").split(" ")) sound(s);
    }

    public static SoundEvent heard(String name) {
        var s = HEARD.get(name);
        return s == null ? null : s.get();
    }

    // ---- for who builds: an egg for each, only in creative ----

    private static final net.neoforged.neoforge.registries.DeferredRegister.Items ITEMS = net.neoforged.neoforge.registries.DeferredRegister.createItems(ComamigosBalance.MOD_ID);
    public static final java.util.List<net.neoforged.neoforge.registries.DeferredItem<net.neoforged.neoforge.common.DeferredSpawnEggItem>> EGGS = java.util.List.of(
            egg(KNIGHT, 0x2A2D35, 0xE08A2C), egg(RINGER, 0x24444C, 0xB9742F), egg(CROWNED, 0xD5D9DE, 0x7C1E1E), egg(STRAW, 0xB48D3A, 0x38281A), egg(KING, 0x5A5662, 0xD6AE48), egg(SKY, 0x8C8778, 0x3E5E8C), egg(STONE, 0x15101E, 0x8F5BD0), egg(FORGE, 0x1E1A1A, 0xE0602A));

    private static net.neoforged.neoforge.registries.DeferredItem<net.neoforged.neoforge.common.DeferredSpawnEggItem> egg(DeferredHolder<EntityType<?>, EntityType<Guardian>> who, int shell, int spots) {
        return ITEMS.register(who.getId().getPath() + "_spawn_egg", () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(who, shell, spots, new net.minecraft.world.item.Item.Properties()));
    }

    public static void register(IEventBus modBus) {
        ENTITIES.register(modBus);
        ITEMS.register(modBus);
        modBus.addListener(net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent.class, e -> {
            if (e.getTabKey() == net.minecraft.world.item.CreativeModeTabs.SPAWN_EGGS) EGGS.forEach(i -> e.accept(i.get()));
        });
        SOUNDS.register(modBus);
        BLOCKS.register(modBus);
        TYPES.register(modBus);
        STRUCTURES.register(modBus);
        PIECES.register(modBus);
        Rift.listen(net.neoforged.neoforge.common.NeoForge.EVENT_BUS);
        Last.listen(net.neoforged.neoforge.common.NeoForge.EVENT_BUS);
        modBus.addListener(EntityAttributeCreationEvent.class, e -> {
            e.put(KNIGHT.get(), Guardian.attributes().build());
            e.put(RINGER.get(), Guardian.attributes().build());
            e.put(CROWNED.get(), Guardian.attributes().build());
            e.put(STRAW.get(), Guardian.attributes().build());
            e.put(KING.get(), Guardian.attributes().build());
            e.put(SKY.get(), Guardian.attributes().build());
            e.put(STONE.get(), Guardian.attributes().build());
            e.put(FORGE.get(), Guardian.attributes().build());
        });
    }
}
