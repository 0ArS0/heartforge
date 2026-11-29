package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;

/** /tier (everyone) and /heartforge tier get|set <n> (op; /comamigos is an alias). */
public final class TierCommand {
    private TierCommand() {}

    public static void register(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("tier").executes(c -> {
            int t = Tiers.current(c.getSource().getServer());
            c.getSource().sendSuccess(() -> Component.translatableWithFallback("comamigos_balance.cmd.current",
                    "O grupo está no %s", Tiers.name(t)), false);
            return t;
        }));
        for (String root : new String[]{"heartforge", "comamigos"}) d.register(Commands.literal(root)      // the root stays open: players use /heartforge morte, impulso...
                .then(Commands.literal("tier").requires(s -> s.hasPermission(2))
                        .then(Commands.literal("get").executes(c -> {
                            TierData data = TierData.get(c.getSource().getServer());
                            c.getSource().sendSuccess(() -> Component.literal("Tier " + data.tier()
                                    + (data.victory() ? " (vitória)" : "")), false);
                            return data.tier();
                        }))
                        .then(Commands.literal("reset").executes(c -> {
                            Tiers.reset(c.getSource().getServer());
                            c.getSource().sendSuccess(() -> Component.literal("Progressão reiniciada (Tier I)"), true);
                            return 1;
                        }))
                        .then(Commands.literal("set")
                                .then(Commands.argument("n", IntegerArgumentType.integer(TierData.MIN, TierData.MAX))
                                        .executes(c -> {
                                            int n = IntegerArgumentType.getInteger(c, "n");
                                            Tiers.advance(c.getSource().getServer(), n, true);
                                            c.getSource().sendSuccess(() -> Component.literal("Tier do servidor = " + n), true);
                                            return n;
                                        })))));
    }
}
