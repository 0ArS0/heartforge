package dev.porting.balance.tier;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** First join only: a short guide in chat and the FTB Quests book. Flag kept in PlayerPersisted (survives death). */
public final class Welcome {
    private Welcome() {}

    private static final String FLAG = "heartforge_welcomed";
    private static final ResourceLocation QUEST_BOOK = ResourceLocation.fromNamespaceAndPath("ftbquests", "book");

    public static void onLogin(ServerPlayer sp, int tier) {
        CompoundTag persisted = sp.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
        if (persisted.getBoolean(FLAG)) return;
        persisted.putBoolean(FLAG, true);
        sp.getPersistentData().put(Player.PERSISTED_NBT_TAG, persisted);

        sp.sendSystemMessage(Component.literal(""));
        sp.sendSystemMessage(Component.translatableWithFallback("comamigos_balance.welcome.title", "Bem-vindo a Heartforge!")
                .withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
        sp.sendSystemMessage(Component.translatableWithFallback("comamigos_balance.welcome.tier",
                "O servidor está no %s. Todos avançam juntos: forjem e comam o Coração do próximo tier.", Tiers.name(tier))
                .withStyle(ChatFormatting.YELLOW));
        sp.sendSystemMessage(Component.translatableWithFallback("comamigos_balance.welcome.quests",
                "Abra o Livro de Missões e comece pelo Prólogo: A Forja de Corações.").withStyle(ChatFormatting.AQUA));
        sp.sendSystemMessage(Component.translatableWithFallback("comamigos_balance.welcome.warning",
                "Cuidado: equipamento acima do tier pesa, o Nether queima e a noite é perigosa. Boa sorte!")
                .withStyle(ChatFormatting.GRAY));

        Item book = BuiltInRegistries.ITEM.get(QUEST_BOOK);
        if (book != Items.AIR && !sp.getInventory().contains(new ItemStack(book))) {
            ItemStack stack = new ItemStack(book);
            if (!sp.getInventory().add(stack)) sp.drop(stack, false);
        }
        sp.level().playSound(null, sp.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.6f, 1.2f);
    }
}
