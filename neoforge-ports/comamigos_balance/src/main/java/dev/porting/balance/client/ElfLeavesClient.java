package dev.porting.balance.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.scores.PlayerTeam;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * Elf at the height of the line (stage 3, team hf_elf[_two].3): now and then a leaf falls from the body, more when
 * running. Client only and cheap: a bit of the azalea leaf texture as a falling particle, no particle type of our own.
 * None for the invisible, for spectators, for yourself in first person, beyond 32 blocks, or with particles at minimum.
 */
public final class ElfLeavesClient {
    private ElfLeavesClient() {}

    private static final ResourceLocation LEAF = ResourceLocation.withDefaultNamespace("block/azalea_leaves");

    public static void register(IEventBus gameBus) {
        gameBus.addListener(ClientTickEvent.Post.class, e -> tick());
    }

    private static boolean apex(AbstractClientPlayer p) {
        PlayerTeam t = p.getTeam();
        if (t == null) return false;
        String n = t.getName();
        return n.equals("hf_elf.3") || n.equals("hf_elf_two.3");
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null || mc.isPaused()) return;
        ParticleStatus ps = mc.options.particles().get();
        if (ps == ParticleStatus.MINIMAL) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        RandomSource r = level.random;
        for (AbstractClientPlayer p : level.players()) {
            if (!apex(p) || p.isInvisible() || p.isSpectator()) continue;
            if (p == mc.player && mc.options.getCameraType().isFirstPerson()) continue;
            if (p.distanceToSqr(cam) > 32 * 32) continue;
            Vec3 v = p.getDeltaMovement();
            float chance = p.isSprinting() ? 0.22f : v.horizontalDistanceSqr() > 0.002 ? 0.08f : 0.025f;
            if (ps == ParticleStatus.DECREASED) chance *= 0.5f;
            if (r.nextFloat() >= chance) continue;
            mc.particleEngine.add(new Leaf(level, p.getX() + (r.nextDouble() - 0.5) * 0.6, p.getY() + 0.5 + r.nextDouble() * 1.1,
                    p.getZ() + (r.nextDouble() - 0.5) * 0.6, v.x * 0.3, v.z * 0.3));
        }
    }

    /** A scrap of leaf texture that drifts down swaying and turning, then lies still until it fades. */
    private static final class Leaf extends TextureSheetParticle {
        private final float uo, vo, spin, phase;

        Leaf(ClientLevel level, double x, double y, double z, double vx, double vz) {
            super(level, x, y, z);
            setSprite(Minecraft.getInstance().getModelManager().getAtlas(InventoryMenu.BLOCK_ATLAS).getSprite(LEAF));
            uo = random.nextFloat() * 3f;
            vo = random.nextFloat() * 3f;
            spin = (random.nextFloat() - 0.5f) * 0.25f;
            phase = random.nextFloat() * Mth.TWO_PI;
            lifetime = 70 + random.nextInt(40);
            quadSize = 0.07f + random.nextFloat() * 0.03f;
            gravity = 0f;
            hasPhysics = true;
            xd = vx + (random.nextDouble() - 0.5) * 0.03;
            yd = 0.01;
            zd = vz + (random.nextDouble() - 0.5) * 0.03;
            roll = oRoll = random.nextFloat() * Mth.TWO_PI;
            float g = 0.85f + random.nextFloat() * 0.15f;
            setColor(g * 0.9f, g, g * 0.85f);
        }

        @Override
        public void tick() {
            xo = x;
            yo = y;
            zo = z;
            oRoll = roll;
            if (age++ >= lifetime) {
                remove();
                return;
            }
            yd = Math.max(yd - 0.0025, -0.045);
            float s = Mth.sin(age * 0.18f + phase) * 0.012f;
            move(xd + s, yd, zd + s * 0.6f);
            xd *= 0.92;
            zd *= 0.92;
            if (onGround) {
                xd = 0;
                zd = 0;
            } else {
                roll += spin;
            }
            if (age > lifetime - 12) quadSize *= 0.9f;
        }

        @Override
        public ParticleRenderType getRenderType() {
            return ParticleRenderType.TERRAIN_SHEET;
        }

        @Override
        protected float getU0() {
            return sprite.getU((uo + 1f) / 4f);
        }

        @Override
        protected float getU1() {
            return sprite.getU(uo / 4f);
        }

        @Override
        protected float getV0() {
            return sprite.getV(vo / 4f);
        }

        @Override
        protected float getV1() {
            return sprite.getV((vo + 1f) / 4f);
        }
    }
}
