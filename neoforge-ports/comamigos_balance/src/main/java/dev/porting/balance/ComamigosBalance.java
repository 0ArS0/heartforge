package dev.porting.balance;

import dev.porting.balance.structure.StructureTestCommand;
import dev.porting.balance.tier.ModItems;
import dev.porting.balance.tier.TierCommand;
import dev.porting.balance.tier.TierEvents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.AddPackFindersEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/** Heartforge (mod id comamigos_balance, kept for world/config compatibility): built-in datapack, structure spacing, server tiers and locks. */
@Mod(ComamigosBalance.MOD_ID)
public class ComamigosBalance {
    public static final String MOD_ID = "comamigos_balance";

    public ComamigosBalance(IEventBus modBus, ModContainer container) {
        container.registerConfig(ModConfig.Type.COMMON, BalanceConfig.SPEC);
        ModItems.register(modBus);
        dev.porting.balance.tier.DragonRoars.register(modBus);
        dev.porting.balance.tier.Lair.register(modBus);   // Coração de Brasa: o covil do Dracônico
        dev.porting.balance.guardian.Guardians.register(modBus);   // os guardiões dos lugares mortos
        dev.porting.balance.guardian.Wake.register(modBus);        // a vigília que os levanta de novo: candeia, sangue de coração
        dev.porting.balance.statue.BossStatue.register(modBus);   // estátuas-troféu dos chefes
        dev.porting.balance.tier.AncientSaplings.register(modBus);   // mudas das árvores gigantes do Bosque Exuberante (bétulas e carvalho)
        if (ModList.get().isLoaded("ftbquests") && ModList.get().isLoaded("ftbteams"))
            dev.porting.balance.tier.QuestKeep.register();   // quem sai da companhia leva o livro de missões
        dev.porting.balance.tier.TierSync.register(modBus);
        dev.porting.balance.tier.BagNet.register(modBus);
        dev.porting.balance.tier.SatchelBar.registerPayload(modBus);
        dev.porting.balance.tier.DragonBreath.registerPayload(modBus);
        dev.porting.balance.tier.FireBody.registerPayload(modBus);
        dev.porting.balance.tier.FiendSync.registerPayload(modBus);
        dev.porting.balance.tier.HunterMark.registerPayload(modBus);
        dev.porting.balance.tier.WingLoad.registerPayload(modBus);
        dev.porting.balance.tier.VoidBeat.registerPayload(modBus);
        dev.porting.balance.tier.TakenHearts.registerPayload(modBus);
        dev.porting.balance.tier.LineageNet.register(modBus);
        dev.porting.balance.tier.Omen.registerPayload(modBus);
        dev.porting.balance.tier.BeeSight.registerPayload(modBus);        // o que o servidor sabe da colmeia para quem olha
        modBus.addListener(AddPackFindersEvent.class, event -> {
            if (event.getPackType() == PackType.SERVER_DATA) {
                event.addPackFinders(
                        ResourceLocation.fromNamespaceAndPath(MOD_ID, "resourcepacks/balance"),
                        PackType.SERVER_DATA,
                        Component.literal("Heartforge"),
                        PackSource.BUILT_IN, true, Pack.Position.TOP);
            }
        });
        NeoForge.EVENT_BUS.addListener(RegisterCommandsEvent.class, e -> {
            StructureTestCommand.register(e.getDispatcher());
            TierCommand.register(e.getDispatcher());
            dev.porting.balance.tier.GearAudit.register(e.getDispatcher());
            dev.porting.balance.tier.AutomatonCore.registerCommand(e.getDispatcher());
            if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.EntRace.registerCommand(e.getDispatcher());
            if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.WingDash.registerCommand(e.getDispatcher());
            if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.DragonVoice.commands(e.getDispatcher());
            if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.LineageMemories.commands(e.getDispatcher());
            if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.TakenHearts.commands(e.getDispatcher());
        });
        TierEvents.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.Curses.registerEvents(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.ElixirBrewing.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.AutomatonCore.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.SkillPoints.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.DragonBreath.register(NeoForge.EVENT_BUS);
        if (ModList.get().isLoaded("neoorigins")) {
            dev.porting.balance.tier.DragonVoice.register(NeoForge.EVENT_BUS);
            dev.porting.balance.tier.DragonDive.register(NeoForge.EVENT_BUS);
            dev.porting.balance.tier.Lair.events(NeoForge.EVENT_BUS);
        }
        dev.porting.balance.tier.FireBody.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.FiendFlesh.register(NeoForge.EVENT_BUS);   // Demônio: carne morta defumada sem castigo, carne viva queima
        dev.porting.balance.tier.FiendSync.register(NeoForge.EVENT_BUS);    // Demônio: poderes que o cliente precisa saber
        dev.porting.balance.tier.LavaSwim.register(NeoForge.EVENT_BUS);        // Demônio: nadar na lava
        dev.porting.balance.tier.ForgeBath.register(NeoForge.EVENT_BUS);    // Demônio Ascendido: Banho de Forja
        dev.porting.balance.tier.InfernalTouch.register(NeoForge.EVENT_BUS);   // Demônio: Toque Infernal
        dev.porting.balance.tier.BlendRules.register(NeoForge.EVENT_BUS);      // misturas de bioma só no Overworld
        dev.porting.balance.tier.AreaBreak.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.PlacedBlocks.register(NeoForge.EVENT_BUS);    // o que a companhia construiu sai sem custo
        dev.porting.balance.tier.CannonSkips.register(NeoForge.EVENT_BUS);     // canhão de esquemas: deixar materiais de lado
        dev.porting.balance.tier.OffDiet.register(NeoForge.EVENT_BUS);         // comida fora da dieta: desce, mas não alimenta
        dev.porting.balance.tier.LoneBees.register(NeoForge.EVENT_BUS);        // abelha solta do frasco ou do ovo vem sozinha
        dev.porting.balance.tier.InfernalIgnition.register(NeoForge.EVENT_BUS);   // Demônio: Ignição Infernal (agachado + G)
        dev.porting.balance.tier.DousedEmber.register(NeoForge.EVENT_BUS);  // Demônio: Brasa Apagada
        dev.porting.balance.tier.HolyWeakness.register(NeoForge.EVENT_BUS); // Demônio: Profano (fraqueza sagrada)
        if (ModList.get().isLoaded("biomeswevegone")) dev.porting.balance.tier.ZelkovaOdds.register(NeoForge.EVENT_BUS);   // zelkova: 90% vermelha
        dev.porting.balance.tier.Signatures.register(NeoForge.EVENT_BUS);
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.TakenHearts.register(NeoForge.EVENT_BUS);   // Coração Caído: os corações que ele toma
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.EntRace.register(NeoForge.EVENT_BUS);   // Ent, Guardião Ancestral
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.DraconicEruption.register(NeoForge.EVENT_BUS);
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.WingDash.register(NeoForge.EVENT_BUS);   // Dracônico: Impulso Alar
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.LineageMemories.register(NeoForge.EVENT_BUS);   // evoluir por lembranças vividas, não por abates
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.LineageBody.register(NeoForge.EVENT_BUS);   // o que a raça e a evolução dão ao corpo volta se faltar
        dev.porting.balance.tier.Burdens.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.Omen.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.LootShares.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.RaceRules.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.DeathNotes.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.BossTrial.register(NeoForge.EVENT_BUS);       // chefes-chave: sem covardia, pressa, morte que alimenta, furia
        dev.porting.balance.tier.BossProximity.register(NeoForge.EVENT_BUS);   // aviso narrativo perto de chefes-chave sem a companhia
        dev.porting.balance.tier.SpawnCamp.register(NeoForge.EVENT_BUS);   // criatura que mata a mesma pessoa duas vezes seguidas vai embora
        dev.porting.balance.tier.HorseKick.register(NeoForge.EVENT_BUS);   // coice de cavalo em gente: no maximo 3 coracoes
        dev.porting.balance.tier.SatchelItem.register(NeoForge.EVENT_BUS);   // Bornal: abre com um clique, depois da animação
        dev.porting.balance.tier.Durability.register(NeoForge.EVENT_BUS);   // equipamento nunca some: fica partido
        dev.porting.balance.tier.RegenUnvisited.register(NeoForge.EVENT_BUS);   // admin: forget never-visited chunks (world/heartforge_regen.txt)
        dev.porting.balance.tier.RegenByList.register(NeoForge.EVENT_BUS);      // admin: forget the chunks of a list (world/heartforge_regen_lista.txt)
        dev.porting.balance.tier.LoginGrace.register(NeoForge.EVENT_BUS);
        dev.porting.balance.tier.EndlessWard.register(NeoForge.EVENT_BUS);   // imunidade eterna que sobrava da entrada do Kraken
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.RaceClaims.register(NeoForge.EVENT_BUS);
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.HunterMark.register(NeoForge.EVENT_BUS);   // Elfo: Marca do Caçador, Golpe no Tendão, Fragilidade
        dev.porting.balance.tier.BowBalance.register(NeoForge.EVENT_BUS);   // arcos: multiplicadores e acessórios do Too Many Bows em todo arco (gen_arcos.py)
        if (ModList.get().isLoaded("tailslegacy") && ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.TailsRace.register(NeoForge.EVENT_BUS);
        if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.tier.RaceTeams.register(NeoForge.EVENT_BUS);   // only active with Figura (test instance)
        if (ModList.get().isLoaded("fantasticwings") && ModList.get().isLoaded("neoorigins")) {
            dev.porting.balance.tier.WingRules.register(NeoForge.EVENT_BUS);
            dev.porting.balance.tier.WingLoad.register(NeoForge.EVENT_BUS);
        }
        if (ModList.get().isLoaded("puffish_skills")) dev.porting.balance.tier.TalentCompat.register(NeoForge.EVENT_BUS);
        if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient()) {
            dev.porting.balance.client.EffectTooltips.register(NeoForge.EVENT_BUS);
            dev.porting.balance.client.TakenClient.register(modBus, NeoForge.EVENT_BUS);   // corações tomados: no peito e na mão
            dev.porting.balance.client.WeightTooltip.register(NeoForge.EVENT_BUS);
            dev.porting.balance.client.CompassClient.register(modBus);
            dev.porting.balance.client.BossStatueClient.register(modBus);
            dev.porting.balance.client.GuardianClient.register(modBus, NeoForge.EVENT_BUS);   // os guardiões: corpo, peso dos passos, som
            dev.porting.balance.client.VigilClient.register(modBus);
            dev.porting.balance.client.LairClient.register(modBus);
            if (System.getProperty("heartforge.photo") != null)      // ferramenta de teste: dorme no jogo normal
                dev.porting.balance.client.PhotoRig.register(NeoForge.EVENT_BUS, System.getProperty("heartforge.photo"));
            dev.porting.balance.client.SatchelClient.register(modBus, NeoForge.EVENT_BUS);
            dev.porting.balance.client.ElixirClient.register(modBus, NeoForge.EVENT_BUS);
            dev.porting.balance.client.SatchelBarClient.register(modBus, NeoForge.EVENT_BUS);
            dev.porting.balance.client.MapWalk.register(NeoForge.EVENT_BUS);   // andar com o mapa-múndi aberto
            // Ctrl+B não liga mais o narrador (ninguém aqui usa, e Shift+B / B são teclas do pack)
            modBus.addListener(net.neoforged.fml.event.lifecycle.FMLClientSetupEvent.class, e -> e.enqueueWork(() -> {
                var o = net.minecraft.client.Minecraft.getInstance().options;
                o.narratorHotkey().set(false);
                o.narrator().set(net.minecraft.client.NarratorStatus.OFF);
            }));   // barra do Bornal sob a hotbar + Shift+B   // Bornal: animação de abrir
            dev.porting.balance.client.RaceLookClient.register(modBus);   // Demônio, Ent e Elfo: visual esculpido por estágio
            dev.porting.balance.client.KeyDefaults.register(NeoForge.EVENT_BUS);   // teclas padrão do pack (config/heartforge/teclas.txt)
            dev.porting.balance.client.BrokenItemDecorator.register(modBus, NeoForge.EVENT_BUS);   // rachaduras nos itens partidos
            dev.porting.balance.client.ForgeMeter.register(modBus, NeoForge.EVENT_BUS);    // o medidor da peça do covil que esquenta
            dev.porting.balance.client.HeartSign.register(modBus, NeoForge.EVENT_BUS);     // o que bate no peito do Coração Caído
            dev.porting.balance.client.LineageHud.register(modBus, NeoForge.EVENT_BUS);   // lembrança acompanhada, avisos e a tela da linhagem no lugar da de origens
            dev.porting.balance.client.LineageGallery.register(modBus, NeoForge.EVENT_BUS);   // /linhagem: ver em si as formas das raças, só nesta tela
            dev.porting.balance.client.TextureWatch.register(modBus, NeoForge.EVENT_BUS);  // criatura pintada com a imagem de outra coisa
            dev.porting.balance.client.VoxyColorIds.register(NeoForge.EVENT_BUS);   // trocar de mundo sem fechar o jogo
            dev.porting.balance.client.DragonWings.register(modBus, NeoForge.EVENT_BUS);   // as asas do Dracônico, em todas as etapas
            dev.porting.balance.client.DraconicClient.register(modBus);   // Dracônico: escamas, garras, brilho da Brasa
            dev.porting.balance.client.StoneTintFix.register(modBus);   // pedras tingidas do Waystones x terreno distante
            dev.porting.balance.client.HeatOverlay.register(modBus);
            if (ModList.get().isLoaded("efallingtrees")) dev.porting.balance.client.TreeFallWarning.register(modBus, NeoForge.EVENT_BUS);   // aviso antes de a árvore inteira tombar
            if (ModList.get().isLoaded("ok_zoomer") && ModList.get().isLoaded("amnetic")) dev.porting.balance.client.ZoomFix.register(NeoForge.EVENT_BUS);   // zoom do mundo (C) volta a funcionar
            if (ModList.get().isLoaded("fantasticwings")) dev.porting.balance.client.GlideJump.register(NeoForge.EVENT_BUS);   // asas de dragão abrem com o pulo no ar
            dev.porting.balance.client.DragonBreathClient.register(modBus, NeoForge.EVENT_BUS);
            dev.porting.balance.client.OmenClient.register(modBus, NeoForge.EVENT_BUS);
            if (ModList.get().isLoaded("neoorigins")) dev.porting.balance.client.NightEyesClient.register(NeoForge.EVENT_BUS);
            if (ModList.get().isLoaded("tailslegacy")) dev.porting.balance.client.TailsSelfClient.register(NeoForge.EVENT_BUS);
            dev.porting.balance.client.RacePackClient.register(NeoForge.EVENT_BUS);
            dev.porting.balance.client.VoidClient.register(NeoForge.EVENT_BUS);   // Coração Caído: o Vazio aberto
            dev.porting.balance.client.HunterMarkClient.register(NeoForge.EVENT_BUS);   // Elfo: vida das presas marcadas
            dev.porting.balance.client.ElfLeavesClient.register(NeoForge.EVENT_BUS);   // Elfo no Ápice: folhas caem do corpo
            dev.porting.balance.client.ElfCloakClient.register(modBus, NeoForge.EVENT_BUS);   // Elfo Ascendido e no Ápice: manto da lua, que se move como capa
            dev.porting.balance.client.MagmaOilsClient.register(NeoForge.EVENT_BUS);   // Demônio: Óleos de Magma
            dev.porting.balance.client.Arrow3D.register(modBus);   // flechas em 3D (comuns, de outros mods e as das Sombras Gêmeas)
            if (ModList.get().isLoaded("appleskin")) dev.porting.balance.client.FiendAppleSkin.register(NeoForge.EVENT_BUS);   // Demônio: valores reais no AppleSkin
        }
        // Optional integrations: these classes reference the other mod's API, so only touch them when it is present.
        if (ModList.get().isLoaded("curios")) dev.porting.balance.tier.CuriosCompat.register(NeoForge.EVENT_BUS);
        if (ModList.get().isLoaded("irons_spellbooks")) dev.porting.balance.tier.IssCompat.register(NeoForge.EVENT_BUS);
    }
}
