package dev.porting.balance.client;

import com.cyberday1.neoorigins.client.ClientEvolutionConfig;
import com.cyberday1.neoorigins.screen.model.OriginDetailViewModel;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/** The powers of a lineage for LineageScreen, sorted as in the restyled detail panel. Only touched with NeoOrigins installed. */
final class LineageGifts {
    private LineageGifts() {}

    record Gift(String kind, int colour, String name, String text, String key, Item icon) {}

    private static final String[] ORIGINS = {"neoorigins:draconic", "origins_fantasy:fiend", "comamigos_balance:ent", "origins_fantasy:elf", "comamigos_balance:fallen_heart"};

    /** What was hunted and what the stage asks for, or null when evolution is off. */
    static int[] hunt(int stage) {
        if (!ClientEvolutionConfig.isEnabled()) return null;
        return new int[]{ClientEvolutionConfig.getCurrentKills(), Math.max(1, ClientEvolutionConfig.killsForTier(stage))};
    }

    /** Place in the book of lineages of an origin, or -1. */
    static int lineage(ResourceLocation origin) { return origin == null ? -1 : List.of(ORIGINS).indexOf(origin.toString()); }

    static List<Gift> of(int race) { return of(ORIGINS[race]); }

    static List<Gift> of(String origin) {
        try {
            List<OriginPanelStyle.Entry> all = new ArrayList<>(OriginPanelStyle.entries(OriginDetailViewModel.compute(ResourceLocation.parse(origin), true)));
            if (origin.equals(ORIGINS[0])) {                                                               // ours, outside what NeoOrigins knows
                all.add(new OriginPanelStyle.Entry(OriginPanelStyle.Kind.ACTIVE, "Rugido dracônico", "Até oito inimigos à vista, a 16 passos, esquecem a presa e fogem por três segundos. Não fere. Gasta 15 do fôlego e volta em 60 s.", DragonBreathClient.roarKey(), Items.DRAGON_HEAD));
                all.add(new OriginPanelStyle.Entry(OriginPanelStyle.Kind.ACTIVE, "Envolver-se em fogo", "O mesmo fogo do sopro, voltado contra si. Enquanto você sustenta, gasta o Fogo Interior e as chamas envolvem o corpo: assam o que estiver na mão, três porções a cada meio segundo, ou temperam uma peça do covil. Tudo a três passos também pega fogo. Dentro de casa, é incêndio.", DragonBreathClient.heatKey(), Items.CAMPFIRE));
            }
            all.sort(Comparator.comparing(OriginPanelStyle.Entry::kind));
            return all.stream().map(e -> new Gift(e.kind().title, e.kind().color(true) & 0xFFFFFF, e.name(), e.desc(), e.key(), e.icon())).toList();
        } catch (RuntimeException | LinkageError ex) {
            com.mojang.logging.LogUtils.getLogger().warn("Lineage gifts unreadable: {}", ex.toString());
            return List.of();
        }
    }
}
