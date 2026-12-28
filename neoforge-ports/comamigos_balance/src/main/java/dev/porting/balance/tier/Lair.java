package dev.porting.balance.tier;

import com.mojang.serialization.MapCodec;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.statue.BossStatue;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The Dracônico's lair: one Coração de Brasa per dragon, anywhere he likes. What he hoards around it (blocks of metal and gems,
 * trophies) is worth points; points, different kinds of treasure and the world's era make its level, from Ninho to Trono.
 * The heart alone is only a Ninho: each greater form is a sculpture that takes the ground around it (LairForm) and asks for a piece forged in
 * the dragon's own fire (LairPiece). The treasure must keep up: the lair is worth the lesser of its form and its hoard.
 * Everything it gives works only for its dragon, within REACH blocks of the heart, and never adds damage nor hearts.
 */
public final class Lair {
    private Lair() {}

    static final int REACH = 24, HOARD = 8, HOARD_HEIGHT = 4, MOST = 64;       // treasure: blocks around the heart; blocks of one kind that count
    static final int[] POINTS = {0, 0, 100, 400, 1200, 3000}, KINDS = {0, 0, 3, 5, 7, 9}, ERA = {0, 2, 3, 4, 6, 7};   // by level, 1 to 5
    static final String[] ROMAN = {"", "I", "II", "III", "IV", "V"};
    static boolean shaping;                                                       // the lair itself is moving its blocks: they don't answer
    private static final String KEY = "hf_lair";
    private static final Map<String, Integer> WORTH = Map.ofEntries(Map.entry("copper", 1), Map.entry("iron", 3), Map.entry("gold", 10), Map.entry("emerald", 15),
            Map.entry("diamond", 40), Map.entry("netherite", 150), Map.entry("lapis", 3), Map.entry("redstone", 2), Map.entry("amethyst", 2), Map.entry("quartz", 1),
            Map.entry("silver", 5), Map.entry("zinc", 2), Map.entry("brass", 3), Map.entry("steel", 5), Map.entry("sapphire", 15), Map.entry("mythril", 30),
            Map.entry("manasteel", 10), Map.entry("elementium", 30), Map.entry("terrasteel", 80), Map.entry("dragonsteel_fire", 150),
            Map.entry("dragonsteel_ice", 150), Map.entry("dragonsteel_lightning", 150), Map.entry("relic", 75), Map.entry("dragon_egg", 250));

    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ComamigosBalance.MOD_ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ComamigosBalance.MOD_ID);
    public static final DeferredRegister<BlockEntityType<?>> TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ComamigosBalance.MOD_ID);
    public static final DeferredBlock<HeartBlock> BLOCK = BLOCKS.registerBlock("ember_heart", HeartBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(5f, 1200f).sound(SoundType.NETHERITE_BLOCK).noOcclusion().noLootTable()
                    .pushReaction(net.minecraft.world.level.material.PushReaction.BLOCK)
                    .lightLevel(s -> s.getValue(HeartBlock.LEVEL) == 0 ? 0 : 7 + s.getValue(HeartBlock.LEVEL)));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<HeartEntity>> TYPE = TYPES.register("ember_heart",
            () -> BlockEntityType.Builder.of(HeartEntity::new, BLOCK.get()).build(null));
    public static final DeferredItem<BlockItem> ITEM = ITEMS.registerItem("ember_heart", p -> new BlockItem(BLOCK.get(), p),
            new Item.Properties().stacksTo(1).fireResistant().rarity(Rarity.RARE));
    /** What raises it: PIECES.get(form - 2). */
    public static final List<DeferredItem<LairPiece>> PIECES = new java.util.ArrayList<>();

    static {
        LairForm.register();
        String[] names = {"lair_claws", "lair_ribs", "lair_skull", "lair_crown"};
        for (int f = 2; f <= 5; f++) {
            int form = f;
            PIECES.add(ITEMS.registerItem(names[f - 2], p -> new LairPiece(p, form), new Item.Properties().stacksTo(1).fireResistant().rarity(f < 4 ? Rarity.RARE : Rarity.EPIC)));
        }
    }

    /** Where each dragon now in his lair stands: its level. */
    private static final Map<UUID, Integer> HOME = new HashMap<>();
    private static final Map<UUID, Long> WARNED = new HashMap<>();

    public static void register(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        TYPES.register(modBus);
    }

    /** The heart and every block of the sculptures. */
    public static Block[] blocks() {
        return java.util.stream.Stream.concat(java.util.stream.Stream.of((Block) BLOCK.get()), LairForm.PARTS.stream().map(DeferredBlock::get)).toArray(Block[]::new);
    }

    // ---- what the dragon knows of his lair
    private static CompoundTag data(Player p) { return p.getPersistentData().getCompound(KEY); }

    static BlockPos place(ServerPlayer p) { return data(p).contains("at") ? BlockPos.of(data(p).getLong("at")) : null; }

    private static boolean sameWorld(ServerPlayer p) { return data(p).getString("dim").equals(p.level().dimension().location().toString()); }

    private static boolean dragon(Player p) { return p instanceof ServerPlayer sp && ModList.get().isLoaded("neoorigins") && WingLoad.DRACONIC.equals(OriginsCompat.race(sp)); }

    /** Is he in it, and what level is it? 0 = not there. */
    static int level(ServerPlayer p) { return HOME.getOrDefault(p.getUUID(), 0); }

    /** How fast the glands work here. */
    static float pace(ServerPlayer p) { int l = level(p); return l >= 2 ? 1.2f : l == 1 ? 1.1f : 1f; }

    /** From level III on, breath and roar cost 15% less at home. */
    static float cost(ServerPlayer p, float normal) { return level(p) >= 3 ? normal * 0.85f : normal; }

    /** From level IV on, rain and frost don't bite him there. */
    static boolean sheltered(ServerPlayer p) { return level(p) >= 4; }

    private static HeartEntity heart(ServerPlayer p) {
        BlockPos at = place(p);
        return at != null && sameWorld(p) && p.serverLevel().isLoaded(at) && p.serverLevel().getBlockEntity(at) instanceof HeartEntity h && p.getUUID().equals(h.owner) ? h : null;
    }

    static Component name(int form) { return Component.translatable("comamigos_balance.lair.name." + form); }

    static void say(ServerPlayer p, String key, Object... args) { p.displayClientMessage(Component.translatable("comamigos_balance.lair." + key, args), true); }

    /** The lair moves its own blocks: none of them takes it for a blow. */
    private static void shape(Runnable work) {
        shaping = true;
        try { work.run(); } finally { shaping = false; }
    }

    // ---- life
    public static void events(IEventBus bus) {
        LairCall.events(bus);
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> { HOME.remove(e.getEntity().getUUID()); WARNED.remove(e.getEntity().getUUID()); });
        bus.addListener(PlayerEvent.Clone.class, e -> {
            CompoundTag old = e.getOriginal().getPersistentData().getCompound(KEY);
            if (!old.isEmpty()) e.getEntity().getPersistentData().put(KEY, old.copy());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            int t = e.getServer().getTickCount();
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) {
                if (sheltered(p) && p.getTicksFrozen() > 0) p.setTicksFrozen(Math.max(0, p.getTicksFrozen() - 6));
                if ((t + p.getId()) % 20 == 0) second(p);
            }
        });
        // the throne: weak creatures lose the nerve to go after anyone near it, while its dragon is there
        bus.addListener(LivingChangeTargetEvent.class, e -> {
            if (!HOME.containsValue(5) || !(e.getEntity() instanceof Monster m) || !(e.getNewAboutToBeSetTarget() instanceof Player t)) return;
            if (m.getAttributeBaseValue(Attributes.MAX_HEALTH) > 40 || Signatures.isBoss(m)) return;
            for (ServerPlayer p : ((ServerLevel) m.level()).players())
                if (level(p) == 5 && place(p).closerToCenterThan(t.position(), REACH)) { e.setCanceled(true); return; }
        });
        // a Dragão da Montanha never falls badly at home
        bus.addListener(LivingFallEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer p && level(p) > 0 && LineageMemories.stage(p) >= 4) e.setCanceled(true);
        });
    }

    private static void second(ServerPlayer p) {
        BlockPos at = place(p);
        if (at == null || !dragon(p) || !p.isAlive()) { HOME.remove(p.getUUID()); return; }
        HeartEntity h = heart(p);
        boolean in = h != null && at.closerToCenterThan(p.position(), REACH);
        if (in) {
            if (HOME.put(p.getUUID(), h.level) == null) h.count = 0;                       // just came home: look at the treasure at once
            if (h.count-- <= 0) { h.count = 10; h.weigh(p); }
        } else HOME.remove(p.getUUID());
        int l = h == null ? 0 : h.level;
        if (h != null && (in ? l >= 2 : LineageMemories.stage(p) >= 4)) watch(p, at);
    }

    /** Someone walks towards the lair: from which side, never where exactly. Away from it only the Dragão da Montanha feels it. */
    private static void watch(ServerPlayer p, BlockPos at) {
        long now = p.server.getTickCount();
        if (now < WARNED.getOrDefault(p.getUUID(), 0L)) return;
        for (LivingEntity e : p.serverLevel().getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(at).inflate(REACH + 8))) {
            boolean threat = e instanceof Mob m && m.getTarget() instanceof Player || e instanceof Player o && o != p && !o.isSpectator() && !o.isCreative() && !p.isAlliedTo(o);
            if (!threat || !e.isAlive()) continue;
            double dx = e.getX() - at.getX() - 0.5, dz = e.getZ() - at.getZ() - 0.5;
            String side = Math.abs(dx) > Math.abs(dz) ? dx > 0 ? "east" : "west" : dz > 0 ? "south" : "north";
            say(p, "near", Component.translatable("comamigos_balance.lair." + side));
            p.playNotifySound(SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 0.7f, 0.8f);
            WARNED.put(p.getUUID(), now + 400);
            return;
        }
    }

    /** What kind of treasure this is, or null. */
    static String kind(BlockState s) {
        if (s.isAir()) return null;
        if (s.is(BossStatue.BLOCK.get())) return "relic";
        String id = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
        if (id.equals("dragon_egg")) return "dragon_egg";
        if (id.equals("amethyst_block")) return "amethyst";
        if (id.equals("quartz_block")) return "quartz";
        if (id.matches("(waxed_)?((exposed|weathered|oxidized)_copper|copper_block)")) return "copper";
        return s.getTags().map(k -> k.location().getPath()).filter(k -> k.startsWith("storage_blocks/") && WORTH.containsKey(k.substring(15)))
                .map(k -> k.substring(15)).findFirst().orElse(null);
    }

    /** The treasure around the heart: how many of each kind. */
    static Map<String, Integer> hoard(Level l, BlockPos at) {
        Map<String, Integer> out = new HashMap<>();
        for (BlockPos b : BlockPos.betweenClosed(at.offset(-HOARD, -HOARD_HEIGHT, -HOARD), at.offset(HOARD, HOARD_HEIGHT, HOARD))) {
            String k = kind(l.getBlockState(b));
            if (k != null) out.merge(k, 1, Integer::sum);
        }
        return out;
    }

    static int points(Map<String, Integer> hoard) {
        int n = 0;
        for (var e : hoard.entrySet()) n += WORTH.get(e.getKey()) * Math.min(MOST, e.getValue());
        return n;
    }

    static int levelFor(int points, int kinds, int era) {
        int l = 1;
        while (l < 5 && points >= POINTS[l + 1] && kinds >= KINDS[l + 1] && era >= ERA[l + 1]) l++;
        return l;
    }

    /** A hand on the heart, or on any block of its sculpture. */
    static InteractionResult touch(Level l, BlockPos pos, Player who, ItemStack held) {
        if (!(who instanceof ServerPlayer p)) return InteractionResult.SUCCESS;
        if (!(l.getBlockEntity(pos) instanceof HeartEntity h)) return InteractionResult.CONSUME;
        if (!p.getUUID().equals(h.owner) || !pos.equals(place(p))) { say(p, "other"); return InteractionResult.CONSUME; }
        if (h.rise >= 0) return InteractionResult.CONSUME;
        h.weigh(p);
        int form = h.form();
        if (held.getItem() instanceof LairPiece piece) { raise(p, h, held, piece); return InteractionResult.CONSUME; }
        if (LairCall.bone(held)) { LairCall.offer(p, h.level, pos, held); return InteractionResult.CONSUME; }
        if (DragonTrials.callRite(p)) return InteractionResult.CONSUME;
        if (h.built > form && !h.grow(p)) return InteractionResult.CONSUME;                      // it was greater elsewhere: here it lacks room
        int n = h.level + 1;
        if (h.level == 5) say(p, "full", name(5), h.points);
        else if (h.points < POINTS[n] || h.kinds < KINDS[n]) say(p, "status", ROMAN[h.level], name(h.level), h.points, POINTS[n], h.kinds, KINDS[n]);
        else if (Tiers.current(p.server) < ERA[n]) say(p, "status_young", ROMAN[h.level], name(h.level));
        else say(p, "status_piece", ROMAN[h.level], name(h.level), PIECES.get(n - 2).get().getDescription());
        return InteractionResult.CONSUME;
    }

    /** A forged piece is offered to the heart: everything is checked before it is taken. */
    private static void raise(ServerPlayer p, HeartEntity h, ItemStack held, LairPiece piece) {
        int n = piece.form;
        if (n <= h.built) { say(p, "piece_past"); return; }
        if (n > h.built + 1) { say(p, "piece_early", name(n), name(n - 1)); return; }
        if (!LairPiece.tempered(held)) { say(p, "piece_cold"); return; }
        if (h.form() < h.built) { h.grow(p); return; }
        if (h.points < POINTS[n] || h.kinds < KINDS[n]) { say(p, "piece_poor", name(n), h.points, POINTS[n], h.kinds, KINDS[n]); return; }
        if (Tiers.current(p.server) < ERA[n]) { say(p, "piece_young", name(n)); return; }
        h.built = n;
        if (!h.grow(p)) { h.built = n - 1; return; }
        if (!p.isCreative()) held.shrink(1);
        h.setChanged();
    }

    // ---- the heart
    public static final class HeartBlock extends BaseEntityBlock {
        public static final IntegerProperty LEVEL = IntegerProperty.create("nivel", 0, 5);          // 0 = cold
        public static final net.minecraft.world.level.block.state.properties.DirectionProperty FACING =
                net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING;
        private static final MapCodec<HeartBlock> CODEC = simpleCodec(HeartBlock::new);
        private static final VoxelShape SHAPE = Block.box(2, 0, 2, 14, 14, 14);

        public HeartBlock(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(LEVEL, 0).setValue(FACING, Direction.SOUTH));
        }

        @Override
        protected MapCodec<? extends BaseEntityBlock> codec() { return CODEC; }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(LEVEL, FACING); }

        @Override
        protected RenderShape getRenderShape(BlockState s) { return RenderShape.MODEL; }

        @Override
        protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            int f = s.getValue(LEVEL), half = f < 2 ? 0 : LairForm.of(f).wide / 2;
            return f < 2 ? SHAPE : LairForm.shape(f, half, 0, half, s.getValue(FACING));
        }

        @Override
        protected boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) { return true; }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState s) { return new HeartEntity(pos, s); }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext c) {
            BlockState mine = defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite());    // the sculpture looks at whoever set it down
            if (!(c.getPlayer() instanceof ServerPlayer p)) return mine;
            String no = !dragon(p) ? "blood" : Tiers.current(p.server) < ERA[1] ? "young" : null;
            if (no == null) return mine.setValue(LEVEL, 1);
            say(p, no);
            p.inventoryMenu.sendAllDataToRemote();                             // his game already thought it was placed
            return null;
        }

        @Override
        public void setPlacedBy(Level l, BlockPos pos, BlockState s, LivingEntity by, ItemStack st) {
            super.setPlacedBy(l, pos, s, by, st);
            if (!(by instanceof ServerPlayer p) || !(l.getBlockEntity(pos) instanceof HeartEntity h)) return;
            boolean moved = place(p) != null;
            h.owner = p.getUUID();
            h.setChanged();
            CompoundTag d = new CompoundTag();
            d.putLong("at", pos.asLong());
            d.putString("dim", l.dimension().location().toString());
            p.getPersistentData().put(KEY, d);
            say(p, moved ? "moved" : "founded");
            l.playSound(null, pos, SoundEvents.RESPAWN_ANCHOR_CHARGE, SoundSource.BLOCKS, 1f, 0.6f);
            ((ServerLevel) l).sendParticles(ParticleTypes.LAVA, pos.getX() + 0.5, pos.getY() + 0.9, pos.getZ() + 0.5, 12, 0.3, 0.2, 0.3, 0);
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player who, BlockHitResult hit) {
            return touch(l, pos, who, ItemStack.EMPTY);
        }

        @Override
        protected net.minecraft.world.ItemInteractionResult useItemOn(ItemStack st, BlockState s, Level l, BlockPos pos, Player who, net.minecraft.world.InteractionHand hand, BlockHitResult hit) {
            if (!(st.getItem() instanceof LairPiece) && !LairCall.bone(st)) return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
            touch(l, pos, who, st);
            return net.minecraft.world.ItemInteractionResult.sidedSuccess(l.isClientSide);
        }

        @Override
        protected void onRemove(BlockState s, Level l, BlockPos pos, BlockState now, boolean moved) {
            if (!s.is(now.getBlock()) && l instanceof ServerLevel sl && l.getBlockEntity(pos) instanceof HeartEntity h && h.owner != null
                    && sl.getServer().getPlayerList().getPlayer(h.owner) instanceof ServerPlayer p && pos.equals(place(p)) && sameWorld(p)) {
                p.getPersistentData().remove(KEY);
                HOME.remove(p.getUUID());
                say(p, "lost");
            }
            super.onRemove(s, l, pos, now, moved);
            if (!s.is(now.getBlock()) && !l.isClientSide) shape(() -> LairForm.clear(l, pos));
        }

        @Override
        protected List<ItemStack> getDrops(BlockState s, LootParams.Builder b) {
            ItemStack out = new ItemStack(ITEM.get());                                    // it remembers how great it was
            if (b.getOptionalParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.BLOCK_ENTITY) instanceof HeartEntity h && h.built > 1) {
                CompoundTag t = new CompoundTag();
                t.putInt("built", h.built);
                BlockItem.setBlockEntityData(out, TYPE.get(), t);
            }
            return List.of(out);
        }

        @Override
        public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level l, BlockState s, BlockEntityType<T> t) {
            return l.isClientSide ? null : createTickerHelper(t, TYPE.get(), HeartEntity::tick);
        }

        @Override
        public void animateTick(BlockState s, Level l, BlockPos pos, net.minecraft.util.RandomSource r) {
            int n = s.getValue(LEVEL);
            if (n == 1 && r.nextInt(4) == 0)
                l.addParticle(ParticleTypes.SMALL_FLAME, pos.getX() + 0.3 + r.nextDouble() * 0.4, pos.getY() + 0.85, pos.getZ() + 0.3 + r.nextDouble() * 0.4, 0, 0.01, 0);
        }
    }

    public static final class HeartEntity extends BlockEntity {
        UUID owner;
        int points, kinds, level = 1, count;
        int built = 1;                                                     // the greatest form its pieces have paid for
        int rise = -1, to;                                                 // the layer that rises next, and of which form

        public HeartEntity(BlockPos pos, BlockState s) { super(TYPE.get(), pos, s); }

        int form() { return getBlockState().getValue(HeartBlock.LEVEL); }

        /** A heart whose dragon went elsewhere, or who is no dragon any more, goes cold and its sculpture falls. */
        static void tick(Level l, BlockPos pos, BlockState s, HeartEntity h) {
            if (h.rise >= 0 && l.getGameTime() % 7 == 0) h.layer();
            if ((l.getGameTime() + pos.asLong()) % 40 != 0 || h.owner == null || !(l.getServer().getPlayerList().getPlayer(h.owner) instanceof ServerPlayer p)) return;
            boolean alive = dragon(p) && pos.equals(place(p)) && data(p).getString("dim").equals(l.dimension().location().toString());
            int form = s.getValue(HeartBlock.LEVEL);
            if (alive && form == 0) l.setBlockAndUpdate(pos, s.setValue(HeartBlock.LEVEL, 1));
            else if (!alive && form > 0) {
                h.rise = -1;
                shape(() -> LairForm.clear(l, pos));
                l.setBlockAndUpdate(pos, s.setValue(HeartBlock.LEVEL, 0));
            }
        }

        /** Starts to raise the greatest form it has, if there is room; if not, shows its dragon what is in the way. */
        boolean grow(ServerPlayer p) {
            LairForm f = LairForm.of(built);
            BlockPos bad = LairForm.obstacle(level(), built, worldPosition, getBlockState().getValue(HeartBlock.FACING));
            if (bad != null) {
                say(p, "room", name(built), f.wide, f.high, level().getBlockState(bad).getBlock().getName());
                ServerLevel l = (ServerLevel) level();
                l.sendParticles(p, ParticleTypes.FLAME, true, bad.getX() + 0.5, bad.getY() + 0.5, bad.getZ() + 0.5, 40, 0.35, 0.35, 0.35, 0.01);
                double r = f.wide / 2.0, cx = worldPosition.getX() + 0.5, cz = worldPosition.getZ() + 0.5;
                for (double a = -r; a <= r; a += 0.5)                                       // the edge of the ground it asks for
                    for (int e = 0; e < 4; e++)
                        l.sendParticles(p, ParticleTypes.SOUL_FIRE_FLAME, true, cx + (e == 0 ? -r : e == 1 ? r : a), worldPosition.getY() + 0.1, cz + (e == 2 ? -r : e == 3 ? r : a), 1, 0, 0, 0, 0);
                return false;
            }
            to = built;
            rise = 0;
            setChanged();
            return true;
        }

        /** One more layer of the sculpture comes out of the ground; what stood there of the lesser form gives way. */
        private void layer() {
            ServerLevel l = (ServerLevel) level();
            Direction face = getBlockState().getValue(HeartBlock.FACING);
            LairForm f = LairForm.of(to);
            int y = rise;
            shape(() -> {
                if (y == 0) l.setBlock(worldPosition, getBlockState().setValue(HeartBlock.LEVEL, to), 2 | 16);
                for (BlockPos at : BlockPos.betweenClosed(worldPosition.offset(-5, y, -5), worldPosition.offset(5, y, 5))) {
                    BlockState s = l.getBlockState(at);
                    if (s.getBlock() instanceof LairForm.PartBlock b && b.form != to && worldPosition.equals(b.heart(at, s))) l.setBlock(at, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16 | 32);
                }
                LairForm.each(to, worldPosition, face, y, (at, s) -> {
                    if (l.getBlockState(at).canBeReplaced()) l.setBlock(at, s, 2 | 16 | 32);
                });
            });
            double x = worldPosition.getX() + 0.5, z = worldPosition.getZ() + 0.5, half = f.wide / 2.0;
            makeWay(l, new net.minecraft.world.phys.AABB(worldPosition).inflate(f.wide / 2, 0, f.wide / 2).expandTowards(0, f.high - 1, 0), x, z, half);
            l.sendParticles(ParticleTypes.LAVA, x, worldPosition.getY() + y + 0.5, z, 10 + 4 * to, half * 0.6, 0.2, half * 0.6, 0);
            l.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, x, worldPosition.getY() + 0.4, z, 6 + 2 * to, half * 0.7, 0.1, half * 0.7, 0.02);
            l.playSound(null, worldPosition, SoundEvents.DEEPSLATE_BRICKS_PLACE, SoundSource.BLOCKS, 1.6f, 0.5f + 0.03f * y);
            l.playSound(null, worldPosition, SoundEvents.WARDEN_HEARTBEAT, SoundSource.BLOCKS, 1.2f, 0.6f);
            if (++rise < f.high) { setChanged(); return; }
            rise = -1;
            setChanged();
            l.playSound(null, worldPosition, SoundEvents.ENDER_DRAGON_GROWL, SoundSource.BLOCKS, 1.2f, 0.95f - to * 0.06f);
            l.sendParticles(ParticleTypes.FLAME, x, worldPosition.getY() + f.high * 0.5, z, 40 * to, half * 0.7, f.high * 0.3, half * 0.7, 0.05);
            if (owner != null && l.getServer().getPlayerList().getPlayer(owner) instanceof ServerPlayer p) {
                weigh(p);
                if (level == to) say(p, "risen", ROMAN[to], name(to));
            }
        }

        /** Whoever stands where the stone comes up is set down beside it, never shut inside. */
        private static void makeWay(ServerLevel l, net.minecraft.world.phys.AABB box, double x, double z, double half) {
            for (net.minecraft.world.entity.Entity e : l.getEntities((net.minecraft.world.entity.Entity) null, box, e -> e instanceof LivingEntity || e instanceof net.minecraft.world.entity.item.ItemEntity)) {
                if (e.isSpectator() || l.noCollision(e, e.getBoundingBox().deflate(0.02))) continue;
                double a = Math.atan2(e.getZ() - z, e.getX() - x);
                search:
                for (int turn = 0; turn < 16; turn++) {                                     // the nearest side first, then around
                    double b = a + (turn % 2 == 0 ? 1 : -1) * ((turn + 1) / 2) * Math.PI / 8, k = (half + 1.0) / Math.max(Math.abs(Math.cos(b)), Math.abs(Math.sin(b)));
                    for (int up = 0; up <= 6; up++)
                        for (int sign = 1; sign >= -1; sign -= 2) {
                            double tx = x + Math.cos(b) * k, ty = Math.floor(box.minY) + up * sign, tz = z + Math.sin(b) * k;
                            net.minecraft.world.phys.AABB there = e.getBoundingBox().move(tx - e.getX(), ty - e.getY(), tz - e.getZ());
                            if (!l.noCollision(e, there) || l.noCollision(e, there.move(0, -1, 0)) || l.containsAnyLiquid(there)) continue;
                            e.teleportTo(tx, ty, tz);
                            break search;
                        }
                }
            }
        }

        /** Counts the treasure again and settles the level: no greater than its form. */
        void weigh(ServerPlayer p) {
            if (rise >= 0) return;
            Map<String, Integer> found = hoard(level(), worldPosition);
            int was = level;
            points = Lair.points(found);
            kinds = found.size();
            level = Math.max(1, Math.min(form(), levelFor(points, kinds, Tiers.current(p.server))));
            if (was == level) return;
            setChanged();
            if (HOME.containsKey(p.getUUID())) HOME.put(p.getUUID(), level);
            say(p, level > was ? "grew" : "shrank", ROMAN[level], name(level));
            if (level > was) level().playSound(null, worldPosition, SoundEvents.ENDER_DRAGON_GROWL, SoundSource.BLOCKS, 0.7f, 0.8f + level * 0.05f);
        }

        private Level level() { return super.level; }

        @Override
        protected void saveAdditional(CompoundTag t, HolderLookup.Provider r) {
            super.saveAdditional(t, r);
            if (owner != null) t.putUUID("owner", owner);
            t.putInt("points", points);
            t.putInt("kinds", kinds);
            t.putInt("nivel", level);
            t.putInt("built", built);
            t.putInt("rise", rise);
            t.putInt("to", to);
        }

        @Override
        protected void loadAdditional(CompoundTag t, HolderLookup.Provider r) {
            super.loadAdditional(t, r);
            owner = t.hasUUID("owner") ? t.getUUID("owner") : null;
            points = t.getInt("points");
            kinds = t.getInt("kinds");
            level = Math.clamp(t.getInt("nivel"), 1, 5);
            built = Math.clamp(t.getInt("built"), 1, 5);
            to = Math.clamp(t.getInt("to"), 2, 5);
            rise = t.contains("rise") ? Math.min(t.getInt("rise"), LairForm.of(to).high - 1) : -1;
        }
    }
}
