package dev.porting.balance.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import dev.porting.balance.tier.CannonSkips;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.ChatFormatting;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The cannon's own list of materials to leave aside; see {@link CannonSkips}. */
@Pseudo
@Mixin(targets = "com.simibubi.create.content.schematics.cannon.SchematicannonBlockEntity", remap = false)
public abstract class CannonSkipMixin implements CannonSkips {
    @Shadow public ItemStack missingItem;
    @Shadow public boolean sendUpdate;

    @Unique private final Set<Item> hf$skips = new LinkedHashSet<>();

    /** Everything the block the cannon is aiming at asks for. */
    @Unique
    private boolean hf$currentIsSkipped() {
        if (hf$skips.isEmpty()) return false;
        try {
            Object printer = getClass().getField("printer").get(this);
            Object req = printer.getClass().getMethod("getCurrentRequirement").invoke(printer);
            for (Object r : (List<?>) req.getClass().getMethod("getRequiredItems").invoke(req)) {
                ItemStack st = (ItemStack) r.getClass().getField("stack").get(r);
                if (hf$skips.contains(st.getItem())) return true;
            }
        } catch (ReflectiveOperationException | ClassCastException e) {
            return false;
        }
        return false;
    }

    /** Where the cannon, short of a material, asks whether it was told to pass over what is missing. */
    @ModifyExpressionValue(method = "tickPrinter", at = @At(value = "FIELD",
            target = "Lcom/simibubi/create/content/schematics/cannon/SchematicannonBlockEntity;skipMissing:Z"), require = 1)
    private boolean hf$skipListed(boolean skipAll) {
        return skipAll || hf$currentIsSkipped();
    }

    @Override
    public boolean hf$touch(ServerPlayer player) {
        if (missingItem != null && !missingItem.isEmpty()) {
            if (!hf$skips.add(missingItem.getItem())) return false;
            player.displayClientMessage(Component.translatableWithFallback("comamigos_balance.cannon.skip",
                    "O canhão deixará de lado: %s.", missingItem.getHoverName()).withStyle(ChatFormatting.GOLD), true);
        } else if (!hf$skips.isEmpty()) {
            hf$skips.clear();
            player.displayClientMessage(Component.translatableWithFallback("comamigos_balance.cannon.skip_clear",
                    "O canhão volta a pedir tudo o que o plano exige.").withStyle(ChatFormatting.GOLD), true);
        } else {
            player.displayClientMessage(Component.translatableWithFallback("comamigos_balance.cannon.skip_none",
                    "O canhão não está à espera de nada para deixar de lado.").withStyle(ChatFormatting.GRAY), true);
            return false;
        }
        sendUpdate = true;
        return true;
    }

    @Inject(method = "write", at = @At("TAIL"), require = 1)
    private void hf$save(CompoundTag tag, HolderLookup.Provider reg, boolean clientPacket, CallbackInfo ci) {
        if (hf$skips.isEmpty()) return;
        ListTag l = new ListTag();
        for (Item i : hf$skips) l.add(StringTag.valueOf(BuiltInRegistries.ITEM.getKey(i).toString()));
        tag.put("HfSkips", l);
    }

    @Inject(method = "read", at = @At("TAIL"), require = 1)
    private void hf$load(CompoundTag tag, HolderLookup.Provider reg, boolean clientPacket, CallbackInfo ci) {
        hf$skips.clear();
        for (Tag t : tag.getList("HfSkips", Tag.TAG_STRING)) {
            ResourceLocation id = ResourceLocation.tryParse(t.getAsString());
            Item i = id == null ? Items.AIR : BuiltInRegistries.ITEM.get(id);
            if (i != Items.AIR) hf$skips.add(i);
        }
    }
}
