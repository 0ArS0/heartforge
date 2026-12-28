package dev.porting.balance.tier;

import com.cyberday1.neoorigins.attachment.OriginAttachments;
import com.cyberday1.neoorigins.attachment.PlayerOriginData;
import com.cyberday1.neoorigins.compat.kubejs.KubeJSEventBridge;
import com.cyberday1.neoorigins.evolution.EssenceEvolutionManager;
import com.cyberday1.neoorigins.network.NeoOriginsNetwork;
import com.cyberday1.neoorigins.config.GameplayConfig;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Memories: how Dracônico, Demon, Ent and Elfo reach their first three evolutions, in place of the kills NeoOrigins
 * counts (LineageTrials watches the feats, LineageBook says how many are asked for). A memory is lived (its target is
 * reached), then settles in the body, one at a time, every so many dawns the character sees; with enough settled the
 * player accepts the change on the lineage screen. All of it is kept in the character and outlives death and relogging.
 * The game rule hfLineageMemories turned off gives the hunt back: kills never stop being counted. Coração Caído has his own
 * trials (FallenHeart), only shown through here. Only loaded when NeoOrigins is installed.
 */
public final class LineageMemories {
    private LineageMemories() {}

    private static final String KEY = "hf_memories";
    static final int ACTIVE = 0, LIVED = 1, SETTLED = 2, USED = 3;

    /** What this character may work on right now, read again every second. */
    static final class Now {
        String race = "";
        int tier;
        boolean on, dirty = true;
        CompoundTag sent;
    }

    private static final Map<UUID, Now> NOW = new HashMap<>();

    static Now now(ServerPlayer p) {
        Now n = NOW.get(p.getUUID());
        if (n == null) {
            NOW.put(p.getUUID(), n = new Now());
            look(p, n);
        }
        return n;
    }

    private static void look(ServerPlayer p, Now n) {
        String race = LineageBook.key(OriginsCompat.race(p));
        int tier = race.equals("fallen") ? FallenHeart.stage(p) : stage(p);
        boolean on = p.serverLevel().getGameRules().getBoolean(LineageNet.rule);
        if (!race.equals(n.race) || tier != n.tier || on != n.on) n.dirty = true;
        n.race = race;
        n.tier = tier;
        n.on = on;
    }

    /** The evolution of this character: the three NeoOrigins keeps, and then our own, kept beside the memories. */
    static int stage(ServerPlayer p) {
        int tier = WingLoad.raceTier(p);
        return tier < 3 ? tier : 3 + p.getPersistentData().getCompound(KEY).getCompound(LineageBook.key(OriginsCompat.race(p))).getInt("beyond");
    }

    /** Beyond the third form the world has to have come far enough: era III for the fourth, and so on; its memories may be lived one era before. */
    static boolean early(ServerPlayer p, int form) { return form > 3 && Tiers.current(p.server) < form - 1; }

    /** Do memories, and not kills, make this character evolve? */
    public static boolean rules(ServerPlayer p) {
        String race = LineageBook.key(OriginsCompat.race(p));
        return !race.isEmpty() && p.serverLevel().getGameRules().getBoolean(LineageNet.rule);
    }

    // ---- what is kept
    static CompoundTag data(ServerPlayer p) {
        CompoundTag root = p.getPersistentData();
        if (!root.contains(KEY)) root.put(KEY, new CompoundTag());
        CompoundTag all = root.getCompound(KEY);
        String race = now(p).race;
        if (!all.contains(race)) all.put(race, new CompoundTag());
        return all.getCompound(race);
    }

    /** The memory's own notes: "n" how far, "s" its state, anything else the trial keeps. */
    static CompoundTag notes(ServerPlayer p, String id) {
        CompoundTag d = data(p);
        if (!d.contains(id)) d.put(id, new CompoundTag());
        return d.getCompound(id);
    }

