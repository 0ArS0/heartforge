package dev.porting.balance.client;

import com.cyberday1.neoorigins.client.ClientEvolutionConfig;
import com.cyberday1.neoorigins.screen.model.OriginDetailViewModel;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;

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

    static List<Gift> of(int race) {
        try {
            List<OriginPanelStyle.Entry> all = new ArrayList<>(OriginPanelStyle.entries(OriginDetailViewModel.compute(ResourceLocation.parse(ORIGINS[race]), true)));
            all.sort(Comparator.comparing(OriginPanelStyle.Entry::kind));
            return all.stream().map(e -> new Gift(e.kind().title, e.kind().color(true) & 0xFFFFFF, e.name(), e.desc(), e.key(), e.icon())).toList();
        } catch (RuntimeException | LinkageError ex) {
            com.mojang.logging.LogUtils.getLogger().warn("Lineage gifts unreadable: {}", ex.toString());
            return List.of();
        }
    }
}
