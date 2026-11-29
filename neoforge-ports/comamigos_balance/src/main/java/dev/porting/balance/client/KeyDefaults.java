package dev.porting.balance.client;

import com.mojang.blaze3d.platform.InputConstants;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.Map;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.settings.KeyModifier;
import org.slf4j.LoggerFactory;

/**
 * The pack's default controls: config/heartforge/teclas.txt holds options.txt "key_" lines (shipped by the pack).
 * Applied once per version of that file (its hash goes to config/heartforge/teclas_aplicadas.txt), on the first
 * client tick, so a player who later changes a key keeps the change until the pack ships new defaults.
 * Keys of mods the player doesn't have are skipped.
 */
public final class KeyDefaults {
    private KeyDefaults() {}

    private static boolean checked;

    public static void register(IEventBus bus) {
        bus.addListener(ClientTickEvent.Post.class, e -> {
            if (checked) return;
            checked = true;
            try {
                apply();
            } catch (Exception ex) {
                LoggerFactory.getLogger("comamigos_balance").warn("default keys not applied: {}", ex.toString());
            }
        });
    }

    private static void apply() throws Exception {
        Path dir = FMLPaths.CONFIGDIR.get().resolve("heartforge");
        Path src = dir.resolve("teclas.txt"), mark = dir.resolve("teclas_aplicadas.txt");
        if (!Files.exists(src)) return;
        byte[] bytes = Files.readAllBytes(src);
        String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-1").digest(bytes));
        if (Files.exists(mark) && Files.readString(mark).trim().equals(hash)) return;
        Map<String, String[]> want = new HashMap<>();
        for (String line : new String(bytes, StandardCharsets.UTF_8).split("\\R")) {
            if (!line.startsWith("key_")) continue;
            String[] p = line.substring(4).split(":");
            if (p.length >= 2) want.put(p[0], p);
        }
        Minecraft mc = Minecraft.getInstance();
        int n = 0;
        for (KeyMapping km : mc.options.keyMappings) {
            String[] p = want.get(km.getName());
            if (p == null) continue;
            KeyModifier mod = p.length >= 3 ? KeyModifier.valueFromString(p[2]) : KeyModifier.NONE;
            km.setKeyModifierAndCode(mod, InputConstants.getKey(p[1]));
            n++;
        }
        KeyMapping.resetMapping();
        mc.options.save();
        Files.writeString(mark, hash);
        LoggerFactory.getLogger("comamigos_balance").info("Heartforge: applied {} default keys", n);
    }
}