    private static int state(CompoundTag d, String id) { return d.getCompound(id).getInt("s"); }

    /** Up to the third form a leftover of an earlier one still serves; beyond it each form is lived in its own time. */
    private static boolean fits(ServerPlayer p, Now n, int form) {
        return n.tier < 3 ? form <= 3 : form == n.tier + 1 && form <= LineageBook.last(n.race) && Tiers.current(p.server) >= form - 2;
    }

    /** May this character still live this memory now? Forms already reached stay open: one leftover may serve the next. */
    static boolean open(ServerPlayer p, String race, String id) {
        Now n = now(p);
        return n.on && n.race.equals(race) && id.charAt(0) - '0' <= n.tier + 1 && fits(p, n, id.charAt(0) - '0') && !p.isCreative() && !p.isSpectator()
                && p.isAlive() && state(data(p), id) == ACTIVE;
    }

    static int get(ServerPlayer p, String id) { return data(p).getCompound(id).getInt("n"); }

    /** Sets how far a memory went; reaching its target makes it lived. */
    static void set(ServerPlayer p, String id, int value) {
        CompoundTag m = notes(p, id);
        if (m.getInt("s") != ACTIVE) return;
        LineageBook.Memory book = LineageBook.memory(now(p).race, id);
        if (book == null) return;
        int n = Math.clamp(value, 0, book.total());
        if (n == m.getInt("n")) return;
        m.putInt("n", n);
        now(p).dirty = true;
        if (n >= book.total()) live(p, id);
    }

    static void add(ServerPlayer p, String id, int more) { set(p, id, get(p, id) + more); }

    /** Counts each different thing once ("set"). */
    static boolean once(ServerPlayer p, String id, String what) {
        CompoundTag seen = notes(p, id).getCompound("set");
        if (seen.contains(what)) return false;
        seen.putBoolean(what, true);
        notes(p, id).put("set", seen);
        set(p, id, seen.size());
        return true;
    }

    /** Whole attempts still going start over: death, a jump across the world, leaving in the middle. */
    static void undo(ServerPlayer p) {
        String race = now(p).race;
        if (race.isEmpty() || race.equals("fallen")) return;
        CompoundTag d = data(p);
        for (int s = 1; s <= LineageBook.last(race); s++) for (LineageBook.Memory m : LineageBook.form(race, s).memories())
            if (m.whole() && d.contains(m.id()) && state(d, m.id()) == ACTIVE) {
                d.remove(m.id());
                now(p).dirty = true;
            }
    }

