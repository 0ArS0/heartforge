package dev.porting.balance.tier;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.porting.balance.ComamigosBalance;
import java.io.Reader;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * "Pressentimento": on a key press the server tells the player how dangerous the world is right there - the group's
 * tier, the region's difficulty (zones of the dungeon difficulty config: wilds, dungeons, boss lairs...) and how much the
 * creatures are reinforced by it and by the number of adventurers in the world. The client shows it for a few seconds.
 */
public final class Omen {
    private Omen() {}

    public record Ask() implements CustomPacketPayload {
        public static final Type<Ask> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "omen_ask"));
        public static final StreamCodec<FriendlyByteBuf, Ask> CODEC = StreamCodec.unit(new Ask());

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** zone: difficulty type name ("" = calm lands); percentages as whole numbers. */
    public record Info(int tier, String zone, int zoneLevel, int zoneHp, int zoneDmg, int zoneArmor, int players, int partyHp, int partyDmg)
            implements CustomPacketPayload {
        public static final Type<Info> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "omen_info"));
        public static final StreamCodec<FriendlyByteBuf, Info> CODEC = StreamCodec.of((buf, v) -> {
            buf.writeVarInt(v.tier);
            buf.writeUtf(v.zone);
            buf.writeVarInt(v.zoneLevel);
            buf.writeVarInt(v.zoneHp);
            buf.writeVarInt(v.zoneDmg);
            buf.writeVarInt(v.zoneArmor);
            buf.writeVarInt(v.players);
            buf.writeVarInt(v.partyHp);
            buf.writeVarInt(v.partyDmg);
        }, buf -> new Info(buf.readVarInt(), buf.readUtf(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(),
                buf.readVarInt(), buf.readVarInt(), buf.readVarInt()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** Client side: the last answer and when it arrived (read by OmenClient). */
    public static volatile Info last;
    public static volatile long lastAt;

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> {
            var r = e.registrar("1");
            r.playToServer(Ask.TYPE, Ask.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                if (ctx.player() instanceof ServerPlayer sp) PacketDistributor.sendToPlayer(sp, read(sp));
            }));
            r.playToClient(Info.TYPE, Info.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                last = p;
                lastAt = System.currentTimeMillis();
            }));
        });
    }

    // ------------------------------------------------------------------ server
    /** Startup self-check (one log line): proves the region lookup works with the installed difficulty mod. */
    public static void register(IEventBus bus) {
        bus.addListener(net.neoforged.neoforge.event.server.ServerStartedEvent.class, e -> {
            ServerLevel ow = e.getServer().overworld();
            try {
                Object[] z = zone(ow, ow.getSharedSpawnPos());
                Scaling sc = scaling();
                ServerLevel nether = e.getServer().getLevel(net.minecraft.world.level.Level.NETHER);
                Object[] n = nether == null ? null : zone(nether, new BlockPos(0, 64, 0));
                org.slf4j.LoggerFactory.getLogger("Heartforge").info("Pressentimento: spawn region = {} level {}; nether = {} level {}; types {}; party +{} hp/player",
                        z == null ? "-" : z[0], z == null ? 0 : z[1], n == null ? "-" : n[0], n == null ? 0 : n[1], sc.types.keySet(), sc.partyHp);
            } catch (Throwable t) {
                org.slf4j.LoggerFactory.getLogger("Heartforge").warn("Pressentimento: region lookup failed", t);
            }
        });
    }

    static Info read(ServerPlayer sp) {
        ServerLevel l = sp.serverLevel();
        int tier = TierData.get(sp.server).tier();
        String zone = "";
        int level = 0;
        try {
            Object[] d = zone(l, sp.blockPosition());
            if (d != null) {
                zone = (String) d[0];
                level = (Integer) d[1];
            }
        } catch (Throwable ignored) {
            // the difficulty mod changed or is missing: only the tier is shown
        }
        Scaling sc = scaling();
        float[] z = sc.types.getOrDefault(zone, new float[3]);
        int players = sp.server.getPlayerList().getPlayerCount();
        int partyLevel = sc.partyOn ? Math.max(0, Math.min(players, sc.partyCap) - 1) : 0;
        return new Info(tier, zone, level, Math.round(z[0] * level * 100), Math.round(z[1] * level * 100), Math.round(z[2] * level),
                players, Math.round(sc.partyHp * partyLevel * 100), Math.round(sc.partyDmg * partyLevel * 100));
    }

    private static Method create, getDifficulty, level, type;

    /** {type name, level} of the region at pos, through the difficulty mod (reflection: no compile-time dependency). */
    private static Object[] zone(ServerLevel l, BlockPos pos) throws Exception {
        if (!ModList.get().isLoaded("dungeon_difficulty")) return null;
        if (create == null) {
            Class<?> ld = Class.forName("net.dungeon_difficulty.logic.PatternMatching$LocationData");
            Class<?> pm = Class.forName("net.dungeon_difficulty.logic.PatternMatching");
            Class<?> diff = Class.forName("net.dungeon_difficulty.logic.Difficulty");
            create = ld.getMethod("create", ServerLevel.class, BlockPos.class);
            getDifficulty = pm.getMethod("getDifficulty", ld, ServerLevel.class);
            level = diff.getMethod("level");
            type = diff.getMethod("type");
        }
        Object loc = create.invoke(null, l, pos);
        Object d = getDifficulty.invoke(null, loc, l);
        if (d == null) return null;
        Object t = type.invoke(d);
        int lv = (Integer) level.invoke(d);
        if (t == null || lv <= 0) return new Object[] {"", 0};
        String name = (String) t.getClass().getField("name").get(t);
        return new Object[] {name == null ? "" : name, lv};
    }

    /** Per-level reinforcement of each difficulty type (health %, damage %, armour), read from the difficulty config. */
    private static final class Scaling {
        final Map<String, float[]> types = new HashMap<>();
        boolean partyOn;
        int partyCap = 10;
        float partyHp, partyDmg;
    }

    private static Scaling cache;
    private static long cacheAt;

    private static Scaling scaling() {
        if (cache != null && System.currentTimeMillis() - cacheAt < 60_000) return cache;
        Scaling sc = new Scaling();
        Path p = FMLPaths.CONFIGDIR.get().resolve("dungeon_difficulty").resolve("difficulty_v2.json");
        try (Reader r = Files.newBufferedReader(p)) {
            JsonObject root = JsonParser.parseReader(r).getAsJsonObject();
            Map<String, JsonObject> byName = new HashMap<>();
            for (JsonElement el : root.getAsJsonArray("difficulty_types")) {
                JsonObject o = el.getAsJsonObject();
                byName.put(o.get("name").getAsString(), o);
            }
            for (String name : byName.keySet()) {
                float[] acc = new float[3];
                String cur = name;
                for (int guard = 0; cur != null && guard < 8; guard++) {   // a type inherits its parent's reinforcement
                    JsonObject o = byName.get(cur);
                    if (o == null) break;
                    add(acc, o.getAsJsonArray("entities"));
                    cur = o.has("parent") && !o.get("parent").isJsonNull() ? o.get("parent").getAsString() : null;
                }
                sc.types.put(name, acc);
            }
            JsonObject pp = root.getAsJsonObject("per_player_difficulty");
            if (pp != null) {
                sc.partyOn = pp.get("enabled").getAsBoolean();
                sc.partyCap = pp.has("cap") ? pp.get("cap").getAsInt() : 10;
                float[] acc = new float[3];
                add(acc, pp.getAsJsonArray("entities"));
                sc.partyHp = acc[0];
                sc.partyDmg = acc[1];
            }
        } catch (Exception ignored) {
            // no config: nothing to report beyond the region's name
        }
        cache = sc;
        cacheAt = System.currentTimeMillis();
        return sc;
    }

    private static void add(float[] acc, JsonArray entities) {
        if (entities == null) return;
        for (JsonElement el : entities) {
            JsonObject e = el.getAsJsonObject();
            JsonObject m = e.getAsJsonObject("entity_matches");
            String att = m != null && m.has("attitude") ? m.get("attitude").getAsString() : "ANY";
            if (!att.equals("ANY") && !att.equals("HOSTILE")) continue;
            for (JsonElement ae : e.getAsJsonArray("attributes")) {
                JsonObject a = ae.getAsJsonObject();
                String id = a.get("attribute").getAsString();
                float v = a.get("value").getAsFloat();
                String op = a.get("operation").getAsString();
                if (id.endsWith("max_health") && op.startsWith("MULTIPLY")) acc[0] += v;
                else if (id.endsWith("attack_damage") && op.startsWith("MULTIPLY")) acc[1] += v;
                else if (id.endsWith("armor") && op.equals("ADDITION")) acc[2] += v;
            }
        }
    }
}
