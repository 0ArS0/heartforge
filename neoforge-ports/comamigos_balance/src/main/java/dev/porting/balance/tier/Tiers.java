package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import net.minecraft.ChatFormatting;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.network.chat.TextColor;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Tier names, tags and the "server advanced a tier" broadcast. */
public final class Tiers {
    private Tiers() {}

    public static final String[] ROMAN = {"", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"};
    @SuppressWarnings("unchecked")
    public static final TagKey<Item>[] GEAR = new TagKey[TierData.MAX + 1];

    static {
        for (int t = 2; t <= TierData.MAX; t++) {
            GEAR[t] = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, "tier_" + t));
        }
    }

    /** "Tier III - Cavaleiro" (translated on the client; Portuguese fallback). */
    public static MutableComponent name(int t) {
        String[] pt = {"", "Andarilho", "Aprendiz", "Cavaleiro", "Herói", "Campeão", "Lenda", "Mito", "Divino"};
        return Component.translatableWithFallback("comamigos_balance.tier." + t, "Tier " + ROMAN[t] + " - " + pt[t])
                .withStyle(s -> s.withColor(TextColor.fromRgb(color(t))));
    }

    /** One color per tier, matching its heart: I stone, II green, III steel blue, IV magma, V crimson, VI arcane purple, VII void violet, VIII divine gold. */
    public static int color(int t) {
        return switch (t) {
            case 2 -> 0x7FD65A;
            case 3 -> 0x5B9BFF;
            case 4 -> 0xFF6A1F;
            case 5 -> 0xE0303A;
            case 6 -> 0xB45CFF;
            case 7 -> 0xE07BFF;
            case 8 -> 0xFFD84A;
            default -> 0xBFBFBF;
        };
    }

    /** Re-applies the attribute modifiers of everything a player wears/holds (their amounts depend on the tier). */
    public static void refreshEquipment(ServerPlayer p) {
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            ItemStack s = p.getItemBySlot(slot);
            if (s.isEmpty()) continue;
            s.forEachModifier(slot, (attr, mod) -> {
                AttributeInstance inst = p.getAttribute(attr);
                if (inst == null || inst.getModifier(mod.id()) == null) return;
                inst.removeModifier(mod.id());
                inst.addTransientModifier(mod);
            });
        }
    }

    public static int current(MinecraftServer server) {
        return TierData.get(server).tier();
    }

    /** Sets the tier, announces it to everyone and grants the tier advancements. */
    public static void advance(MinecraftServer server, int newTier, boolean announce) {
        TierData data = TierData.get(server);
        data.setTier(newTier);
        TierSync.sendAll(newTier);
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            refreshEquipment(p);
            grantAdvancements(p, data);
            if (announce) {
                p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 80, 20));
                p.connection.send(new ClientboundSetTitleTextPacket(name(newTier)));
                p.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatableWithFallback(
                        "comamigos_balance.tier.unlocked", "Novos equipamentos, magias e terras liberados").withStyle(ChatFormatting.YELLOW)));
                p.playNotifySound(SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.MASTER, 1f, 1f);
            }
        }
        if (announce) {
            server.getPlayerList().broadcastSystemMessage(Component.translatableWithFallback("comamigos_balance.tier.reached",
                    "O grupo alcançou o %s!", name(newTier)), false);
        }
    }

    public static void victory(MinecraftServer server) {
        TierData data = TierData.get(server);
        if (data.victory()) return;
        data.setVictory(true);
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            grantAdvancements(p, data);
            p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 120, 30));
            p.connection.send(new ClientboundSetTitleTextPacket(Component.translatableWithFallback(
                    "comamigos_balance.victory.title", "VITÓRIA").withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD)));
            p.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatableWithFallback(
                    "comamigos_balance.victory.subtitle", "A Forja se calou. A jornada está completa!").withStyle(ChatFormatting.GOLD)));
            p.playNotifySound(SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.MASTER, 1f, 0.8f);
        }
        server.getPlayerList().broadcastSystemMessage(Component.translatableWithFallback("comamigos_balance.victory.chat",
                "A Forja de Corações se calou. O grupo chegou ao fim da jornada.").withStyle(ChatFormatting.LIGHT_PURPLE), false);
    }

    /**
     * Makes the tier advancements match the server: grants tier/tier_N for every reached tier (and victory), and
     * revokes the ones above it (after a reset). Used by FTB Quests too.
     */
    public static void grantAdvancements(ServerPlayer p, TierData data) {
        MinecraftServer server = p.server;
        for (int t = 1; t <= TierData.MAX; t++) {
            if (t <= data.tier()) award(server, p, "tier/tier_" + t);
            else revoke(server, p, "tier/tier_" + t);
        }
        if (data.victory()) award(server, p, "tier/victory");
        else revoke(server, p, "tier/victory");
    }

    private static void revoke(MinecraftServer server, ServerPlayer p, String path) {
        AdvancementHolder h = server.getAdvancements().get(ResourceLocation.fromNamespaceAndPath(dev.porting.balance.ComamigosBalance.MOD_ID, path));
        if (h == null) return;
        var progress = p.getAdvancements().getOrStartProgress(h);
        var done = new java.util.ArrayList<String>();
        progress.getCompletedCriteria().forEach(done::add);
        for (String c : done) p.getAdvancements().revoke(h, c);
    }

    /** Back to tier I: victory cleared, advancements revoked, curses of online players removed. */
    public static void reset(MinecraftServer server) {
        SkillPoints.reset(server);
        TierData data = TierData.get(server);
        data.setTier(TierData.MIN);
        data.setVictory(false);
        TierSync.sendAll(TierData.MIN);
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            Curses.cure(p, 7);
            refreshEquipment(p);
            grantAdvancements(p, data);
            p.connection.send(new ClientboundSetTitlesAnimationPacket(10, 60, 20));
            p.connection.send(new ClientboundSetTitleTextPacket(Component.translatableWithFallback(
                    "comamigos_balance.reset.title", "Recomeço").withStyle(ChatFormatting.GRAY)));
            p.connection.send(new ClientboundSetSubtitleTextPacket(name(TierData.MIN)));
        }
        server.getPlayerList().broadcastSystemMessage(Component.translatableWithFallback("comamigos_balance.reset.chat",
                "A progressão foi reiniciada: o grupo voltou ao %s.", name(TierData.MIN)).withStyle(ChatFormatting.GRAY), false);
    }

    private static void award(MinecraftServer server, ServerPlayer p, String path) {
        AdvancementHolder h = server.getAdvancements().get(ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, path));
        if (h == null) return;
        var progress = p.getAdvancements().getOrStartProgress(h);
        if (progress.isDone()) return;
        for (String c : progress.getRemainingCriteria()) p.getAdvancements().award(h, c);
    }
}
