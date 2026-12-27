package dev.porting.balance.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.neoforged.neoforge.common.Tags;

/**
 * How far one sees, without a shader, in a land that came from another mod. Atmospherics only knows the sixty lands of
 * the plain game (config/ambientfog/biome_fog.json) and closes the fog at 150 blocks, 120 at night, in all the others:
 * most of this world. Underground and in the other dimensions its own values stay.
 */
public final class FarFog {
    private FarFog() {}

    /** End of the fog by day and by night; null leaves the land as Atmospherics has it. */
    public static float[] ends(String id) {
        ResourceLocation land = id == null ? null : ResourceLocation.tryParse(id);
        ClientLevel level = Minecraft.getInstance().level;
        if (land == null || level == null || land.getNamespace().equals("minecraft") || level.dimension() != Level.OVERWORLD) return null;
        Holder<Biome> biome = level.registryAccess().registryOrThrow(Registries.BIOME).getHolder(ResourceKey.create(Registries.BIOME, land)).orElse(null);
        if (biome == null) return null;
        String path = land.getPath();
        if (biome.is(Tags.Biomes.IS_CAVE) || biome.is(Tags.Biomes.IS_UNDERGROUND) || path.contains("cave") || path.contains("underground")
                || path.equals("glimmering_weald")) return null;
        boolean thick = biome.is(Tags.Biomes.IS_SWAMP) || biome.is(Tags.Biomes.IS_SPOOKY) || path.equals("vampire_forest") || path.equals("umbral_wasteland");
        return thick ? new float[] {1000f, 800f} : new float[] {2400f, 1500f};   // the same as dark forest and forest in the pack's file
    }
}
