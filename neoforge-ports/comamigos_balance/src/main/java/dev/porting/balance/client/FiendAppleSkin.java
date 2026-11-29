package dev.porting.balance.client;

import dev.porting.balance.tier.FiendFlesh;
import dev.porting.balance.tier.FiendSync;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.world.food.FoodProperties;
import net.neoforged.bus.api.IEventBus;
import squeek.appleskin.api.event.FoodValuesEvent;

/**
 * AppleSkin (food tooltip and HUD preview) shows what the Demônio really gets (FiendFlesh): dead flesh as a steak (or
 * a cooked fish), with no harmful side effect, so no "rotten" green drumsticks; any other meat with only 25% of its
 * saturation. Only for the local player, told by FiendSync. Only loaded when AppleSkin is present.
 */
public final class FiendAppleSkin {
    private FiendAppleSkin() {}

    public static void register(IEventBus bus) {
        bus.addListener(FoodValuesEvent.class, e -> {
            if (e.player == null || e.player != Minecraft.getInstance().player || !FiendSync.clientHas(FiendSync.DEVOURER)) return;
            FoodProperties base = e.modifiedFoodProperties != null ? e.modifiedFoodProperties : e.defaultFoodProperties;
            if (base == null) return;
            if (FiendFlesh.isFlesh(e.itemStack)) {
                float[] v = FiendFlesh.fiendValues(e.itemStack);
                int nutrition = v != null ? (int) v[0] : base.nutrition();
                float saturation = v != null ? v[1] : base.saturation();
                e.modifiedFoodProperties = new FoodProperties(nutrition, saturation, base.canAlwaysEat(), base.eatSeconds(),
                        base.usingConvertsTo(), List.of());   // the fiend devours the rot: no Fome, no flies
            } else if (FiendFlesh.livingMeatClient(e.itemStack)) {
                e.modifiedFoodProperties = new FoodProperties(base.nutrition(), base.saturation() * 0.25f, base.canAlwaysEat(),
                        base.eatSeconds(), base.usingConvertsTo(), base.effects());
            }
        });
    }
}
