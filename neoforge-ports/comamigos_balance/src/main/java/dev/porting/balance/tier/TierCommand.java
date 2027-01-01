package dev.porting.balance.tier;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;

/** /tier (everyone), /heartforge tier get|set <n> and /heartforge companhia <n> (op; /comamigos is an alias). */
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
                .then(Commands.literal("companhia").requires(s -> s.hasPermission(2))                   // creatures born from now on are as strong as for n present
                        .then(Commands.argument("n", IntegerArgumentType.integer(0, 10)).executes(c -> {
                            int n = IntegerArgumentType.getInteger(c, "n");
                            Company.pretend(c.getSource().getServer(), n);
                            c.getSource().sendSuccess(() -> Component.literal(n == 0 ? "O mundo volta a contar quem está aqui de verdade"
                                    : "As criaturas que nascerem agora enfrentam uma companhia de " + n), true);
                            return n;
                        })))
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
