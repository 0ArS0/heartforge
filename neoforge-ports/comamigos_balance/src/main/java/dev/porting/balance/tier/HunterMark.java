package dev.porting.balance.tier;

import dev.porting.balance.ComamigosBalance;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ThrownTrident;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * Elfo: information and control, never extra damage.
 * <ul>
 * <li>Marca do Caçador (elfo_marca, Evoluído; elfo_marca_2, Ápice): a creature hit by an arrow the elf shot from a bow
 * (not a crossbow, not a dispenser) is marked for 5 s (1 target) or 10 s (3 targets, the oldest drops). Re-hitting
 * renews it. The marks are sent only to that elf: the client draws the outline through walls and the health over the
 * creature (client/HunterMarkClient), so nobody else sees anything.</li>
 * <li>Golpe no Tendão (elfo_tendao, Ápice): a fully drawn shot on a creature that was already marked gives Slowness II
 * for 1.5 s (bosses: Slowness I for 1 s). At most once every 5 s per creature, whoever shoots it; does nothing if the
 * creature is already slowed by anything.</li>
 * <li>Fragilidade (elfo_fragil, Ápice): +15% damage taken from melee (hit straight from a living attacker).</li>
 * </ul>
 */
public final class HunterMark {
    private HunterMark() {}

    static final ResourceLocation MARK = rl("elfo_marca"), MARK_2 = rl("elfo_marca_2"), TENDON = rl("elfo_tendao"),
            FRAGILE = rl("elfo_fragil");
    /** Per stage (0 = Evoluído, 1 = Ápice): how long a mark lasts (ticks) and how many targets at once. */
    static final int[] DURATION = {100, 200}, MAX_TARGETS = {1, 3};
    static final int TENDON_TICKS = 30, TENDON_BOSS_TICKS = 20, TENDON_COOLDOWN = 100;
    static final float FRAGILE_TAKEN = 1.15f;   // provisional: +15% melee damage taken at Ápice

    private record Mark(UUID target, int netId, long until) {}

    /** Per elf, oldest mark first. */
    private static final Map<UUID, List<Mark>> MARKS = new HashMap<>();
    /** Per creature: game time when Golpe no Tendão can slow it again. */
    private static final Map<UUID, Long> TENDON_READY = new HashMap<>();
    /** Per player: whether the client was last told it has the Ápice mark (aim health). */
    private static final Map<UUID, Boolean> SENT_APEX = new HashMap<>();
    private static int ticks;

    // ---------------------------------------------------------------- client state (written by the packet)
    public static volatile boolean clientApex;
    public static volatile int[] clientMarks = new int[0];

    public static boolean clientMarked(int entityId) {
        for (int id : clientMarks) if (id == entityId) return true;
        return false;
    }

    public record Marks(boolean apex, List<Integer> ids) implements CustomPacketPayload {
        public static final Type<Marks> TYPE = new Type<>(rl("hunter_marks"));
        public static final StreamCodec<io.netty.buffer.ByteBuf, Marks> CODEC = StreamCodec.composite(
                ByteBufCodecs.BOOL, Marks::apex, ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list(16)), Marks::ids, Marks::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public static void registerPayload(IEventBus modBus) {
        modBus.addListener(RegisterPayloadHandlersEvent.class, e -> e.registrar("1").playToClient(Marks.TYPE, Marks.CODEC,
                (p, ctx) -> ctx.enqueueWork(() -> {
                    clientApex = p.apex();
                    clientMarks = p.ids().stream().mapToInt(Integer::intValue).toArray();
                })));
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(ComamigosBalance.MOD_ID, path);
    }

