package dev.porting.balance.tier;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.TakenKinds.Kind;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Predicate;
import java.util.stream.Collectors;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * Coração Caído: a boss heart he eats stays in his chest until he dies, with a gift and a curse (TakenGifts) and a nature that says
 * whether that body thirsts and bleeds (TakenKinds). One heart in the Oco, two from the Fragmentado on; in a full chest the new one
 * takes the place of the oldest. Everything he is comes from this list each time, nothing is added and taken away. The list lives in
 * FallenHeart.data under "hearts", oldest first.
 */
public final class TakenHearts {
    private TakenHearts() {}

    static final int[] SLOTS = {1, 2, 2, 2};                   // by stage; the forms beyond the Nexus will bring the third and the fourth
    private static final String HEARTS = "hearts";
    private static final Map<UUID, Sync> SENT = new HashMap<>();
    private static final Map<UUID, List<String>> HELD = new HashMap<>();
    /** Client side: what each player in sight carries, by entity id. */
    public static final Map<Integer, Sync> SEEN = new HashMap<>();

    /** slots = 0: not of this race. fresh: he has just taken the last one. */
    public record Sync(int who, int slots, boolean fresh, List<String> hearts) implements CustomPacketPayload {
        public static final Type<Sync> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "taken_hearts"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Sync> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Sync::who, ByteBufCodecs.VAR_INT, Sync::slots,
                ByteBufCodecs.BOOL, Sync::fresh, ByteBufCodecs.stringUtf8(32).apply(ByteBufCodecs.list(4)), Sync::hearts, Sync::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").playToClient(Sync.TYPE, Sync.CODEC, (s, ctx) -> ctx.enqueueWork(() -> {
            if (s.slots() == 0) SEEN.remove(s.who());
            else SEEN.put(s.who(), s);
            dev.porting.balance.client.TakenClient.changed(s);
        })));
    }

    public static void register(IEventBus bus) {
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (e.getServer().getTickCount() % 20 != 7) return;
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) settle(p, false);
        });
        bus.addListener(PlayerEvent.StartTracking.class, e -> {
            if (!(e.getTarget() instanceof ServerPlayer p) || !(e.getEntity() instanceof ServerPlayer to)) return;
            Sync s = SENT.get(p.getUUID());
            if (s != null && s.slots() > 0) PacketDistributor.sendToPlayer(to, new Sync(p.getId(), s.slots(), false, s.hearts()));
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            SENT.remove(e.getEntity().getUUID());
            HELD.remove(e.getEntity().getUUID());
        });
        TakenGifts.register(bus);
    }

    // ---------------------------------------------------------------- what he carries (both sides)
    public static List<String> held(Player p) {
        if (p instanceof ServerPlayer) return HELD.getOrDefault(p.getUUID(), List.of());
        Sync s = p == null ? null : SEEN.get(p.getId());
        return s == null ? List.of() : s.hearts();
    }

    public static boolean has(Player p, String heart) {
        return held(p).contains(heart);
    }

    private static final Map<List<String>, Set<String>> CHORDS = new ConcurrentHashMap<>();

    /** What these hearts make together. */
    public static Set<String> chords(List<String> hearts) {
        return hearts.size() < 2 ? Set.of() : CHORDS.computeIfAbsent(hearts, h -> {
            var natures = h.stream().map(i -> TakenKinds.ALL.get(i).nature()).collect(Collectors.toSet());
            return TakenKinds.CHORDS.stream().filter(c -> natures.contains(c.a()) && natures.contains(c.b())).map(TakenKinds.Chord::id).collect(Collectors.toUnmodifiableSet());
        });
    }

    static boolean chord(Player p, String id) {
        return chords(held(p)).contains(id);
    }

    private static Set<String> newer(List<String> before, List<String> after) {
        Set<String> out = new TreeSet<>(chords(after));
        out.removeAll(chords(before));
        return out;
    }

    /** How many hearts fit in his chest; 0 = not of this race. */
    public static int slots(Player p) {
        if (p instanceof ServerPlayer sp) return ModList.get().isLoaded("neoorigins") && FallenHeart.is(sp) ? SLOTS[FallenHeart.stage(sp)] : 0;
        Sync s = p == null ? null : SEEN.get(p.getId());
        return s == null ? 0 : s.slots();
    }

    private static boolean any(ServerPlayer p, Predicate<Kind> what) {
        for (String h : held(p)) if (what.test(TakenKinds.ALL.get(h))) return true;
        return false;
    }

    static boolean thirsts(ServerPlayer p) {
        return any(p, Kind::thirst);
    }

    static boolean bleeds(ServerPlayer p) {
        return any(p, Kind::blood);
    }

    // ---------------------------------------------------------------- taking one
    static MutableComponent text(String key, Object... args) {
        return Component.translatable("comamigos_balance.taken." + key, args);
    }

    static Component name(String heart) {
        return BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, heart + "_heart")).getDescription();
    }

    static String id(BossHeartItem.Def def) {
        return def.id().substring(0, def.id().length() - "_heart".length());
    }

    /** Why this heart can't be taken now, or null. */
    static Component refusal(Player p, BossHeartItem.Def def) {
        if (has(p, id(def))) return text("same");
        return def.tier() > TierSync.known() ? text("early") : null;
    }

    /** The heart that has to leave for another to come in, or null when there is room. */
    static String leaving(Player p) {
        List<String> held = held(p);
        return held.isEmpty() || held.size() < slots(p) ? null : held.get(0);
    }

    static void take(ServerPlayer p, BossHeartItem.Def def) {
        if (refusal(p, def) != null) return;
        String heart = id(def);
        List<String> before = held(p);
        String out = add(p, heart);
        p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 1.6f, 0.7f);
        MutableComponent said = out == null ? text("took", name(heart)) : text("swapped", name(heart), name(out));
        for (String c : newer(before, held(p))) said.append(" ").append(text("chord", text("chord." + c)));
        say(p, said);
    }

    /** Puts it in; what had to leave for it, or null. */
    private static String add(ServerPlayer p, String heart) {
        String out = leaving(p);
        List<String> now = new ArrayList<>(held(p));
        if (out != null) now.remove(out);
        now.add(heart);
        write(p, now);
        settle(p, true);
        return out;
    }

    static void say(ServerPlayer p, MutableComponent text) {
        p.displayClientMessage(text.withStyle(s -> s.withColor(0xA98BFF)), true);
    }

    /** For whoever looks after the server: see, give back or take away; the stage too. Asks for permission in each part, never at the root. */
    public static void commands(com.mojang.brigadier.CommandDispatcher<net.minecraft.commands.CommandSourceStack> d) {
        d.register(Commands.literal("heartforge").then(Commands.literal("coracoes").requires(s -> s.hasPermission(2)).then(Commands.argument("quem", EntityArgument.player())
                .then(Commands.literal("ver").executes(c -> report(c.getSource(), EntityArgument.getPlayer(c, "quem"))))
                .then(Commands.literal("dar").then(Commands.argument("coracao", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(TakenKinds.ALL.keySet(), b)).executes(c -> {
                    ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                    String heart = StringArgumentType.getString(c, "coracao");
                    if (slots(p) == 0 || !TakenKinds.ALL.containsKey(heart) || has(p, heart)) return 0;
                    add(p, heart);
                    return report(c.getSource(), p);
                })))
                .then(Commands.literal("tirar").executes(c -> {
                    ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                    if (slots(p) == 0) return 0;
                    write(p, List.of());
                    settle(p, false);
                    return report(c.getSource(), p);
                }))
                .then(Commands.literal("ritmo").then(Commands.argument("estagio", IntegerArgumentType.integer(0, 3)).executes(c -> {
                    ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                    if (slots(p) == 0) return 0;
                    FallenHeart.data(p).putInt("stage", IntegerArgumentType.getInteger(c, "estagio"));
                    settle(p, false);
                    return report(c.getSource(), p);
                }))))));
    }

    private static int report(net.minecraft.commands.CommandSourceStack to, ServerPlayer p) {
        to.sendSuccess(() -> Component.literal(p.getGameProfile().getName() + ": " + held(p) + " de " + slots(p) + "; sede " + thirsts(p) + ", sangue " + bleeds(p) + "; "
                + FallenHeart.data(p)), true);
        return 1;
    }

    // ---------------------------------------------------------------- keeping
    private static List<String> read(ServerPlayer p) {
        List<String> out = new ArrayList<>();
        for (Tag t : FallenHeart.data(p).getList(HEARTS, Tag.TAG_STRING))
            if (TakenKinds.ALL.containsKey(t.getAsString()) && !out.contains(t.getAsString())) out.add(t.getAsString());
        return out;
    }

    private static void write(ServerPlayer p, List<String> hearts) {
        ListTag l = new ListTag();
        for (String h : hearts) l.add(StringTag.valueOf(h));
        FallenHeart.data(p).put(HEARTS, l);
    }

    /** The body that comes back from death brings nothing in the chest. */
    static void forget(CompoundTag data) {
        data.remove(HEARTS);
        data.remove(TakenGifts.COUNTS);
    }

    /** Another race now: the chest closes, and the blood he had before this race comes back to him. */
    static void leave(ServerPlayer p) {
        forget(FallenHeart.data(p));
        settle(p, false);
        BloodBond.farewell(p);
    }

    /** Once a second: what is kept in the character becomes what he is, for the rules, for his blood and for those who see him. */
    private static void settle(ServerPlayer p, boolean fresh) {
        int slots = slots(p);
        if (slots == 0 && !SENT.containsKey(p.getUUID())) return;
        List<String> hearts = List.of();
        if (slots > 0) {
            hearts = read(p);
            if (hearts.size() > slots) {
                hearts = hearts.subList(hearts.size() - slots, hearts.size());
                write(p, hearts);
            }
            hearts = List.copyOf(hearts);
            HELD.put(p.getUUID(), hearts);
        } else HELD.remove(p.getUUID());
        if (slots > 0) BloodBond.settle(p, hearts);
        else TakenGifts.clear(p);
        Sync now = new Sync(p.getId(), slots, false, hearts);
        if (!now.equals(SENT.get(p.getUUID()))) PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new Sync(p.getId(), slots, fresh, hearts));
        if (slots > 0) SENT.put(p.getUUID(), now);
        else SENT.remove(p.getUUID());
    }

    /** Client: the item in front of one of this race. */
    static boolean describeMine(BossHeartItem.Def def, List<Component> out) {
        Player me = dev.porting.balance.client.TakenClient.me();
        if (me == null || slots(me) == 0) return false;
        describe(me, def, out);
        return true;
    }

    /** What the item says to him instead of the passing effects it has for everyone else. */
    static void describe(Player p, BossHeartItem.Def def, List<Component> out) {
        Kind k = TakenKinds.ALL.get(id(def));
        if (k == null) return;
        out.add(text("title").withStyle(ChatFormatting.GRAY));
        out.add(text(k.id() + ".gift").withStyle(ChatFormatting.BLUE));
        out.add(text(k.id() + ".curse").withStyle(ChatFormatting.RED));
        out.add(text("nature", text("nature." + k.nature().name().toLowerCase(java.util.Locale.ROOT))).withStyle(ChatFormatting.DARK_GRAY));
        Component no = refusal(p, def);
        String gone = leaving(p);
        out.add(no != null ? no.copy().withStyle(ChatFormatting.GRAY) : gone == null ? text("fits").withStyle(ChatFormatting.GRAY)
                : text("leaves", name(gone)).withStyle(ChatFormatting.GOLD));
        if (no == null) {
            List<String> now = new ArrayList<>(held(p)), next = new ArrayList<>(now);
            if (gone != null) next.remove(gone);
            next.add(k.id());
            for (String c : newer(now, List.copyOf(next))) out.add(text("makes", name(next.get(0)), text("chord." + c), text("chord." + c + ".does")).withStyle(ChatFormatting.AQUA));
        }
        out.add(text("last").withStyle(ChatFormatting.DARK_GRAY));
        if (def.key()) out.add(text("sneak").withStyle(ChatFormatting.GOLD));
    }
}
