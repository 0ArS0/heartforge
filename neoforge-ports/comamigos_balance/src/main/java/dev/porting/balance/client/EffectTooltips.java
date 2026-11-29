package dev.porting.balance.client;

import dev.porting.balance.ComamigosBalance;
import dev.porting.balance.tier.Curses;
import dev.porting.balance.tier.Tiers;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.GatherEffectScreenTooltipsEvent;

/** Client only: hovering a Heartforge effect in the inventory shows what it does (and, for curses, which elixir cures it). */
public final class EffectTooltips {
    private EffectTooltips() {}

    private static final int WRAP = 40;

    public static void register(IEventBus bus) {
        bus.addListener(GatherEffectScreenTooltipsEvent.class, e -> {
            ResourceLocation id = BuiltInRegistries.MOB_EFFECT.getKey(e.getEffectInstance().getEffect().value());
            if (id == null || !id.getNamespace().equals(ComamigosBalance.MOD_ID)) return;
            String key = "effect." + id.getNamespace() + "." + id.getPath() + ".description";
            if (I18n.exists(key)) {
                for (String line : wrap(I18n.get(key))) e.getTooltip().add(Component.literal(line).withStyle(ChatFormatting.GRAY));
            }
            for (var en : Curses.BY_TIER.entrySet()) {
                if (en.getValue().is(e.getEffectInstance().getEffect())) {
                    int elixir = en.getKey() - 1;
                    e.getTooltip().add(Component.translatableWithFallback("comamigos_balance.curse.cure",
                            "Cura: Elixir Purificador %s (Suporte de Poções)", Tiers.ROMAN[elixir]).withStyle(ChatFormatting.AQUA));
                    e.getTooltip().add(Component.literal("Preparo: ").append(dev.porting.balance.tier.ElixirBrewing.recipeText(elixir)).withStyle(ChatFormatting.GRAY));
                }
            }
        });
    }

    private static List<String> wrap(String text) {
        List<String> out = new ArrayList<>();
        StringBuilder line = new StringBuilder();
        for (String word : text.split(" ")) {
            if (line.length() > 0 && line.length() + 1 + word.length() > WRAP) {
                out.add(line.toString());
                line.setLength(0);
            }
            if (line.length() > 0) line.append(' ');
            line.append(word);
        }
        if (line.length() > 0) out.add(line.toString());
        return out;
    }
}
