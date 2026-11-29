package dev.porting.balance.client;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.server.packs.repository.PackRepository;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * The race looks live in the resource pack "Heartforge Racas.zip" (EMF variants of the Fresh Animations player
 * model). The pack updater never touches anyone's options.txt, so this turns the pack on ONCE per game install,
 * right above FA+Player / FA+Player Expressions, then remembers it did (config/heartforge_racas.enabled): turning it
 * off afterwards is respected.
 */
public final class RacePackClient {
    private RacePackClient() {}

    static final String PACK = "file/Heartforge Racas.zip";
    // kept in the game folder root: config/ is synced by the pack updater, so a marker there would reach everyone
    static final Path DONE = FMLPaths.GAMEDIR.get().resolve(".heartforge_racas_on");
    private static boolean checked;

    public static void register(IEventBus bus) {
        // any screen: some packs replace the title screen, so wait only until loading is over
        bus.addListener(ClientTickEvent.Post.class, e -> {
            if (checked || Minecraft.getInstance().getOverlay() != null || Minecraft.getInstance().screen == null) return;
            checked = true;
            try {
                if (Files.exists(DONE)) return;
                Minecraft mc = Minecraft.getInstance();
                PackRepository repo = mc.getResourcePackRepository();
                repo.reload();
                if (repo.getPack(PACK) == null) return;            // pack not installed (yet): try again next launch
                List<String> sel = new ArrayList<>(repo.getSelectedIds());
                if (!sel.contains(PACK)) {
                    int at = sel.size();
                    for (int i = 0; i < sel.size(); i++)
                        if (sel.get(i).contains("FA+Player")) at = i + 1;
                    sel.add(Math.min(at, sel.size()), PACK);
                    repo.setSelected(sel);
                    mc.options.updateResourcePacks(repo);           // saves options.txt and reloads resources
                }
                Files.writeString(DONE, "on\n");
            } catch (Exception ignored) {
            }
        });
    }
}