    // ---------------------------------------------------------------- server
    public static void register(IEventBus bus) {
        bus.addListener(LivingDamageEvent.Post.class, HunterMark::onArrowHit);
        bus.addListener(LivingIncomingDamageEvent.class, e -> {
            if (!(e.getEntity() instanceof ServerPlayer sp) || !isMelee(e.getSource())) return;
            if (OriginsCompat.hasPower(sp, FRAGILE) && !Lair.sheltered(sp)) e.setAmount(e.getAmount() * FRAGILE_TAKEN);
        });
        bus.addListener(PlayerEvent.PlayerLoggedInEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp) {
                SENT_APEX.remove(sp.getUUID());
                MARKS.remove(sp.getUUID());
                send(sp);
                dropOldElfSpellPower(sp);
            }
        });
        bus.addListener(PlayerEvent.PlayerLoggedOutEvent.class, e -> {
            SENT_APEX.remove(e.getEntity().getUUID());
            MARKS.remove(e.getEntity().getUUID());
        });
        bus.addListener(PlayerEvent.PlayerChangedDimensionEvent.class, e -> {
            if (e.getEntity() instanceof ServerPlayer sp && MARKS.remove(sp.getUUID()) != null) send(sp);
        });
        bus.addListener(ServerTickEvent.Post.class, e -> {
            ticks++;
            if (ticks % 5 == 0) expire(e.getServer());
            if (ticks % 20 == 0) {
                for (ServerPlayer sp : e.getServer().getPlayerList().getPlayers()) {
                    Boolean old = SENT_APEX.get(sp.getUUID());
                    if (old == null || old != OriginsCompat.hasPower(sp, MARK_2)) send(sp);
                }
            }
            if (ticks % 400 == 0 && !TENDON_READY.isEmpty()) {
                long now = e.getServer().overworld().getGameTime();
                TENDON_READY.values().removeIf(t -> t <= now);
            }
        });
    }

    private static void onArrowHit(LivingDamageEvent.Post e) {
        DamageSource src = e.getSource();
        if (!(src.getDirectEntity() instanceof AbstractArrow arrow) || arrow instanceof ThrownTrident) return;
        if (!(src.getEntity() instanceof ServerPlayer sp) || !(e.getEntity() instanceof Mob target)) return;
        int stage = stage(sp);
        if (stage < 0 || !firedFromBow(arrow, sp)) return;
        long now = sp.serverLevel().getGameTime();
        List<Mark> marks = MARKS.computeIfAbsent(sp.getUUID(), k -> new ArrayList<>());
        boolean wasMarked = false;
        for (Iterator<Mark> it = marks.iterator(); it.hasNext(); ) {
            Mark m = it.next();
            if (m.target().equals(target.getUUID())) {
                wasMarked |= m.until() > now;
                it.remove();                     // renewed below, as the newest mark
            }
        }
        // Golpe no Tendão looks at the mark from before this hit: the first arrow only marks
        if (wasMarked && stage == 1 && arrow.isCritArrow() && target.isAlive() && OriginsCompat.hasPower(sp, TENDON)) {
            tendon(sp, target, now);
        }
        if (target.isAlive()) {
            marks.add(new Mark(target.getUUID(), target.getId(), now + DURATION[stage]));
            while (marks.size() > MAX_TARGETS[stage]) marks.remove(0);
            LineageTrials.marked(sp, target);
        }
        send(sp);
    }

    private static void tendon(ServerPlayer sp, Mob target, long now) {
        if (target.hasEffect(MobEffects.MOVEMENT_SLOWDOWN)) return;            // never stacks with another slow
        if (now < TENDON_READY.getOrDefault(target.getUUID(), 0L)) return;
        boolean boss = Signatures.isBoss(target);
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, boss ? TENDON_BOSS_TICKS : TENDON_TICKS,
                boss ? 0 : 1), sp);
        TENDON_READY.put(target.getUUID(), now + TENDON_COOLDOWN);
    }

    /** Arrow shot by this player from a bow; crossbows and anything else don't count. */
    private static boolean firedFromBow(AbstractArrow arrow, ServerPlayer sp) {
        ItemStack w = arrow.getWeaponItem();
        if (w == null || w.isEmpty()) {          // a few modded bows don't record their weapon: look at the hands
            w = isBow(sp.getMainHandItem()) ? sp.getMainHandItem() : sp.getOffhandItem();
        }
        return isBow(w);
    }

    static boolean isBow(ItemStack st) {
        if (st.isEmpty() || st.getItem() instanceof CrossbowItem || st.is(Tags.Items.TOOLS_CROSSBOW)) return false;
        return st.getItem() instanceof BowItem || st.is(Tags.Items.TOOLS_BOW);
    }

    /** A hit straight from a living attacker: not arrows or other projectiles, explosions or thorns. */
    private static boolean isMelee(DamageSource src) {
        Entity direct = src.getDirectEntity();
        return direct instanceof LivingEntity && direct == src.getEntity() && !(direct instanceof Projectile)
                && !src.is(DamageTypeTags.IS_EXPLOSION) && !src.is(DamageTypeTags.IS_PROJECTILE) && !src.is(DamageTypes.THORNS);
    }

    private static void expire(net.minecraft.server.MinecraftServer server) {
        if (MARKS.isEmpty()) return;
        for (Iterator<Map.Entry<UUID, List<Mark>>> it = MARKS.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, List<Mark>> en = it.next();
            ServerPlayer sp = server.getPlayerList().getPlayer(en.getKey());
            if (sp == null) { it.remove(); continue; }
            long now = sp.serverLevel().getGameTime();
            boolean lostPower = stage(sp) < 0;
            boolean changed = en.getValue().removeIf(m -> lostPower || m.until() <= now
                    || !(sp.serverLevel().getEntity(m.target()) instanceof LivingEntity le) || !le.isAlive());
            if (en.getValue().isEmpty()) it.remove();
            if (changed) send(sp);
        }
    }

    private static void send(ServerPlayer sp) {
        boolean apex = OriginsCompat.hasPower(sp, MARK_2);
        SENT_APEX.put(sp.getUUID(), apex);
        List<Mark> marks = MARKS.get(sp.getUUID());
        List<Integer> ids = new ArrayList<>();
        if (marks != null) for (Mark m : marks) ids.add(m.netId());
        PacketDistributor.sendToPlayer(sp, new Marks(apex, ids));
    }

    /** The Ápice elf used to get +10% spell power (origins_fantasy:elf_spell_power). The power left the elf in this
     *  rework, but NeoOrigins saves its attribute modifier with the player and never takes it off, so an elf who was
     *  already at Ápice kept it (seen in game). Dropped on login. No origin grants that power any more; if one ever
     *  does again, delete this. */
    private static void dropOldElfSpellPower(ServerPlayer sp) {
        BuiltInRegistries.ATTRIBUTE.getHolder(ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "spell_power"))
                .ifPresent(h -> {
                    AttributeInstance inst = sp.getAttribute(h);
                    if (inst == null) return;
                    for (AttributeModifier m : List.copyOf(inst.getModifiers())) {
                        if (m.id().getNamespace().equals("neoorigins")
                                && m.id().getPath().startsWith("power_origins_fantasy_elf_spell_power")) {
                            inst.removeModifier(m.id());
                        }
                    }
                });
    }

    /** 0 = Evoluído mark, 1 = Ápice mark, -1 = none. */
    private static int stage(ServerPlayer sp) {
        if (OriginsCompat.hasPower(sp, MARK_2)) return 1;
        return OriginsCompat.hasPower(sp, MARK) ? 0 : -1;
    }
}
