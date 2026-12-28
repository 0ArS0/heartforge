package dev.porting.balance.tier;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * What raises a lair, or an altar, to its next form. Each lineage makes its own ready in its own way (Kin); here, the Dracônico's. It leaves the workbench cold: only its dragon's own fire, turned on himself inside the lair with the
 * piece in his hand (DragonBreath.engulf), tempers it. It cools between fires, so the bigger ones ask for a full stomach and a steady rhythm.
 */
public final class LairPiece extends Item {
    public final Kin kin;
    final int form;

    LairPiece(Properties p, Kin kin, int form) {
        super(p);
        this.kin = kin;
        this.form = form;
    }

    private static CompoundTag tag(ItemStack s) { return s.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag(); }

    public static boolean tempered(ItemStack s) { return tag(s).getBoolean("tempered"); }

    /** How much heat it still holds now. */
    private static int heat(ItemStack s, long now) {
        CompoundTag t = tag(s);
        return (int) Math.max(0, t.getInt("heat") - Math.max(0, now - t.getLong("at")) / ((LairPiece) s.getItem()).kin.cools);
    }

    /** For the forge meter (client): how full of heat it is, 0 to 1, sinking smoothly between pulses. */
    public static float fill(ItemStack s, long now) {
        CompoundTag t = tag(s);
        LairPiece p = (LairPiece) s.getItem();
        float h = t.getInt("heat") - Math.max(0, now - t.getLong("at")) / (float) p.kin.cools;
        return Math.clamp(h / p.kin.need[p.form], 0f, 1f);
    }

    /** For the forge meter: no fire has reached it for a moment. */
    public static boolean cooling(ItemStack s, long now) { return now - tag(s).getLong("at") > 25; }

    /** His own fire goes over what the dragon holds: true if that is a piece (it is never cooked). */
    static boolean heat(ServerPlayer p) { return heat(p, Kin.DRACONIC); }

    /** One more step of what this lineage does to its pieces. */
    static boolean heat(ServerPlayer p, Kin kin) {
        ItemStack s = p.getItemInHand(InteractionHand.MAIN_HAND);
        if (!(s.getItem() instanceof LairPiece piece) || piece.kin != kin) return false;
        if (tempered(s)) return true;
        if (Lair.level(p) == 0) { Lair.say(p, kin, "forge_home"); return true; }
        long now = p.level().getGameTime();
        int h = heat(s, now) + 1, need = kin.need[piece.form];
        CompoundTag t = new CompoundTag();
        if (h >= need) t.putBoolean("tempered", true);
        else { t.putInt("heat", h); t.putLong("at", now); }
        s.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
        Vec3 at = p.getEyePosition().add(p.getLookAngle().scale(0.8)).add(0, -0.4, 0);
        p.serverLevel().sendParticles(kin.burst, at.x, at.y, at.z, h >= need ? 20 : 3, 0.2, 0.1, 0.2, 0);
        p.level().playSound(null, p.blockPosition(), h >= need ? SoundEvents.SMITHING_TABLE_USE : step(kin), SoundSource.PLAYERS, h >= need ? 1f : 0.25f, h >= need ? 0.7f : 1.5f);
        if (h >= need) {
            s.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
            Lair.say(p, kin, "forged", s.getHoverName());
        }                                                                                // until then the forge meter shows it (client/ForgeMeter)
        return true;
    }

    private static net.minecraft.sounds.SoundEvent step(Kin kin) {
        return switch (kin) {
            case DRACONIC -> SoundEvents.ANVIL_LAND;
            case DEMON -> SoundEvents.SOUL_ESCAPE.value();
            case ELF -> SoundEvents.AMETHYST_BLOCK_CHIME;
            case ENT -> SoundEvents.ROOTS_PLACE;
            case FALLEN -> SoundEvents.SCULK_CLICKING;
        };
    }

    /** Once it is cold again, it is plain: two of them are the same thing. */
    @Override
    public void inventoryTick(ItemStack s, Level l, Entity e, int slot, boolean held) {
        if (!l.isClientSide && l.getGameTime() % 40 == 0 && tag(s).contains("heat") && heat(s, l.getGameTime()) == 0) s.remove(DataComponents.CUSTOM_DATA);
    }

    @Override
    public boolean shouldCauseReequipAnimation(ItemStack was, ItemStack now, boolean slot) { return slot || was.getItem() != now.getItem(); }

    @Override
    public void appendHoverText(ItemStack s, TooltipContext c, List<Component> out, TooltipFlag f) {
        boolean done = tempered(s);
        for (String line : Component.translatable("item.comamigos_balance.lair_piece." + (kin == Kin.DRACONIC ? "" : kin.id + ".") + (done ? "ready" : "cold"), Lair.name(kin, form)).getString().split("\n"))
            out.add(Component.literal(line).withStyle(done ? ChatFormatting.GOLD : ChatFormatting.GRAY));
        if (kin == Kin.DRACONIC && form == LairCall.LEVEL && net.neoforged.fml.ModList.get().isLoaded("iceandfire"))
            for (String line : Component.translatable("item.comamigos_balance.lair_piece.call", LairCall.BONES).getString().split("\n"))
                out.add(Component.literal(line).withStyle(ChatFormatting.DARK_RED));
    }
}