    private static void live(ServerPlayer p, String id) {
        CompoundTag d = data(p), m = notes(p, id);
        m.putInt("s", LIVED);
        for (String k : List.copyOf(m.getAllKeys())) if (!Set.of("s", "n").contains(k)) keep(d, id, k, m);
        ListOrder.add(d, id);
        if (!d.contains("day")) d.putLong("day", day(p));
        now(p).dirty = true;
        p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 1f, 0.7f);
    }

    /** Places other memories come back to (the altar, the lookout) outlive the memory that made them. */
    private static void keep(CompoundTag d, String id, String k, CompoundTag m) {
        if (k.equals("place")) d.put("place" + id, m.get(k).copy());
        m.remove(k);
    }

    /** Lived memories wait in the order they came. */
    private static final class ListOrder {
        static void add(CompoundTag d, String id) {
            String q = d.getString("queue");
            d.putString("queue", q.isEmpty() ? id : q + " " + id);
        }

        static String first(CompoundTag d) {
            String q = d.getString("queue");
            return q.isEmpty() ? null : q.split(" ")[0];
        }

        static void drop(CompoundTag d) {
            String q = d.getString("queue");
            int cut = q.indexOf(' ');
            d.putString("queue", cut < 0 ? "" : q.substring(cut + 1));
        }
    }

    /** Dawns seen by the world: the day changes when the sun comes up. */
    static long day(ServerPlayer p) { return p.server.overworld().getDayTime() / 24000L; }

    /** Settles at most one memory, once enough dawns went by with this character here. */
    private static void dawn(ServerPlayer p) {
        CompoundTag d = data(p);
        String id = ListOrder.first(d);
        long today = day(p);
        if (id == null) {
            if (d.contains("day")) { d.remove("day"); d.remove("dawns"); }
            return;
        }
        if (!d.contains("day")) d.putLong("day", today);
        if (d.getLong("day") == today) return;
        d.putLong("day", today);                               // days nobody saw don't add up: each look counts one dawn at most
        int dawns = d.getInt("dawns") + 1;
        now(p).dirty = true;
        LineageBook.Form next = LineageBook.form(now(p).race, Math.min(LineageBook.last(now(p).race), now(p).tier + 1));
        if (dawns < next.dawns()) {
            d.putInt("dawns", dawns);
            return;
        }
        d.remove("dawns");
        notes(p, id).putInt("s", SETTLED);
        ListOrder.drop(d);
    }

    // ---- the change
    private record Count(List<String> used, int have, int kinds, boolean enough, boolean ready) {}

    /** The settled memories that would be spent on the next form: its own first, then the leftovers it admits. */
    private static Count count(ServerPlayer p) {
        Now n = now(p);
        LineageBook.Form next = LineageBook.form(n.race, n.tier + 1);
        if (next == null) return new Count(List.of(), 0, 0, false, false);
        CompoundTag d = data(p);
        List<LineageBook.Memory> mine = new ArrayList<>(), old = new ArrayList<>();
        for (LineageBook.Memory m : next.memories()) if (state(d, m.id()) == SETTLED) mine.add(m);
        for (int s = 1; s <= n.tier; s++) for (LineageBook.Memory m : LineageBook.form(n.race, s).memories()) if (state(d, m.id()) == SETTLED) old.add(m);
        List<LineageBook.Memory> all = new ArrayList<>(mine);
        all.addAll(old.subList(0, Math.min(next.old(), old.size())));
        Set<String> kinds = new HashSet<>();
        for (LineageBook.Memory m : all) kinds.add(m.nature());
        int hunt = d.getInt("hunt" + (n.tier + 1)), have = all.size() + hunt;
        List<String> used = new ArrayList<>();
        for (LineageBook.Memory m : all) if (used.size() < next.need() - hunt) used.add(m.id());
        boolean enough = have >= next.need() && kinds.size() >= next.kinds();
        return new Count(used, have, kinds.size(), enough, enough && !early(p, n.tier + 1) && (!next.rite() || d.getInt("rite") > n.tier));
    }

    // ---- the Rite that closes a form beyond the third
    /** 0 it can begin, 1 not enough memories yet, 2 the world is young, 3 done, 4 or more: 3 + dawns to wait after failing; -1 no Rite to do. */
    static int rite(ServerPlayer p) {
        Now n = now(p);
        LineageBook.Form next = LineageBook.form(n.race, n.tier + 1);
        if (!n.on || next == null || !next.rite()) return -1;
        CompoundTag d = data(p);
        if (d.getInt("rite") > n.tier) return 3;
        if (early(p, n.tier + 1)) return 2;
        if (!count(p).enough) return 1;
        long wait = d.getLong("riteAgain") - day(p);
        return wait > 0 ? 3 + (int) Math.min(3, wait) : 0;
    }

    static void riteDone(ServerPlayer p) {
        data(p).putInt("rite", now(p).tier + 1);
        data(p).remove("riteAgain");
        now(p).dirty = true;
    }

    /** Failing costs three dawns of preparation, never what was already lived. */
    static void riteFailed(ServerPlayer p) {
        data(p).putLong("riteAgain", day(p) + 3);
        now(p).dirty = true;
    }

    /** Kills made before the memories came are not lost: they stand for part of the next form, never for all of it. */
    private static void credit(ServerPlayer p, Now n) {
        if (n.tier >= 3) return;
        CompoundTag d = data(p);
        if (d.getBoolean("met")) return;
        d.putBoolean("met", true);
        LineageBook.Form next = LineageBook.form(n.race, n.tier + 1);
        if (next == null) return;
        int from = n.tier == 0 ? 0 : GameplayConfig.killsForTier(n.tier), to = GameplayConfig.killsForTier(n.tier + 1);
        int kills = p.getData(OriginAttachments.originData()).getEssenceKills();
        int worth = Math.clamp((long) next.need() * (kills - from) / Math.max(1, to - from), 0, next.need() - 2);   // two at least are lived
        if (worth > 0) d.putInt("hunt" + (n.tier + 1), worth);
    }

    /** The player accepted the call, on the lineage screen. */
    static void evolve(ServerPlayer p) {
        Now n = now(p);
        look(p, n);
        if (!n.on || n.race.isEmpty() || n.race.equals("fallen") || n.tier >= LineageBook.last(n.race) || !p.isAlive() || !GameplayConfig.isEvolutionEnabled()) return;
        Count c = count(p);
        if (!c.ready) return;
        for (String id : c.used) notes(p, id).putInt("s", USED);
        if (n.tier >= 3) data(p).putInt("beyond", n.tier - 2);
        else {
            PlayerOriginData o = p.getData(OriginAttachments.originData());
            int from = o.getEvolutionTier(), to = from + 1;    // the same steps as NeoOrigins' own acceptEvolution
            o.setEvolutionTier(to);
            o.setDeclinedEvolutionTier(0);
            EssenceEvolutionManager.applyTierPowerChange(p, from, to);
            NeoOriginsNetwork.syncEvolutionToPlayer(p);
            NeoOriginsNetwork.syncToPlayer(p);
            KubeJSEventBridge.fireEvolutionTierChanged(p, from, to);
        }
        var l = p.serverLevel();
        l.sendParticles(ParticleTypes.END_ROD, p.getX(), p.getY() + 1, p.getZ(), 60, 0.4, 0.9, 0.4, 0.12);
        l.sendParticles(ParticleTypes.FLASH, p.getX(), p.getY() + 1, p.getZ(), 1, 0, 0, 0, 0);
        l.playSound(null, p.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1.2f, 0.7f);
        look(p, n);
        sync(p, n);
    }

    // ---- to the screen
    private static void sync(ServerPlayer p, Now n) {
        n.dirty = false;
        CompoundTag t = new CompoundTag(), ms = new CompoundTag();
        t.putString("race", n.race);
        t.putInt("tier", n.tier);
        t.putBoolean("on", n.on);
        if (n.race.equals("fallen")) {
            for (int s = 1; s <= 3; s++) {
                CompoundTag m = new CompoundTag();
                m.putInt("n", n.tier >= s ? FallenHeart.REQUIRED[s - 1] : n.tier == s - 1 ? FallenHeart.marks(p) : 0);
                m.putInt("s", n.tier >= s ? USED : ACTIVE);
                ms.put(s + ".0", m);
            }
            t.putBoolean("early", n.tier < 3 && Tiers.current(p.server) < FallenHeart.GATE[n.tier]);
        } else if (!n.race.isEmpty() && n.on) {
            CompoundTag d = data(p);
            for (int s = 1; s <= LineageBook.last(n.race); s++) for (LineageBook.Memory b : LineageBook.form(n.race, s).memories()) {
                CompoundTag from = d.getCompound(b.id());
                if (from.getInt("n") == 0 && from.getInt("s") == ACTIVE) continue;
                CompoundTag m = new CompoundTag();
                m.putInt("n", from.getInt("n"));
                m.putInt("s", from.getInt("s"));
                ms.put(b.id(), m);
            }
            Count c = count(p);
            t.putInt("have", c.have);
            t.putInt("kinds", c.kinds);
            t.putBoolean("ready", c.ready);
            t.putInt("rite", rite(p));
            t.putInt("hunt", d.getInt("hunt" + (n.tier + 1)));
            String first = ListOrder.first(d);
            LineageBook.Form next = LineageBook.form(n.race, Math.min(LineageBook.last(n.race), n.tier + 1));
            if (first != null) {
                t.putString("first", first);
                t.putInt("wait", Math.max(1, next.dawns() - d.getInt("dawns")));
            }
        }
        t.put("m", ms);
        if (t.equals(n.sent) || !p.connection.hasChannel(LineageNet.Sync.TYPE)) return;
        n.sent = t;
        PacketDistributor.sendToPlayer(p, new LineageNet.Sync(t.copy()));
    }

    // ---- life
    public static void register(IEventBus bus) {
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> NOW.remove(e.getEntity().getUUID()));
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer p) || now(p).race.isEmpty()) return;
            undo(p);                                           // leaving in the middle undoes a whole attempt
        });
        bus.addListener(PlayerEvent.Clone.class, e -> {
            CompoundTag old = e.getOriginal().getPersistentData().getCompound(KEY);
            if (!old.isEmpty()) e.getEntity().getPersistentData().put(KEY, old.copy());
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            int t = e.getServer().getTickCount();
            if (t % 10 != 7) return;
            for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) {
                Now n = now(p);
                if (t % 20 == 7) {
                    look(p, n);
                    if (!n.race.isEmpty() && n.on && !n.race.equals("fallen")) {
                        credit(p, n);
                        dawn(p);
                        if (data(p).contains("riteAgain")) n.dirty = true;   // the wait shortens with each dawn; sync() keeps still if nothing changed
                    }
                    if (n.race.equals("fallen")) n.dirty = true;   // his trials move elsewhere; sync() keeps still if nothing changed
                }
                if (n.dirty || n.sent == null) sync(p, n);
            }
        });
        LineageTrials.register(bus);
    }

    /** For whoever looks after the world: see, live or forget a memory, and bring the dawn of the first in line. */
    public static void commands(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("heartforge").then(Commands.literal("linhagem").requires(s -> s.hasPermission(2))
                .then(Commands.argument("quem", EntityArgument.player())
                        .then(Commands.literal("ver").executes(c -> {
                            ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                            c.getSource().sendSuccess(() -> Component.literal(now(p).race + " " + now(p).tier + " " + data(p)), false);
                            return 1;
                        }))
                        .then(Commands.literal("viver").then(Commands.argument("lembranca", StringArgumentType.greedyString()).executes(c -> {
                            ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                            for (String id : StringArgumentType.getString(c, "lembranca").split(" ")) {
                                if (!id.matches("[1-9]\\.\\d{1,2}") || now(p).race.isEmpty() || LineageBook.memory(now(p).race, id) == null) return 0;
                                set(p, id, Integer.MAX_VALUE);
                            }
                            return 1;
                        })))
                        .then(Commands.literal("amanhecer").executes(c -> {
                            ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                            if (now(p).race.isEmpty() || now(p).race.equals("fallen")) return 0;
                            data(p).putLong("day", day(p) - 1);
                            dawn(p);
                            return 1;
                        }))
                        .then(Commands.literal("rito").executes(c -> {
                            ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                            if (rite(p) < 0) return 0;
                            riteDone(p);
                            return 1;
                        }))
                        .then(Commands.literal("esquecer").executes(c -> {
                            ServerPlayer p = EntityArgument.getPlayer(c, "quem");
                            p.getPersistentData().getCompound(KEY).remove(now(p).race);
                            now(p).dirty = true;
                            c.getSource().sendSuccess(() -> Component.literal("Lembranças esquecidas.").withStyle(ChatFormatting.GRAY), true);
                            return 1;
                        })))));
    }
}
