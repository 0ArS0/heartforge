package dev.porting.balance.client;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** Calls the shape work MoreCulling adds to every block state, without needing MoreCulling to compile (MoreCullingShapesLaterMixin). */
public final class CullingShapes {
    private CullingShapes() {}

    private static final MethodHandle WORK = find();

    private static MethodHandle find() {
        try {
            return MethodHandles.publicLookup().findVirtual(BlockBehaviour.BlockStateBase.class, "moreculling$initShapeCache", MethodType.methodType(void.class));
        } catch (ReflectiveOperationException e) {
            return null;
        }
    }

    /** Whether the work can be left for later at all. */
    public static boolean known() { return WORK != null; }

    public static void work(BlockBehaviour.BlockStateBase state) {
        try {
            WORK.invoke(state);
        } catch (RuntimeException | Error e) {
            throw e;
        } catch (Throwable e) {
            throw new IllegalStateException(e);
        }
    }
}
