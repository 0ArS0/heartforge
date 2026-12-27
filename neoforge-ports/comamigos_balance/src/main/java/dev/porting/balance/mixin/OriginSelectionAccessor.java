package dev.porting.balance.mixin;

import com.cyberday1.neoorigins.screen.OriginSelectionPresenter;
import com.cyberday1.neoorigins.screen.OriginSelectionScreen;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** What OriginChoiceScreen needs of the picker it stands in for. */
@Mixin(value = OriginSelectionScreen.class, remap = false)
public interface OriginSelectionAccessor {
    @Accessor("presenter") OriginSelectionPresenter hf$presenter();

    @Accessor("forceReselect") boolean hf$forceReselect();

    @Accessor("scopedLayers") List<ResourceLocation> hf$scopedLayers();
}
