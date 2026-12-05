package dev.porting.balance.client;

import dev.porting.balance.tier.HunterMark;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderNameTagEvent;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.common.util.TriState;

/**
 * Marca do Caçador, the elf's own view: marked creatures (ids sent by tier/HunterMark) show their health over the head,
 * through walls like any name tag; the outline is drawn by mixin/HunterMarkGlowMixin. At Ápice the creature in the
 * bow's aim (string drawn) shows its health too, before any hit. Nothing here reaches other players.
 */
public final class HunterMarkClient {
    private HunterMarkClient() {}

    /** Outline colour of marked creatures (leaf green). */
    public static final int GLOW_COLOR = 0x7CD957;
    static final double AIM_RANGE = 48;
    private static int aimedId = -1;

    public static void register(IEventBus bus) {
        bus.addListener(ClientTickEvent.Post.class, e -> aimedId = findAimed());
        bus.addListener(RenderNameTagEvent.class, e -> {
            if (!(e.getEntity() instanceof LivingEntity le) || !le.isAlive()) return;
            int id = le.getId();
            if (id != aimedId && !HunterMark.clientMarked(id)) return;
            e.setContent(label(le, e.getOriginalContent()));
            e.setCanRender(TriState.TRUE);
        });
    }

    private static Component label(LivingEntity le, Component name) {
        float hp = le.getHealth(), max = Math.max(1f, le.getMaxHealth());
        float f = Mth.clamp(hp / max, 0f, 1f);
        ChatFormatting c = f > 0.6f ? ChatFormatting.GREEN : f > 0.3f ? ChatFormatting.YELLOW : ChatFormatting.RED;
        MutableComponent hpText = Component.literal("❤ " + Mth.ceil(hp) + "/" + Mth.ceil(max)).withStyle(c);
        if (le.hasCustomName() && name != null) return Component.empty().append(name).append(" ").append(hpText);
        return hpText;
    }

    /** Ápice only: the creature in the line of the drawn bow, not behind blocks. */
    private static int findAimed() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null || !HunterMark.clientApex || !p.isUsingItem() || !isBow(p.getUseItem())) return -1;
        Vec3 eye = p.getEyePosition();
        Vec3 end = eye.add(p.getViewVector(1f).scale(AIM_RANGE));
        HitResult block = mc.level.clip(new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p));
        if (block.getType() != HitResult.Type.MISS) end = block.getLocation();
        AABB box = p.getBoundingBox().expandTowards(end.subtract(eye)).inflate(1);
        EntityHitResult hit = ProjectileUtil.getEntityHitResult(p, eye, end, box,
                en -> en instanceof Mob m && m.isAlive() && !m.isInvisible(), eye.distanceToSqr(end));
        return hit == null ? -1 : hit.getEntity().getId();
    }

    private static boolean isBow(ItemStack st) {
        if (st.isEmpty() || st.getItem() instanceof CrossbowItem || st.is(Tags.Items.TOOLS_CROSSBOW)) return false;
        return st.getItem() instanceof BowItem || st.is(Tags.Items.TOOLS_BOW);
    }
}
