package dev.porting.balance.tier;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.mojang.brigadier.CommandDispatcher;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.puffish.skillsmod.api.SkillsAPI;
import net.puffish.skillsmod.api.reward.Reward;
import net.puffish.skillsmod.api.reward.RewardDisposeContext;
import net.puffish.skillsmod.api.reward.RewardUpdateContext;
import net.puffish.skillsmod.api.util.Problem;
import net.puffish.skillsmod.api.util.Result;

/**
 * Talents scaled by class (only loaded when Pufferfish's Skills is installed).
 * Reward type {@code comamigos_balance:talento}: one attribute modifier whose value is the base value times the
 * player's affinity with the talent's school(s) - class affinity (TalentAffinity) + background bonus. Recomputed when
 * the class/background changes or the player respawns. {@code /afinidade} shows the player's numbers.
 */
public final class TalentCompat {
    private TalentCompat() {}

    private static final Map<UUID, String> LAST_SIGNATURE = new HashMap<>();
    private static int ticks;

    public static void register(IEventBus bus) {
        SkillsAPI.registerReward(ResourceLocation.fromNamespaceAndPath("comamigos_balance", "talento"), ctx ->
                ctx.getData().andThen(TalentCompat::parse));
        bus.addListener(PlayerEvent.PlayerRespawnEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) refresh(sp);
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> LAST_SIGNATURE.remove(e.getEntity().getUUID()));
        bus.addListener(ServerTickEvent.Post.class, e -> {
            if (++ticks % 40 != 0) return;
            for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                String sig = signature(sp);
                String old = LAST_SIGNATURE.put(sp.getUUID(), sig);
                if (old != null && !old.equals(sig)) refresh(sp);   // class or background changed
            }
        });
        bus.addListener(RegisterCommandsEvent.class, e -> registerCommand(e.getDispatcher()));
    }

    private static void refresh(ServerPlayer sp) {
        SkillsAPI.updateRewards(sp, TalentReward.class);
    }

    // ---------- affinity ----------
    private static String classOf(ServerPlayer sp) {
        if (!ModList.get().isLoaded("neoorigins")) return null;
        for (ResourceLocation id : OriginsCompat.origins(sp)) {
            if (id != null && TalentAffinity.CLASSES.containsKey(id.toString())) return id.toString();
        }
        return null;
    }

    private static String backgroundOf(ServerPlayer sp) {
        if (!ModList.get().isLoaded("neoorigins")) return null;
        for (ResourceLocation id : OriginsCompat.origins(sp)) {
            if (id != null && TalentAffinity.BACKGROUNDS.containsKey(id.toString())) return id.toString();
        }
        return null;
    }

    private static String signature(ServerPlayer sp) {
        return classOf(sp) + "|" + backgroundOf(sp);
    }

    /** Affinity with one school, 0..MAX. */
    public static float affinity(ServerPlayer sp, int school) {
        String cls = classOf(sp), bg = backgroundOf(sp);
        float a = cls == null ? TalentAffinity.NEUTRAL : TalentAffinity.CLASSES.get(cls)[school];
        if (Signatures.isHuman(sp)) a = Math.max(a, 0.6f);   // Versatilidade Humana: off-focus talents still work at 60%
        if (bg != null && TalentAffinity.BACKGROUNDS.get(bg) == school) a += TalentAffinity.BACKGROUND_BONUS;
        return Math.min(TalentAffinity.MAX, a);
    }

    /** Average affinity over the talent's schools (1.0 for neutral talents such as the root). */
    static float affinity(ServerPlayer sp, int[] schools) {
        if (schools.length == 0) return 1f;
        float sum = 0;
        for (int s : schools) sum += affinity(sp, s);
        return sum / schools.length;
    }

    private static int lowestSchool(ServerPlayer sp, int[] schools) {
        int best = schools[0];
        for (int s : schools) if (affinity(sp, s) < affinity(sp, best)) best = s;
        return best;
    }

    // ---------- reward ----------
    private static Result<Reward, Problem> parse(net.puffish.skillsmod.api.json.JsonElement el) {
        try {
            JsonObject o = el.getJson().getAsJsonObject();
            ResourceLocation id = ResourceLocation.fromNamespaceAndPath("comamigos_balance", "talent/" + o.get("id").getAsString());
            ResourceLocation attrId = ResourceLocation.parse(o.get("attribute").getAsString());
            var attr = BuiltInRegistries.ATTRIBUTE.getHolder(attrId);
            if (attr.isEmpty()) return Result.success(new TalentReward(id, null, null, 0, new int[0], "", false));   // mod missing: inert
            AttributeModifier.Operation op = switch (o.get("operation").getAsString()) {
                case "multiply_base", "add_multiplied_base" -> AttributeModifier.Operation.ADD_MULTIPLIED_BASE;
                case "multiply_total", "add_multiplied_total" -> AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL;
                default -> AttributeModifier.Operation.ADD_VALUE;
            };
            JsonArray arr = o.has("schools") ? o.getAsJsonArray("schools") : new JsonArray();
            int[] schools = new int[arr.size()];
            for (int i = 0; i < arr.size(); i++) {
                schools[i] = java.util.Arrays.asList(TalentAffinity.SCHOOLS).indexOf(arr.get(i).getAsString());
                if (schools[i] < 0) return Result.failure(Problem.message("Unknown talent school " + arr.get(i)));
            }
            String title = o.has("title") ? o.get("title").getAsString() : "";
            boolean notify = o.has("notify") && o.get("notify").getAsBoolean();
            return Result.success(new TalentReward(id, attr.get(), op, o.get("value").getAsDouble(), schools, title, notify));
        } catch (RuntimeException ex) {
            return Result.failure(Problem.message("Bad comamigos_balance:talento reward: " + ex));
        }
    }

    static final class TalentReward implements Reward {
        private final ResourceLocation id;
        private final Holder<Attribute> attribute;
        private final AttributeModifier.Operation op;
        private final double value;
        private final int[] schools;
        private final String title;
        private final boolean notify;

        TalentReward(ResourceLocation id, Holder<Attribute> attribute, AttributeModifier.Operation op, double value,
                     int[] schools, String title, boolean notify) {
            this.id = id;
            this.attribute = attribute;
            this.op = op;
            this.value = value;
            this.schools = schools;
            this.title = title;
            this.notify = notify;
        }

        @Override
        public void update(RewardUpdateContext ctx) {
            if (attribute == null) return;
            ServerPlayer sp = ctx.getPlayer();
            AttributeInstance inst = sp.getAttribute(attribute);
            if (inst == null) return;
            inst.removeModifier(id);
            int count = ctx.getCount();
            if (count > 0) {
                float a = affinity(sp, schools);
                inst.addTransientModifier(new AttributeModifier(id, value * count * a, op));
                if (ctx.isAction() && notify) announce(sp, a);
            }
            if (sp.getHealth() > sp.getMaxHealth()) sp.setHealth(sp.getMaxHealth());
        }

        private void announce(ServerPlayer sp, float a) {
            String pct = String.valueOf(Math.round(a * 100));
            Component msg;
            String cls = classOf(sp);
            if (schools.length > 0 && a < 0.7f && cls != null) {
                int s = lowestSchool(sp, schools);
                msg = Component.translatable("comamigos_balance.talent.offfocus", title, pct, TalentAffinity.SCHOOL_PT[s], className(cls))
                        .withStyle(ChatFormatting.RED);
            } else {
                msg = Component.translatable("comamigos_balance.talent.learned", title, pct)
                        .withStyle(a >= 1.1f ? ChatFormatting.GOLD : ChatFormatting.YELLOW);
            }
            sp.displayClientMessage(msg, true);
        }

        @Override
        public void dispose(RewardDisposeContext ctx) {
            if (attribute == null) return;
            for (ServerPlayer sp : ctx.getServer().getPlayerList().getPlayers()) {
                AttributeInstance inst = sp.getAttribute(attribute);
                if (inst != null) inst.removeModifier(id);
            }
        }
    }

    // ---------- /afinidade ----------
    private static Component className(String cls) {
        ResourceLocation id = ResourceLocation.parse(cls);
        return Component.translatable("origins." + id.getNamespace() + "." + id.getPath() + ".name");
    }

    private static void registerCommand(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("afinidade").executes(c -> {
            ServerPlayer sp = c.getSource().getPlayerOrException();
            String cls = classOf(sp), bg = backgroundOf(sp);
            Component name = cls == null ? Component.translatable("comamigos_balance.affinity.noclass") : className(cls);
            sp.sendSystemMessage(Component.translatable("comamigos_balance.affinity.header", name).withStyle(ChatFormatting.GOLD));
            for (int s = 0; s < TalentAffinity.SCHOOLS.length; s++) {
                float a = affinity(sp, s);
                ChatFormatting f = a >= 1.1f ? ChatFormatting.GREEN : a >= 0.9f ? ChatFormatting.WHITE : a >= 0.6f ? ChatFormatting.GRAY : ChatFormatting.RED;
                sp.sendSystemMessage(Component.translatable("comamigos_balance.affinity.line", TalentAffinity.SCHOOL_PT[s],
                        String.format(Locale.ROOT, "%d", Math.round(a * 100))).withStyle(f));
            }
            if (bg != null) {
                ResourceLocation b = ResourceLocation.parse(bg);
                sp.sendSystemMessage(Component.translatable("comamigos_balance.affinity.background",
                        Component.translatable("origin." + b.getNamespace() + "." + b.getPath() + ".name"),
                        Math.round(TalentAffinity.BACKGROUND_BONUS * 100), TalentAffinity.SCHOOL_PT[TalentAffinity.BACKGROUNDS.get(bg)])
                        .withStyle(ChatFormatting.AQUA));
            }
            sp.sendSystemMessage(Component.translatable("comamigos_balance.affinity.legend").withStyle(ChatFormatting.DARK_GRAY));
            return 1;
        }));
    }
}
