"""Heartforge quest book for FTB Quests 2101 (file version 13): Prologue + 8 tier chapters, in Portuguese.
Writes quests/config/ftbquests/quests/** (copy that 'config' folder into the instance / server).
Texts go to lang/en_us.snbt and lang/pt_br.snbt (same Portuguese text, so it shows whatever the game language) and
are also kept inline (title/description) as a fallback. IDs are deterministic (hash of a stable key).
usage: python gen_quests.py"""
import hashlib, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'quests', 'config', 'ftbquests', 'quests')
H = 'comamigos_balance'


def qid(key):
    v = int(hashlib.md5(key.encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
    return '%016X' % max(v, 1)


def s(x):  # SNBT string
    return '"' + x.replace('\\', '\\\\').replace('"', '\\"') + '"'


def snbt(v, ind=0):
    p = '\t' * ind
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, Raw):
        return v.t
    if isinstance(v, str):
        return s(v)
    if isinstance(v, float):
        return f'{v}d'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, list):
        if not v:
            return '[ ]'
        return '[\n' + '\n'.join(p + '\t' + snbt(x, ind + 1) for x in v) + '\n' + p + ']'
    if isinstance(v, dict):
        if not v:
            return '{ }'
        def k(key):
            return key if all(c.isalnum() or c in '_' for c in key) else s(key)
        return '{\n' + '\n'.join(f'{p}\t{k(a)}: {snbt(b, ind + 1)}' for a, b in v.items()) + '\n' + p + '}'
    raise TypeError(v)


class Raw:
    def __init__(self, t):
        self.t = t


def L(n):
    return Raw(f'{n}L')


LANG = {}


def text(kind, oid, title=None, desc=None, subtitle=None):
    if title:
        LANG[f'{kind}.{oid}.title'] = title
    if subtitle:
        LANG[f'{kind}.{oid}.quest_subtitle'] = subtitle
    if desc:
        LANG[f'{kind}.{oid}.quest_desc'] = desc if isinstance(desc, list) else [desc]


# ---------- task / reward builders ----------
def item(i, n=1, consume=False):
    t = {"type": "item", "item": {"count": 1, "id": i}, "count": L(n)}
    if consume:
        t["consume_items"] = True
    return t


def kill(e, n=1):
    return {"type": "kill", "entity": e, "value": L(n)}


def adv(a, title=None, icon=None):
    t = {"type": "advancement", "advancement": a, "criterion": ""}
    if title:
        t["title"] = title
    if icon:
        t["icon"] = {"count": 1, "id": icon}
    return t


def dim(d):
    return {"type": "dimension", "dimension": d}


def check():
    return {"type": "checkmark"}


def xp(n):
    return {"type": "xp", "xp": n}


def give(i, n=1):
    return {"type": "item", "item": {"count": n, "id": i}}


# Golden statues: any feat that asks for the same boss twice or more also pays a golden statue of that boss, a trophy
# the others can see (the stone ones are crafted from the heart; the golden ones only come from here).
_NO_STATUE = {'dread_queen_heart'}
_STATUE_SHOWN = {'lord_pumpkinhead_heart': 'born_in_chaos_v1:lord_pumpkinhead'}
_STATUE_OF = {}
for _b in json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']:
    if _b['id'] in _NO_STATUE:
        continue
    _forms = _b['entity'] if isinstance(_b['entity'], list) else [_b['entity']]
    for _f in _forms:
        _STATUE_OF[_f] = _STATUE_SHOWN.get(_b['id'], _forms[0])


def gold_statues(tasks):
    out, seen = [], set()
    for t in tasks:
        if t.get("type") != "kill" or t.get("entity") not in _STATUE_OF:
            continue
        n = int(str(getattr(t.get("value"), 't', t.get("value"))).rstrip('L'))
        ent = _STATUE_OF[t["entity"]]
        if n >= 2 and ent not in seen:
            seen.add(ent)
            out.append({"type": "item", "_kills": n, "item": {"count": 1, "id": "comamigos_balance:boss_statue", "components": {
                "minecraft:block_entity_data": {"entity": ent, "gold": Raw('1b'), "id": "comamigos_balance:boss_statue"}}}})
    return out


# ---------- chapter model ----------
CHAPTERS = []


# advancement id -> [name, what has to be done], built by gen_adv_help.py
ADV_NAMES = json.load(open(os.path.join(HERE, 'adv_names.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, 'adv_names.json')) else {}


def adv_name(adv, ours):
    """The feat's name as a text component: the game's own name for it in the game's language (English when the
    language lacks it), so it reads the same as on the advancements screen; our name only when the game has none."""
    key, en = ADV_NAMES.get(adv, ['', ''])
    if key:
        return {"translate": key, "fallback": en or ours}
    return {"text": en or ours}


ADV_HELP = json.load(open(os.path.join(HERE, 'adv_help.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, 'adv_help.json')) else {}


class Chapter:
    def __init__(self, key, title, icon, subtitle):
        self.key, self.title, self.icon, self.subtitle = key, title, icon, subtitle
        self.id = qid('chapter:' + key)
        self.quests = []
        self.group = ''
        CHAPTERS.append(self)

    def q(self, key, title, x, y, tasks, desc, rewards=(), deps=(), shape=None, size=None, icon=None, subtitle=None, ik=None):
        # ik: the chapter key the ids come from (quests moved to another page keep their ids, so progress survives)
        ik = ik or self.key
        rewards = list(rewards) + gold_statues(tasks)
        oid = qid(f'quest:{ik}:{key}')
        qd = {"id": oid, "x": float(x), "y": float(y)}
        if shape:
            qd["shape"] = shape
        if size:
            qd["size"] = float(size)
        if icon:
            qd["icon"] = {"count": 1, "id": icon}
        if deps:
            qd["dependencies"] = [d if (len(d) == 16 and all(ch in '0123456789ABCDEF' for ch in d)) else qid(f'quest:{ik}:{d}') for d in deps]
        # advancement tasks show the advancement's icon, which the client often doesn't have (purple-black square):
        # give them, and quests without an icon, a real item instead
        _items = [t["item"]["id"] for t in tasks if t.get("type") == "item" and isinstance(t.get("item"), dict)]
        _fallback = icon or (_items[0] if _items else (self.icon or 'minecraft:book'))
        if not icon and tasks and tasks[0].get("type") != "item":
            qd["icon"] = {"count": 1, "id": _fallback}
        qd["tasks"] = []
        _feats = []
        for n, t in enumerate(tasks):
            if t.get("type") == "advancement" and "icon" not in t:
                t = dict(t, icon={"count": 1, "id": _fallback})
            t = dict(t)
            # a feat asked by name alone tells nothing: name it in Portuguese and say in the text what has to be done
            _help = ADV_HELP.get(t.get("advancement")) if t.get("type") == "advancement" and not t.get("title") else None
            if _help:
                _nm = adv_name(t["advancement"], _help[0])
                t["title"] = json.dumps(_nm, ensure_ascii=False)
                if (_nm, _help[1]) not in _feats:
                    _feats.append((_nm, _help[1]))
            t = {"id": qid(f'task:{ik}:{key}:{n}'), **t}
            if t.get("title"):
                LANG[f'task.{t["id"]}.title'] = t["title"]
            qd["tasks"].append(t)
        qd["rewards"] = [{"id": qid(f'reward:{ik}:{key}:{n}'), **r} for n, r in enumerate(rewards)]
        if _feats:
            desc = (list(desc) if isinstance(desc, list) else [desc]) + ['', '&6Feitos a cumprir:'] +                    [json.dumps([dict(_n, color="yellow"), {"text": ": " + _h, "color": "gray"}], ensure_ascii=False) for _n, _h in _feats]
        text('quest', oid, title, desc, subtitle)
        qd["title"] = title
        if subtitle:
            qd["subtitle"] = subtitle
        qd["description"] = desc if isinstance(desc, list) else [desc]
        self.quests.append(qd)
        return oid


def ref(chapter_key, quest_key):
    return qid(f'quest:{chapter_key}:{quest_key}')


ROM = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
NAMES = ["", "Andarilho", "Aprendiz", "Cavaleiro", "Herói", "Campeão", "Lenda", "Mito", "Divino"]
COLOR = ["", "&7", "&a", "&9", "&6", "&c", "&5", "&d", "&e"]


def D(lore, goal, tip=()):
    """Campaign description in the same convention as the mod guides: '&7' lore, blank, '&6Objetivo:&r', '&8' tips."""
    lore, goal, tip = ([x] if isinstance(x, str) else list(x) for x in (lore, goal, tip))
    out = ['&7' + l for l in lore] + ['', '&6Objetivo:&r ' + goal[0]] + ['&f' + g for g in goal[1:]]
    if tip:
        out += [''] + ['&8' + t for t in tip]
    return out

# =====================================================================================================================
P = Chapter('prologo', 'Prólogo: A Forja de Corações', 'minecraft:compass', 'Leia antes de começar')
P.q('bemvindo', 'Bem-vindos a Heartforge', 0, 0, [check()], D([
    "Contam os velhos cronistas que o mundo de Heartforge foi lacrado em &6oito selos&7, e que cada selo só se rompe com um coração.",
    "Não um coração qualquer: o de um grande inimigo, fundido ao melhor que cada ofício do reino sabe fazer, nas engrenagens e caldeiras do &6Create&7.",
    "Quando alguém da companhia come o coração forjado, todos sobem juntos. A jornada é de todos, ou de ninguém."], [
    "Leia este prólogo até o fim. O mundo tem &68 tiers&r compartilhados pelo grupo: para subir, forjem o &cCoração do Tier&r com o coração do boss-chave e um ingrediente de cada trilha, e comam-no.",
    "Digite &e/tier&f para saber em que tier a companhia está.",
    "Cada arte deste mundo tem um tomo próprio no grupo de capítulos &6Guias dos Mods&f: lá está o guia completo de cada uma, do primeiro bloco ao último boss."],
    ["Os capítulos de tier se abrem um após o outro, conforme os corações são comidos."]), [xp(50)], shape='gear', size=1.5)
P.q('travas', 'O Peso do Aço Proibido', 2, -1, [check()], D([
    "Nada impede um andarilho de vestir a armadura de um rei. Mas o aço sabe quem o merece.",
    "Lâminas de um tier acima pesam na mão, couraças sufocam, picaretas escorregam na pedra dura e arcos tremem na mira. E tudo se desgasta depressa demais."], [
    "Saiba que equipamento acima do tier do grupo &epode&r ser usado, mas com penalidades:",
    "- &cArmas&f: menos dano e &cArma Pesada&f.",
    "- &cArmaduras&f: menos proteção e &cLentidão&f.",
    "- &cFerramentas&f: &cInexperiência&f, não colhem os blocos mais duros.",
    "- &cArcos, bestas e tridentes&f: &cnão disparam&f.",
    "Em todos os casos a durabilidade se gasta muito mais rápido."],
    ["A descrição de cada item (tooltip) mostra o tier dele."]), [xp(50)], deps=['bemvindo'])
P.q('magias', 'Magias e Terras Seladas', 2, 1, [check()], D([
    "Os arcanistas aprendem como os ferreiros: degrau por degrau. Feitiço grande demais queima a mão de quem ainda não subiu.",
    "E há terras que o mundo mantém fechadas. No &cNether&7, o &6Ar Escaldante&7 cozinha os intrusos devagar, até derreter-lhes as entranhas. O &5End&7 nem sequer responde ao chamado."], [
    "Respeite os selos:",
    "- Raridade das magias (Iron's Spells): &7Comum&f no I, &aIncomum&f no II, &9Rara&f no III, &5Épica&f no V, &6Lendária&f no VI.",
    "- O &cNether&f só é seguro a partir do &6Tier IV&f; antes disso, o Ar Escaldante mata aos poucos.",
    "- O &5End&f só se abre no &dTier VII&f."]), [xp(50)], deps=['bemvindo'])
P.q('maldicoes', 'O Preço do Coração', 4, 0, [check()], D([
    "Nenhum coração é comido de graça. Quem o engole leva para dentro a fúria do monstro que o fazia bater.",
    "A &cMaldição&7 não sai com leite nem com a morte. Os alquimistas, porém, guardam a receita do &bElixir Purificador&7, que cresce a cada coração: cada nível é o anterior acrescido de um ingrediente."], [
    "Decidam juntos quem vai comer os corações por todos: essa pessoa carrega a &cMaldição&r.",
    "Só o &bElixir Purificador&f cura, preparado no &6Suporte de Poções&f. Cada nível é o elixir anterior + um ingrediente novo, e cura todas as maldições até aquele tier."],
    ["Cada capítulo de tier mostra o elixir daquele tier e o ingrediente que ele pede."]), [xp(50)], deps=['travas', 'magias'])
P.q('raca', 'Sangue, Ofício e Origem', 0, 2, [check()], D([
    "Nem todos que chegam a Heartforge nasceram humanos. Há sangues que não temem o fogo, olhos que enxergam no escuro, costas que criam asas.",
    "A origem de cada um molda a jornada inteira. Escolha com a cabeça, não com o orgulho."], [
    "Escolha sua &eraça&r, &eclasse&r e &eorigem&r na tela das origens (&6NeoOrigins&r).",
    "Raças imunes ao fogo aguentam mais o Ar Escaldante do Nether, mas não para sempre."]), [xp(50)], deps=['bemvindo'])
P.q('jei', 'Os Registros do EMI', 0, -2, [check()], D([
    "Todo mestre de oficina guarda um registro do que cada máquina sabe fazer. Neste mundo, esse registro se chama &6EMI&7.",
    "Os corações e as peças mais finas não nascem em bancadas comuns, mas nas engrenagens do Create."], [
    "Consulte as receitas no &6EMI&r. As do Create (Mixer, Mechanical Crafter e Sequenced Assembly) aparecem porque o &eJEI&f também está instalado.",
    "Equipamentos de &9Tier III&f para cima são feitos no &6Mechanical Crafter&f, com um &6Precision Mechanism&f."],
    ["No EMI, R sobre um item mostra como fazê-lo; U mostra onde ele é usado."]), [xp(50)], deps=['bemvindo'])

P.q('talentos', 'A Árvore de Talentos', -2, 0, [check()], D([
    "Cada coração comido deixa uma brasa no peito de quem caminha com a companhia. Os veteranos aprendem a soprá-la para onde querem: o braço da espada, a lâmina na sombra, a flecha, a estrada, o feitiço ou a couraça.",
    "Qualquer um pode trilhar qualquer caminho. Mas a brasa arde mais forte no ofício que se jurou seguir."], [
    "Abra a &6Árvore de Talentos&r com a tecla &eK&r. Seis ramos saem do centro: &cCombate&f, &5Sombra&f, &6Precisão&f, &aExploração&f, &9Arcano&f e &bResistência&f, ligados por talentos híbridos.",
    "Em cada ramo há um &eJuramento&f: dois caminhos, e escolher um fecha o outro.",
    "&eAfinidade:&f o talento rende conforme a sua &eclasse&f (125% no foco, 100% secundário, 75% neutro, 40% fora do foco) e o seu &eantecedente&f (+15% no tema dele). Um berserker pode aprender magia, mas ela rende pouco nas mãos dele. Digite &e/afinidade&f para ver os seus números.",
    "Pontos: &e2&f no Tier I e &e+3&f a cada coração comido, mais &e+1&f por boss-chave e por caçada. No máximo &e50&f podem ser gastos."],
    ["O raro &5Tomo do Esquecimento&r, das bolsas Épicas ou melhores, devolve todos os pontos para redistribuir."]),
    [xp(5)], deps=['bemvindo'], icon=f'{H}:tier_heart_5')

# ---------- generic tier chapter ----------
# The five who were never laid to rest: who is asked for in each age, his name, where he is, the word of the chronicler, what the compass is tuned with.
REST = {
    2: ('cavaleiro', 'cavaleiro_sem_juramento', 'O Último da Vigília', 'o &6Último da Vigília&r, na &6Torre da Última Chama&r', 'do Último da Vigília', 'um bloco de ouro',
        "Na Torre da Última Chama, um cavaleiro ainda monta guarda a um juramento que já não lembra. O coração dele arde por dentro, e o que arde pode ser vertido."),
    3: ('sineiro', 'sineiro_afogado', 'O Sino dos Afogados', 'o &3Sino dos Afogados&r, na &3Capela Afogada&r das baixadas e dos pântanos', 'do Sino dos Afogados', 'um sino',
        "A capela afundou na baixada com o sineiro dentro. Nas noites sem vento ainda se ouve o sino, e ninguém que foi ver quem o toca voltou para contar."),
    4: ('coroado', 'coroado_do_inverno', 'O Inverno Cativo', 'o &bInverno Cativo&r, no &bCírculo dos Nomes&r das terras nevadas', 'do Inverno Cativo', 'um bloco de neve',
        "No meio das pedras onde os antigos gravavam os seus mortos, uma fera coroada de gelo guarda nomes que mais ninguém sabe ler."),
    5: ('espantalho', 'guarda_da_seara', 'A Fome de Palha', 'a &eFome de Palha&r, na &eSeara que Ninguém Colheu&r dos campos abertos', 'da Fome de Palha', 'um fardo de feno',
        "Puseram-no no campo para espantar os corvos. Os donos morreram, o trigo ficou de pé, e os corvos agora obedecem a ele."),
    6: ('rei', 'rei_nao_posto', 'O Rei da Última Gota', 'o &6Rei da Última Gota&r, no &6Poço do Fim da Estrada&r dos desertos', 'do Rei da Última Gota', 'um elmo de ouro',
        "Morreu de sede a caminho de casa, e os que levavam o andor nunca receberam ordem de parar. Ainda o carregam."),
    7: ('atlante', 'o_peso_do_ceu', 'O Peso do Céu', 'o &3Peso do Céu&r, na &3Praça Onde o Céu Caiu&r das matas claras', 'do Peso do Céu', 'tijolos de pedra talhados',
        "Ele era a muralha de uma cidade. Na noite em que o céu caiu, levantou-se e segurou. A cidade acabou mesmo assim, e ninguém lhe disse que podia soltar."),
}


def rest_trail(t):
    who, body, title, where, of, tuned, lore = REST[t]
    return ('descanso', f'{H}:{who}_heart', [
        (who, title, [kill(f'{H}:{body}'), item(f'{H}:frasco_de_oleo_de_coracao')], D(
            [lore],
            [f"Derrote {where}, e esmague o coração dele numa &6Mechanical Press&r sobre uma bacia.",
             f"Encha um frasco de vidro na própria bacia: um coração dá &6dois frascos&r, e &6um&r basta. O sangue {of} é ingrediente do Coração {ROM[t + 1]}."],
            [f"Ninguém o vence por acaso: vá em companhia. A Bússola da Forja acha o lugar (sintonize com {tuned}).",
             "Ele só espera uma vez em cada morada. O outro frasco alimenta uma Candeia da Vigília, que o chama de novo."]), [xp(200 * t)]),
    ])


def tier_chapter(t, trails, boss, heart_tasks, elixir=None, extra=None):
    """trails: list of (trail_key, label_icon, [ (quest_key, title, tasks, desc, rewards) ... ]) laid out in rows."""
    if t in REST:
        trails = trails + [rest_trail(t)]
    c = Chapter(f'tier{t}', f'{COLOR[t]}Tier {ROM[t]} - {NAMES[t]}', f'{H}:tier_heart_{t + 1}' if t < 8 else 'minecraft:dragon_egg',
                f'Objetivo: forjar e comer o Coração do Tier {ROM[t + 1]}' if t < 8 else 'O desafio final')
    prev_eat = ref(f'tier{t - 1}', 'comer') if t > 1 else ref('prologo', 'maldicoes')
    _n = len(trails)
    _mid = (_n - 1) * 0.8
    start = c.q('inicio', f'Tier {ROM[t]}: {NAMES[t]}', 0, _mid, [check()],
                D(trails_intro(t), [f"A companhia está no {COLOR[t]}Tier {ROM[t]} - {NAMES[t]}&r. " + (
                    f"Sigam as trilhas deste capítulo: cada uma termina num ingrediente do {COLOR[t + 1]}Coração do Tier {ROM[t + 1]}&r. "
                    "Derrotem o boss-chave (losango de cima) e forjem o coração." if t < 8 else
                    "Preparem o último elixir e derrotem o &8Obsidilith&r. Ele é só a tampa: o que dorme nele guarda o caminho até a &cForja de Corações&r.")],
                  ["Os losangos de baixo são caçadas opcionais: outros bosses do tier, cada um com seu coração-troféu."] if t < 8 else []),
                [xp(100 * t)], deps=[prev_eat], shape='hexagon', size=1.25)
    ends = []
    for row, (tk, ticon, quests) in enumerate(trails):
        y = row * 1.6
        prev = 'inicio'
        for col, (key, title, tasks, desc, rewards) in enumerate(quests):
            k = f'{tk}_{key}'
            c.q(k, title, 2 + col * 1.6, y, tasks, desc, rewards, deps=[prev])
            prev = k
        ends.append(prev)
    xmax = 2 + max(len(q) for _, _, q in trails) * 1.6
    bk, btitle, btasks, bdesc = boss
    # boss on its own row above the trails, next to the forge; elixir on its own row below. Their line to the start is
    # hidden so it never crosses the trails.
    c.q('boss', btitle, xmax, -1.8, btasks, bdesc, [xp(300 * t)], deps=['inicio'], shape='diamond', size=1.5)
    c.quests[-1]['hide_dependency_lines'] = True
    if elixir:
        ek, etitle, etasks, edesc = elixir
        c.q('elixir', etitle, 2, _n * 1.6 + 0.4, etasks, edesc, [xp(100 * t)], deps=['inicio'], shape='rsquare')
        c.quests[-1]['hide_dependency_lines'] = True
    c.hunt_row = _n * 1.6 + 2.2
    if t < 8:
        c.q('coracao', f'A Forja do Coração {ROM[t + 1]}', xmax + 2, _mid, heart_tasks[0], heart_tasks[1], [xp(500 * t)],
            deps=ends + ['boss'], shape='gear', size=1.75, icon=f'{H}:tier_heart_{t + 1}')
        c.q('comer', f'O Banquete do Coração {ROM[t + 1]}', xmax + 4, _mid, [adv(f'{H}:tier/tier_{t + 1}')],
            D(["O coração ainda bate quando chega à boca. Quem o come sente a força do reino subir pelas veias da companhia inteira.",
               "E sente, logo atrás, a maldição se acomodar no peito."],
              [f"Um membro do grupo come o &cCoração do Tier {ROM[t + 1]}&r, e todos sobem juntos para o {COLOR[t + 1]}Tier {ROM[t + 1]} - {NAMES[t + 1]}&r."],
              ["Quem come carrega a maldição até beber o Elixir Purificador do próximo capítulo."]),
            [xp(1000 * t)], deps=['coracao'], shape='heart', size=1.5)
    if extra:
        extra(c, xmax)
    return c


_TIER_LORE = {
    1: ["Nenhuma lenda começa grande. Começa com uma picareta de ferro, uma fogueira e uma companhia teimosa o bastante para descer onde os anões caíram.",
        "Nas fortalezas sob a montanha, um rei feito de ossos ainda guarda o primeiro coração."],
    2: ["O primeiro coração já pulsa no peito da companhia. O diamante cede às picaretas, o latão gira nas engrenagens, e o mar gelado chama.",
        "Lá, entre cascos afundados, uma capitã morta ainda dá ordens à tripulação."],
    3: ["Os aprendizes viraram cavaleiros. As oficinas agora montam peças em sequência, e a tinta rara já não queima os dedos.",
        "Sob a terra, nas Catacumbas, um rei que se recusou a morrer espera por quem ousar descer."],
    4: ["Com três corações no peito, o ar do &cNether&7 enfim deixa de queimar. As portas do inferno estão abertas, e o inferno tem dono.",
        "O &8Wither&7 aguarda quem tenha coragem de invocá-lo; o coração dele é a chave do próximo selo."],
    5: ["Campeões não pedem licença aos dragões. Os céus se abrem para a caça maior: fogo, gelo e raio com asas.",
        "A magia épica responde ao chamado, a Botânica funde a terra em aço, e o cursium escorre das armaduras amaldiçoadas."],
    6: ["As canções de taverna já falam desta companhia. Armas de fusão, lâminas únicas e feitiços lendários deixam de ser boato.",
        "Na cidade afundada, &9Scylla&7 comanda as tempestades, e só o coração dela abre o caminho para o End."],
    7: ["O sétimo selo cai, e o vazio entre as estrelas finalmente responde. O &5End&7 está aberto.",
        "Mas o dragão que o guarda já não é o das histórias antigas: o Stellarity o tornou mais cruel."],
    8: ["Sete corações forjados e devorados. Nenhuma companhia chegou tão longe.",
        "Resta apenas a pedra viva que espera nas ilhas do End. Depois dela, a crônica termina."],
}


def trails_intro(t):
    return _TIER_LORE[t]


# ---------- Tier I ----------
tier_chapter(1, [
    ('create', 'create:cogwheel', [
        ('andesite', 'Liga de Andesito', [item('create:andesite_alloy', 16)], D(
            ["Todo engenho começa num metal humilde: andesito e ferro, amassados até virarem liga.",
             "Sem ela, nenhuma engrenagem do reino gira."],
            ["Junte &616 Ligas de Andesito&r (andesito + pepitas de ferro ou de zinco). Ela também entra no Coração II."]), [give('create:cogwheel', 8)]),
        ('mixer', 'O Mixer', [item('create:mechanical_mixer')], D(
            ["O primeiro coração não pede fogo, só paciência: um batedor girando sobre uma bacia até que tudo vire uma coisa só."],
            ["Construa um &6Mechanical Mixer&r. O Coração II é forjado nele, sobre uma &6Basin&r, sem calor."],
            ["Ele precisa de força rotacional: uma roda d'água ou um moinho de vento bastam."]), [xp(150)]),
        ('bussola', 'A Bússola da Forja', [item(f'{H}:boss_compass')], D(
            ["Os cartógrafos da Forja descobriram que todo grande inimigo deixa um rastro no mundo, como ferro deixa ferrugem.",
             "Uma agulha de mythril, magnetizada no batedor de um mixer, aprende a seguir esse rastro. Só precisa saber de quem."],
            ["1. No &6Mechanical Mixer&r (sem calor), misture: bússola, 2 mythril, 4 chapas de ferro, 2 ligas de andesito,",
             "&f4 redstone, 2 fragmentos de ametista e 1 pérola do End.",
             "2. Use a bússola sem sintonia: ela diz qual é o &cpróximo boss da campanha&r e com o quê sintonizá-la.",
             "3. Sintonize no &6Create&r: um &6Deployer&r segurando o ingrediente do boss, sobre a bússola num depot ou esteira.",
             "&fPara os bosses do Tier I, o &6Mixer&f (sem calor) também sintoniza: bússola + ingrediente. Tudo está no EMI.",
             "4. Use a bússola sintonizada: a agulha aponta o covil (estrutura) ou as terras (bioma) do boss.",
             "&fSe o boss só aparece por invocação, o encanto se desfaz num &6livro&f com o ritual."],
            ["Ela serve para os 8 bosses da campanha e para os bosses opcionais. Pode ser ressintonizada à vontade.",
             "Se o rastro estiver em outra dimensão, a agulha gira sem rumo e avisa onde procurar."]), [xp(250)]),
    ]),
    ('botania', 'botania:lexicon', [
        ('lexicon', 'Lexica Botania', [item('botania:lexicon')], D(
            ["As flores deste mundo guardam mais poder do que parece. Os botânicos escreveram tudo num único livro, e o livro conversa com quem o lê."],
            ["Faça o &aLexica Botania&r (livro + qualquer muda de árvore)."]), [xp(80)]),
        ('pool', 'Mana', [item('botania:mana_pool')], D(
            ["A mana é a seiva invisível do mundo. As flores a colhem, as piscinas a guardam."],
            ["Construa uma &bMana Pool&r. Com ela cheia e uma &aPure Daisy&r por perto, o caminho até o &bManasteel&r está aberto."],
            ["O guia da Botânica, em Guias dos Mods, explica cada flor geradora."]), [xp(120)]),
        ('manasteel', 'Manasteel', [item('botania:manasteel_ingot', 4)], D(
            ["Ferro mergulhado em mana sai mais leve, mais duro e levemente azul."],
            ["Junte &b4 Lingotes de Manasteel&r (ferro jogado numa Mana Pool cheia). Ingrediente do Coração II."]), [xp(150)]),
    ]),
    ('magia', 'irons_spellbooks:scroll', [
        ('mesa', 'Mesa de Inscrição', [item('irons_spellbooks:inscription_table')], D(
            ["Feitiço que não é escrito se perde no vento. Os magos registram cada encantamento em pergaminho, numa mesa só deles."],
            ["Construa uma &bMesa de Inscrição&r (Iron's Spells) e aprenda a escrever pergaminhos."]), [xp(80)]),
        ('tinta', 'Tinta Comum', [item('irons_spellbooks:common_ink')], D(
            ["A tinta comum é o primeiro degrau dos escribas arcanos: suficiente para feitiços simples, e para selar um coração."],
            ["Prepare uma &7Tinta Comum&r. Ingrediente do Coração II."],
            ["Neste tier só as magias comuns respondem."]), [xp(120)]),
        ('prata', 'Prata do Ocultismo', [item('occultism:silver_ingot', 4)], D(
            ["Os ocultistas dizem que a prata é o único metal que os espíritos respeitam. Sem ela, nenhum círculo de ritual se fecha."],
            ["Junte &f4 Lingotes de Prata&r do Occultism. Ingrediente do Coração II."]), [xp(120)]),
    ]),
    ('mundo', 'dwarfs_tyranny:mythril_ingot', [
        ('mythril', 'Mythril dos Anões', [item('dwarfs_tyranny:mythril_ingot', 2)], D(
            ["Os anões cavaram fundo demais e encontraram o mythril. Depois, encontraram a morte.",
             "Suas fortalezas ainda guardam o minério, e os mortos ainda guardam as fortalezas."],
            ["Funda &b2 Lingotes de Mythril&r com o minério das fortalezas anãs. Ingrediente do Coração II."]), [xp(150)]),
        ('faccao', 'Escolha seu lado', [check()], D(
            ["A noite tem três bandeiras: os vampiros, os caçadores que os perseguem e os lobisomens que não obedecem a ninguém.",
             "Todo coração exige um juramento."],
            ["Jure lealdade a uma facção e consiga um item dela: &cpresa de vampiro&r, &ecoração humano&r (caçador) ou &6dente de lobisomem&r. Ele entra no Coração II."]), [xp(100)]),
        ('torta', 'Torta de Maçã', [item('farmersdelight:apple_pie')], D(
            ["Até o coração de um rei precisa de um toque de cozinha. As cozinheiras do reino juram que torta de maçã acalma o sangue."],
            ["Asse uma &6Torta de Maçã&r (Farmer's Delight). Ingrediente do Coração II."]), [give('minecraft:bread', 8)]),
    ]),
], ('boss', 'O Colosso Ferroso', [kill('mowziesmobs:ferrous_wroughtnaut')], D(
    ["Sob a terra há salas trancadas por portas de ferro. Em cada uma, uma armadura vazia segura um machado do tamanho de uma porta.",
     "Ninguém lembra quem a vestia. Ela só lembra de guardar."],
    ["Encontre a &6Câmara Forjada&r, derrote o &eColosso Ferroso&r e pegue o &cCoração do Colosso Ferroso&r."],
    ["Golpes de frente não fazem nada: quando o machado cravar no chão, ataquem pelas costas. Escudo e espaço para correr."])),
    ([item(f'{H}:tier_heart_2')], D(
        ["Tudo o que a companhia aprendeu cabe numa bacia: o metal dos anões, a mana das flores, a tinta dos magos e o ferro vivo de um colosso."],
        ["No &6Mechanical Mixer&r (sem calor), forje o &cCoração do Tier II&r com:",
         "Coração do Colosso Ferroso, liga de andesito, mythril, manasteel, tinta comum, prata do Occultism, item de facção e torta de maçã."],
        ["Quantidades exatas no EMI."])))

# ---------- Tier II ----------
tier_chapter(2, [
    ('create', 'create:brass_ingot', [
        ('latao', 'Latão', [item('create:brass_ingot', 16)], D(
            ["Cobre e zinco, aquecidos juntos, viram latão: o metal dourado das máquinas de precisão."],
            ["Junte &616 Lingotes de Latão&r: misture cobre e zinco no &6Mixer&r sobre uma Basin aquecida por um &6Blaze Burner&r."]), [xp(150)]),
        ('mecanismo', 'Precision Mechanism', [item('create:precision_mechanism', 2)], D(
            ["Um mecanismo de precisão não sai de uma bancada: passa por várias mãos mecânicas, uma etapa de cada vez."],
            ["Monte &62 Precision Mechanisms&r, a primeira linha de montagem sequencial da oficina."],
            ["As etapas da montagem aparecem no EMI."]), [xp(200)]),
        ('crafter', 'Mechanical Crafter', [item('create:mechanical_crafter', 9)], D(
            ["Nove artesãos de ferro trabalhando em uníssono: assim nascem as peças que nenhuma mão sozinha consegue montar."],
            ["Construa &69 Mechanical Crafters&r e monte-os em grade 3x3. O Coração III e os equipamentos avançados nascem aqui."]), [xp(200)]),
    ]),
    ('botania', 'botania:runic_altar', [
        ('altar', 'Altar Rúnico', [item('botania:runic_altar')], D(
            ["As runas são a gramática da Botânica: cada uma guarda um elemento, uma estação ou um pecado."],
            ["Construa um &bAltar Rúnico&r."]), [xp(150)]),
        ('runa', 'Uma Runa', [item('botania:rune_water')], D(
            ["Água, fogo, terra ou ar: o coração não escolhe, só exige que a runa seja verdadeira."],
            ["Grave uma &bRuna da Água&r no Altar Rúnico. Na receita do Coração III, qualquer runa serve."]), [xp(150)]),
    ]),
    ('magia', 'irons_spellbooks:uncommon_ink', [
        ('tinta', 'Tinta Incomum', [item('irons_spellbooks:uncommon_ink')], D(
            ["Com o segundo selo rompido, a mão do escriba firma, e a tinta incomum já não borra no pergaminho."],
            ["Prepare uma &aTinta Incomum&r. Ingrediente do Coração III."],
            ["As magias incomuns respondem a partir deste tier."]), [xp(150)]),
        ('gema', 'Gema Sintonizada', [item('occultism:spirit_attuned_gem')], D(
            ["Uma gema que passa tempo demais perto dos mortos aprende a ouvi-los."],
            ["Consiga uma &5Gema Sintonizada&r (Spirit Attuned Gem) do Occultism. Ingrediente do Coração III."]), [xp(150)]),
    ]),
    ('mundo', 'born_in_chaos_v1:dark_metal_ingot', [
        ('metal', 'Metal Sombrio', [item('born_in_chaos_v1:dark_metal_ingot', 2)], D(
            ["As criaturas do Caos carregam no corpo um metal escuro que nenhuma mina produz."],
            ["Junte &82 Lingotes de Metal Sombrio&r, arrancados das criaturas da noite (Born in Chaos). Ingrediente do Coração III."]), [xp(150)]),
        ('eco', 'Eco do Cemitério de Navios', [item('aquamirae:ship_graveyard_echo')], D(
            ["No mar gelado, os navios afundados não descansam. Seus ecos ficam presos na água, esperando quem os recolha."],
            ["Consiga um &bEco do Cemitério de Navios&r nos mares gelados (Aquamirae). Ingrediente do Coração III."]), [xp(200)]),
        ('orquidea', 'A Rainha das Orquídeas', [item('oddities:orchid_queen_carapace', 2)], D(
            ["No fundo das matas floresce um santuário que ninguém plantou. Dizem que a flor do centro tem uma rainha, e que ela não gosta de visitas.",
             "Ofereça ao altar um Coração de Orquídea (ouro, ametista, um diamante e as duas orquídeas gigantes do santuário) e ela desperta."],
            ["Derrote a &dRainha das Orquídeas&r (Bosses Oddities) e junte &d2 Carapaças da Rainha&r. Ingrediente do Coração III."],
            ["A Bússola da Forja encontra o santuário. Ela fica mais rápida e mais forte na metade da vida e de novo perto do fim."]), [xp(300)]),
    ]),
], ('boss', 'O Fantasma da Capitã Cornelia', [kill('aquamirae:captain_cornelia')], D(
    ["A &bCapitã Cornelia&7 afundou com o navio, mas nunca abandonou o posto.",
     "Nos mares gelados, sua tripulação de afogados ainda rema ao som da voz dela."],
    ["Derrote o fantasma da &bCapitã Cornelia&r (Aquamirae) e pegue o &cCoração da Cornelia&r."],
    ["Ela assombra os mares de gelo: levem algo para respirar debaixo d'água."])),
    ([item(f'{H}:tier_heart_3')], D(
        ["Desta vez o coração é grande demais para uma bacia. Nove braços de ferro o montam, peça por peça."],
        ["No &6Mechanical Crafter&r, forje o &cCoração do Tier III&r com:",
         "Coração da Cornelia, latão, precision mechanism, runas, tinta incomum, gema sintonizada, metal sombrio, frasco do sangue do Último da Vigília, eco do cemitério e item de facção II."],
        ["Quantidades exatas no EMI."])),
    elixir=('elixir', 'Elixir Purificador I', [item(f'{H}:purifying_elixir_1')], D(
        ["O Coração II assenta mal no estômago. Os alquimistas chamam isso de &cIndigestão&7, e riem, até que acontece com eles."],
        ["No &6Suporte de Poções&r, prepare o &bElixir Purificador I&r: Poção Estranha + garrafa de mel.",
         "Cura a &cIndigestão&f de quem comeu o Coração II."])))

# ---------- Tier III ----------
tier_chapter(3, [
    ('create', 'create:deployer', [
        ('deployer', 'Deployers', [item('create:deployer', 4)], D(
            ["Daqui em diante, os corações são montados como relógios: peça após peça, numa esteira que não perdoa erro."],
            ["Construa &64 Deployers&r. A partir de agora os corações são forjados em &6Sequenced Assembly&r."]), [xp(200)]),
        ('spout', 'Spout', [item('create:spout')], D(
            ["Há ingredientes que não se seguram com a mão. O spout derrama, gota a gota, o que o coração precisa beber."],
            ["Construa um &6Spout&r. A experiência líquida entra no Coração IV por ele."]), [xp(200)]),
        ('xp', 'Experiência Líquida', [item('create_enchantment_industry:experience_bucket')], D(
            ["Os encantadores mecânicos aprenderam a destilar a própria experiência. Ela escorre dourada e morna."],
            ["Encha um &6Balde de Experiência Líquida&r (Create: Enchantment Industry). Ingrediente do Coração IV."]), [xp(250)]),
    ]),
    ('botania', 'botania:elementium_ingot', [
        ('elementium', 'Elementium', [item('botania:elementium_ingot', 2)], D(
            ["Os elfos de Alfheim não conversam com estranhos, mas negociam. Entregue-lhes manasteel pelo portal, e eles devolvem elementium."],
            ["Abra o &dPortal dos Elfos&r e troque manasteel por &d2 Lingotes de Elementium&r. Ingrediente do Coração IV."]), [xp(250)]),
    ]),
    ('magia', 'irons_spellbooks:rare_ink', [
        ('tinta', 'Tinta Rara', [item('irons_spellbooks:rare_ink')], D(
            ["A tinta rara brilha no escuro, e só obedece a quem já rompeu o terceiro selo."],
            ["Prepare uma &9Tinta Rara&r. Ingrediente do Coração IV."],
            ["As magias raras respondem a partir deste tier."]), [xp(200)]),
        ('iesnium', 'Iesnium', [item('occultism:iesnium_ingot', 2)], D(
            ["O iesnium não aparece a olhos vivos. Só os espíritos mineradores, presos em seus anéis, sabem onde ele dorme."],
            ["Junte &b2 Lingotes de Iesnium&r com a ajuda de espíritos mineradores (Occultism). Ingrediente do Coração IV."]), [xp(250)]),
    ]),
    ('mundo', 'cataclysm:ancient_metal_ingot', [
        ('metal', 'Metal Antigo', [item('cataclysm:ancient_metal_ingot', 2)], D(
            ["O metal das civilizações esquecidas resiste ao martelo. Só cede ao calor."],
            ["Junte &62 Lingotes de Metal Antigo&r (Cataclysm); neste mundo eles só saem do &6Mixer aquecido&r. Ingrediente do Coração IV."]), [xp(250)]),
    ]),
], ('boss', 'O Rei Morto', [kill('irons_spellbooks:dead_king')], D(
    ["Nas &8Catacumbas&7, um rei se deitou para morrer e mudou de ideia.",
     "Seus servos ainda guardam a cripta, e ele ainda conjura como em vida."],
    ["Derrote o &eRei Morto&r (Iron's Spells) e pegue o &cCoração do Rei Morto&r."])),
    ([item(f'{H}:tier_heart_4')], D(
        ["Primeira montagem em sequência: o coração percorre a esteira, recebe cada ingrediente e sai prensado e quente."],
        ["Em &6Sequenced Assembly&r, forje o &cCoração do Tier IV&r com:",
         "Coração do Rei Morto + elementium, tinta rara, metal antigo, iesnium, item de facção III, experiência líquida (pelo spout), frasco do sangue do Sino dos Afogados e prensa."],
        ["A ordem exata das etapas está no EMI."])),
    elixir=('elixir', 'Elixir Purificador II', [item(f'{H}:purifying_elixir_2')], D(
        ["O Coração III deixa as veias rígidas, quase metálicas. Os alquimistas chamam isso de &cCoração de Latão&7."],
        ["No &6Suporte de Poções&r: &bElixir Purificador I&r + maçã dourada.",
         "Cura também o &cCoração de Latão&f (Coração III)."])))

# ---------- Tier IV ----------
tier_chapter(4, [
    ('create', 'create:blaze_burner', [
        ('nether', 'O Nether, enfim', [dim('minecraft:the_nether')], D(
            ["Com o quarto selo rompido, o &6Ar Escaldante&7 se cala. Pela primeira vez se respira no Nether sem sentir as entranhas cozinharem."],
            ["Entre no &cNether&r."]), [xp(300)]),
        ('blaze', 'Blaze Burner', [item('create:blaze_burner')], D(
            ["Um blaze preso numa gaiola de metal arde mais forte que qualquer forno, e sem reclamar."],
            ["Construa um &6Blaze Burner&r. O calor superaquecido é a única forma de fazer netherite neste mundo."]), [xp(300)]),
        ('netherite', 'Netherite pelo Create', [item('minecraft:netherite_ingot')], D(
            ["A netherite não se funde em forno comum. Exige o calor branco de um blaze bem alimentado."],
            ["Faça um &8Lingote de Netherite&r no &6Mixer superaquecido&r: 4 sucatas de netherite + 4 ouro."],
            ["Para superaquecer, alimente o Blaze Burner com um Blaze Cake."]), [xp(400)]),
    ]),
    ('magia', 'occultism:afrit_essence', [
        ('afrit', 'Essência de Afrit', [item('occultism:afrit_essence')], D(
            ["O Afrit é um gênio de fogo e orgulho. Chamá-lo é fácil; sobreviver à conversa, nem tanto."],
            ["Obtenha &cEssência de Afrit&r com o ritual de invocação do Afrit (Occultism). Ingrediente do Coração V."],
            ["Faça o ritual longe de casa e bem armado."]), [xp(300)]),
        ('tinta', 'Tinta Épica', [item('irons_spellbooks:epic_ink')], D(
            ["A tinta épica é feita para feitiços que mudam a paisagem. Ainda não é hora de usá-los, mas já é hora de prepará-la."],
            ["Prepare uma &5Tinta Épica&r. Ingrediente do Coração V."],
            ["As magias épicas só respondem no Tier V."]), [xp(300)]),
    ]),
    ('mundo', 'cataclysm:ignitium_ingot', [
        ('ignis', 'Ignis', [kill('cataclysm:ignis')], D(
            ["Ignis foi cavaleiro antes de virar chama. Hoje guarda sua fortaleza em brasa e o ignitium que nela se forja."],
            ["Derrote &6Ignis&r (Cataclysm)."]), [xp(600)]),
        ('ignitium', 'Ignitium', [item('cataclysm:ignitium_ingot')], D(
            ["O ignitium nasce da essência de Ignis, e só aceita o calor mais bravo."],
            ["Faça um &6Lingote de Ignitium&r no &6Mixer superaquecido&r. Ingrediente do Coração V."]), [xp(300)]),
        ('frostmaw', 'O Frostmaw', [kill('mowziesmobs:frostmaw')], D(
            ["Nas planícies de gelo dorme o Frostmaw. Acordá-lo é fácil; fazê-lo voltar a dormir custa caro."],
            ["Derrote o &bFrostmaw&r (Mowzie's Mobs). O &bcristal de gelo&r dele é ingrediente do Coração V."]), [xp(500)]),
        ('krampus', 'Chifre do Krampus', [item('born_in_chaos_v1:krampus_horn')], D(
            ["No inverno, o Krampus vem cobrar os que se comportaram mal. Nesta companhia, ninguém se comportou."],
            ["Consiga um &cChifre do Krampus&r (Born in Chaos); ele aparece no inverno. Ingrediente do Coração V."]), [xp(300)]),
        ('infernum', 'Infernum', [item('mythsandlegends:infernum_ingot')], D(
            ["Os mitos falam de um metal que só se deixa forjar no coração do fogo."],
            ["Faça um &cLingote de Infernum&r (Myths & Legends) no calor superaquecido. Ingrediente do Coração V."]), [xp(300)]),
        ('minotauro', 'O Campeão do Labirinto', [item('comamigos_balance:minotaur_heart')], D(
            ["Sob o mar há ruínas que descem para um mundo à parte: um labirinto de pedra, catacumbas e uma forja esquecida.",
             "No centro espera o campeão, o Minotauro, que derruba portas como quem abre cortinas."],
            ["Encontre o portal numa ruína submarina, atravesse o Labirinto (Asterion) e derrote o &6Minotauro&r. O &6Coração do Minotauro&r é ingrediente do Coração V."],
            ["Um Mecanismo de Antikythera (coração do mar, fragmentos de eco, conchas de náutilo e bússola) aponta o portal e, lá dentro, o próximo passo."]), [xp(600)]),
    ]),
], ('boss', 'O Wither', [kill('minecraft:wither')], D(
    ["O &8Wither&7 não nasce: é invocado, por tolos ou por heróis. A companhia terá de ser as duas coisas.",
     "Neste mundo ele voltou mais forte, com novos golpes e nenhuma piedade."],
    ["Invoque e derrote o &8Wither&r (Wither Reincarnated) e pegue o &cCoração do Wither&r."],
    ["Invoquem longe da base: três crânios de wither sobre areia das almas em forma de T."])),
    ([item(f'{H}:tier_heart_5')], D(
        ["Fogo de gênio, gelo de fera e o sangue negro do Wither: o quinto coração já nasce de mau humor."],
        ["Em &6Sequenced Assembly&r, forje o &cCoração do Tier V&r com:",
         "Coração do Wither + netherite, essência de afrit, ignitium, tinta épica, chifre do Krampus, cristal de gelo do Frostmaw, infernum, Coração do Minotauro, frasco do sangue do Inverno Cativo e prensa."],
        ["A ordem exata das etapas está no EMI."])),
    elixir=('elixir', 'Elixir Purificador III', [item(f'{H}:purifying_elixir_3')], D(
        ["O Coração IV aquece o sangue até borbulhar: a &cFebre de Magma&7."],
        ["No &6Suporte de Poções&r: &bElixir Purificador II&r + osso congelado (Iron's Spells).",
         "Cura também a &cFebre de Magma&f (Coração IV)."])))

# ---------- Tier V ----------
tier_chapter(5, [
    ('botania', 'botania:terrasteel_ingot', [
        ('terra', 'Terrasteel', [item('botania:terrasteel_ingot')], D(
            ["A placa terrestre recebe três tesouros da mana e devolve uma coisa só: terrasteel, verde como floresta velha."],
            ["Forje um &aLingote de Terrasteel&r na &aPlaca Terrestre&r (Terrestrial Agglomeration Plate) com manasteel, diamante de mana e pérola de mana. Ingrediente do Coração VI."]), [xp(400)]),
        ('gaia', 'Guardião de Gaia', [kill('botania:doppleganger')], D(
            ["Quem domina a Botânica cedo ou tarde é desafiado por ela. O Guardião de Gaia veste o rosto de quem o chama."],
            ["Derrote o &aGuardião de Gaia&r (Botania). Opcional agora, essencial no Tier VI: os espíritos dele viram o lingote de Gaia."],
            ["O ritual de invocação está no guia da Botânica, em Guias dos Mods."]), [xp(800)]),
    ]),
    ('magia', 'occultism:marid_essence', [
        ('marid', 'Essência de Marid', [item('occultism:marid_essence')], D(
            ["O Marid é o mais forte dos espíritos que um ocultista ousa chamar. Invocá-lo é apostar a própria alma."],
            ["Obtenha &bEssência de Marid&r com o ritual do Marid (Occultism). Ingrediente do Coração VI."]), [xp(400)]),
    ]),
    ('mundo', 'iceandfire:dragonsteel_fire_ingot', [
        ('dragao', 'Um Dragão Adulto', [check()], D(
            ["Fogo, gelo ou raio: os dragões adultos não dividem o céu com ninguém, e guardam tesouros do tamanho de montanhas."],
            ["Derrote um &cdragão adulto&r de qualquer elemento (Ice and Fire). Qualquer coração de dragão serve na receita."]), [xp(800)]),
        ('dragonsteel', 'Aço de Dragão', [check()], D(
            ["O aço de dragão nasce numa forja alimentada pelo sopro de um dragão, de boa vontade ou não."],
            ["Forje &6Aço de Dragão&r de qualquer elemento numa forja de dragão. Ingrediente do Coração VI."]), [xp(400)]),
        ('maledictus', 'Maledictus', [kill('cataclysm:maledictus')], D(
            ["Maledictus foi guerreiro antes de ser maldição. O cursium escorre da armadura dele como sangue."],
            ["Derrote o &5Maledictus&r (Cataclysm)."]), [xp(800)]),
        ('cursium', 'Cursium', [item('cataclysm:cursium_ingot')], D(
            ["O metal maldito precisa de calor para esquecer a quem pertenceu."],
            ["Faça um &5Lingote de Cursium&r no &6Mixer aquecido&r. Ingrediente do Coração VI."]), [xp(400)]),
    ]),
], ('boss', 'O Dragão', [check()], D(
    ["Nenhum coração do reino bate mais forte que o de um dragão adulto.",
     "Os campeões de Heartforge vão buscá-lo onde ele estiver: nos picos de gelo, nos ninhos de fogo ou entre as nuvens de tempestade."],
    ["Derrote um dragão adulto (fogo, gelo ou raio) de Ice and Fire. O coração dele é a base do Coração VI."])),
    ([item(f'{H}:tier_heart_6')], D(
        ["Um coração de dragão nunca para de bater; a esteira só o convence a bater no ritmo da companhia."],
        ["Em &6Sequenced Assembly&r, forje o &cCoração do Tier VI&r com:",
         "coração de dragão + terrasteel, essência de marid, cursium, aço de dragão, tinta épica, frasco do sangue da Fome de Palha e prensa."],
        ["A ordem exata das etapas está no EMI."])),
    elixir=('elixir', 'Elixir Purificador IV', [item(f'{H}:purifying_elixir_4')], D(
        ["O Coração V faz o sangue secar nas veias: o &cSangue Murcho&7."],
        ["No &6Suporte de Poções&r: &bElixir Purificador III&r + lágrima de ghast.",
         "Cura também o &cSangue Murcho&f (Coração V)."])))

# ---------- Tier VI ----------
tier_chapter(6, [
    ('botania', 'botania:gaia_ingot', [
        ('gaia', 'Lingote de Gaia', [item('botania:gaia_ingot')], D(
            ["O espírito do Guardião, preso num lingote, ainda pulsa como raiz viva."],
            ["Forje um &aLingote de Gaia&r com os espíritos de Gaia deixados pelo Guardião. Ingrediente do Coração VII."]), [xp(600)]),
    ]),
    ('magia', 'irons_spellbooks:legendary_ink', [
        ('tinta', 'Tinta Lendária', [item('irons_spellbooks:legendary_ink')], D(
            ["A tinta lendária queima o pergaminho se a mão hesitar. Com ela se escrevem os feitiços que viram canção."],
            ["Prepare uma &6Tinta Lendária&r. Ingrediente do Coração VII."],
            ["As magias lendárias respondem a partir deste tier."]), [xp(600)]),
    ]),
    ('mundo', 'cataclysm:essence_of_the_storm', [
        ('leviathan', 'O Leviatã', [kill('cataclysm:the_leviathan')], D(
            ["No abismo vive o Leviatã. Dizem que ele não caça: só espera que a fome traga alguém até ele."],
            ["Derrote &9o Leviatã&r (Cataclysm). Ele guarda o &9Sacrifício Abissal&r."]), [xp(1000)]),
        ('sacrificio', 'Sacrifício Abissal', [item('cataclysm:abyssal_sacrifice')], D(
            ["Uma oferenda feita no fundo do mar e paga com o sangue do Leviatã."],
            ["Consiga um &9Sacrifício Abissal&r. Ingrediente do Coração VII."]), [xp(500)]),
        ('tempestade', 'Essência da Tempestade', [item('cataclysm:essence_of_the_storm')], D(
            ["A tempestade tem dona. Arrancar-lhe a essência é tirar a coroa de Scylla."],
            ["Consiga uma &bEssência da Tempestade&r, arrancada de Scylla (Cataclysm). Ingrediente do Coração VII."]), [xp(500)]),
        ('estrela', 'Estrela do Nether', [item('minecraft:nether_star')], D(
            ["O Wither volta sempre que alguém é tolo o bastante para chamá-lo. Desta vez, a companhia só quer a estrela."],
            ["Consiga uma &fEstrela do Nether&r derrotando mais um Wither. Ingrediente do Coração VII."],
            ["Guardem uma segunda estrela: o último Elixir Purificador também pede uma."]), [xp(400)]),
    ]),
], ('boss', 'Scylla', [kill('cataclysm:scylla')], D(
    ["Na cidade afundada, &9Scylla&7 dá ordens às tempestades. Os raios caem onde ela aponta."],
    ["Derrote &9Scylla&r (Cataclysm) e pegue o &cCoração de Scylla&r."])),
    ([item(f'{H}:tier_heart_7')], D(
        ["O sétimo coração é feito de tempestade, abismo e raiz. Quem o comer vai ouvir o mar dentro dos pulmões."],
        ["Em &6Sequenced Assembly&r, forje o &cCoração do Tier VII&r com:",
         "Coração de Scylla + lingote de Gaia, tinta lendária, essência da tempestade, sacrifício abissal, estrela do Nether, frasco do sangue do Rei da Última Gota e prensa."],
        ["A ordem exata das etapas está no EMI."])),
    elixir=('elixir', 'Elixir Purificador V', [item(f'{H}:purifying_elixir_5')], D(
        ["O Coração VI pesa como escama: o &cPeso do Dragão&7 curva as costas de quem o carrega."],
        ["No &6Suporte de Poções&r: &bElixir Purificador IV&r + ambrosia (Ice and Fire).",
         "Cura também o &cPeso do Dragão&f (Coração VI)."])))

# ---------- Tier VII ----------
tier_chapter(7, [
    ('end', 'minecraft:end_stone', [
        ('end', 'O End', [dim('minecraft:the_end')], D(
            ["A porta que nunca respondeu finalmente se abre. Do outro lado, só o vazio, o silêncio e ilhas que flutuam sobre o nada."],
            ["Entre no &5End&r."]), [xp(800)]),
        ('sopro', 'Sopro do Dragão', [item('minecraft:dragon_breath')], D(
            ["O sopro do dragão é veneno e é tinta: tudo depende de quem segura a garrafa."],
            ["Recolha &5Sopro do Dragão&r numa garrafa de vidro. Ingrediente do Coração VIII."]), [xp(600)]),
        ('guardiao', 'Guardião do Ender', [kill('cataclysm:ender_guardian')], D(
            ["Numa fortaleza das ilhas, o Guardião do Ender protege um núcleo que pulsa no ritmo do vazio."],
            ["Derrote o &5Guardião do Ender&r (Cataclysm). O &5Núcleo do Vazio&r está com ele."]), [xp(1200)]),
        ('nucleo', 'Núcleo do Vazio', [item('cataclysm:void_core')], D(
            ["Um pedaço do nada, preso numa casca. Segurá-lo dá frio nos ossos."],
            ["Consiga um &5Núcleo do Vazio&r. Ingrediente do Coração VIII."]), [xp(600)]),
    ]),
    ('magia', 'irons_spellbooks:dragonskin', [
        ('pele', 'Pele de Dragão', [item('irons_spellbooks:dragonskin')], D(
            ["Só a pele do Dragão do Fim aguenta o peso dos feitiços mais altos sem rasgar."],
            ["Consiga &5Pele de Dragão&r (Iron's Spells); ela cai do Dragão do Fim. Ingrediente do Coração VIII."]), [xp(600)]),
        ('anel', 'Anel do Doppelganger', [item('darkdoppelganger:doppelganger_ring')], D(
            ["O Doppelganger Sombrio luta com o rosto e as armas de quem o encara. Vencê-lo é, literalmente, vencer a si mesmo."],
            ["Derrote o &8Doppelganger Sombrio&r e pegue o &8Anel do Doppelganger&r. Ingrediente do Coração VIII."]), [xp(1000)]),
        ('cabeca', 'Vontade Ancestral', [adv('botania:challenge/gaia_guardian_hardmode')], D(
            ["Na segunda vez, o Guardião de Gaia não perdoa. Quem o vence leva consigo a vontade de um dos seis antigos irmãos."],
            ["Derrote o &aGuardião de Gaia II&r (ritual com Pedaço de Gaia, Botania). Ele sempre deixa uma &aVontade Ancestral&r",
             "(Ahrim, Dharok, Guthan, Torag, Verac ou Karil): qualquer uma serve como ingrediente do Coração VIII."]), [xp(1000)]),
    ]),
], ('boss', 'O Dragão do Fim', [kill('minecraft:ender_dragon')], D(
    ["O Dragão do Fim das histórias antigas era só um aviso. Este, reforçado pelo Stellarity, é a lição."],
    ["Derrote o &5Dragão do Fim&r e pegue o &cCoração do Dragão do Fim&r."])),
    ([item(f'{H}:tier_heart_8')], D(
        ["O último coração forjado. Depois dele não há mais selos, só o que espera nas ilhas."],
        ["Em &6Sequenced Assembly&r, forje o &cCoração do Tier VIII&r com:",
         "Coração do Dragão do Fim + sopro do dragão, pele de dragão, núcleo do vazio, anel do Doppelganger, uma Vontade Ancestral (qualquer), um frasco do sangue do Peso do Céu e prensa."],
        ["A ordem exata das etapas está no EMI."])),
    elixir=('elixir', 'Elixir Purificador VI', [item(f'{H}:purifying_elixir_6')], D(
        ["O Coração VII enche o peito de água salgada: os &cPulmões Afogados&7."],
        ["No &6Suporte de Poções&r: &bElixir Purificador V&r + coração do mar.",
         "Cura também os &cPulmões Afogados&f (Coração VII)."])))


# ---------- Tier VIII ----------
def final_extra(c, xmax):
    c.q('pedra', 'O Que Dormia na Pedra', xmax + 2, -1.8, [kill(f'{H}:o_que_dormia_na_pedra')], D(
        ["O Obsidilith nunca foi um guardião. Era uma tampa. Quando ele cai, a pedra se abre, e o que estava dentro olha para fora pela primeira vez."],
        ["Derrote &5O Que Dormia na Pedra&r. Ela acorda ali mesmo, assim que o Obsidilith cai: não vão embora, e não cheguem feridos.",
         "Onde ela morre fica uma &6rachadura&r. Ela não se fecha."],
        ["O olhar dela queima e anda devagar: pedra grossa o segura. O que construírem contra ela, ela atira de volta.",
         "Ela engole quem foge para longe. Fiquem espalhados, mas nunca sozinhos."]), [xp(4000)], deps=['boss'], shape='diamond', size=1.5)
    c.q('forja', 'A Forja de Corações', xmax + 4, -1.8, [kill(f'{H}:a_forja_de_coracoes')], D(
        ["Todo coração que esta companhia comeu foi batido na mesma bigorna. Ela ainda está acesa, e ouviu vocês chegarem."],
        ["Atravessem a &6rachadura&r e derrotem &cA Forja de Corações&r. É o fim da crônica: a vitória da companhia."],
        ["Ela aprende o que mais a fere, e o metal endurece contra aquilo: levem lâmina, flecha, feitiço e peso, e revezem.",
         "Quando o coração dela acelera sem parar, batam todos juntos: só assim ela perde o compasso. Lá dentro nada se constrói e nada se quebra."]), [xp(6000)], deps=['pedra'], shape='diamond', size=2.0)
    c.q('vitoria', 'Vitória', xmax + 6, -1.8, [adv(f'{H}:tier/victory')], D(
        ["A bigorna esfriou. Pela primeira vez em eras, a Forja de Corações se cala.",
         "Os cronistas vão gravar os nomes desta companhia nas paredes das fortalezas anãs, ao lado dos reis."],
        ["Calem a &cForja de Corações&r. Depois disso, a jornada está completa: &6parabéns à companhia!"]), [xp(10000)],
        deps=['forja'], shape='gear', size=2.0, icon='minecraft:dragon_egg')


tier_chapter(8, [
    ('final', 'minecraft:nether_star', [
        ('elixir7', 'Elixir Purificador VII', [item(f'{H}:purifying_elixir_7')], D(
            ["O último elixir é o mais fácil de explicar e o mais difícil de preparar: tudo o que veio antes, e uma estrela.",
             "Quem o bebe sai limpo de todos os corações que já comeu."],
            ["No &6Suporte de Poções&r: &bElixir Purificador VI&r + estrela do Nether.",
             "Cura o &cVazio Interior&f (Coração VIII) e todas as outras maldições."]), [xp(2000)]),
    ]),
], ('boss', 'O Obsidilith', [kill('bosses_of_mass_destruction:obsidilith')], D(
    ["Nas ilhas do End, uma pedra viva espera desde antes dos anões, antes dos dragões, antes dos selos.",
     "O &8Obsidilith&7 não guarda tesouro nenhum. Os antigos diziam que ele não guarda, tampa."],
    ["Derrote o &8Obsidilith&r (Bosses of Mass Destruction) no Tier VIII. Não é o fim: quando ele cai, a pedra se abre."],
    ["Bebam o Elixir Purificador VII antes da luta; maldição nenhuma deve entrar nessa briga."])),
    ([], []), extra=final_extra)

exec(open(os.path.join(HERE, 'gen_challenges.py'), encoding='utf8').read())   # the Desafios page

# ---------- optional boss hunts (trophy hearts), from bosses.json ----------
import json as _json
_BOSSES = _json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']
_ENTP = os.path.join(HERE, 'quests_ids', 'ids_entities.txt')
if os.path.exists(_ENTP):  # skip bosses whose entity is not in the pack (e.g. Ice and Fire's Dread Queen)
    _ENTS = set(open(_ENTP, encoding='utf8').read().split())
    _BOSSES = [b for b in _BOSSES if (b['entity'][0] if isinstance(b['entity'], list) else b['entity']) in _ENTS]
# One golden statue of each boss in the whole book: of the feats that would pay it, only the one asking for the most
# kills of that boss keeps it (the first one, on a tie).
_best = {}
for _c in CHAPTERS:
    for _q in _c.quests:
        for _r in _q["rewards"]:
            if "_kills" in _r:
                _e = _r["item"]["components"]["minecraft:block_entity_data"]["entity"]
                if _e not in _best or _r["_kills"] > _best[_e]["_kills"]:
                    _best[_e] = _r
for _c in CHAPTERS:
    for _q in _c.quests:
        _q["rewards"] = [_r for _r in _q["rewards"] if "_kills" not in _r
                         or _best[_r["item"]["components"]["minecraft:block_entity_data"]["entity"]] is _r]
for _r in _best.values():
    print('golden statue', _r["item"]["components"]["minecraft:block_entity_data"]["entity"], 'kills', _r.pop("_kills"))

for _c in CHAPTERS:
    if not _c.key.startswith('tier'):
        continue
    _t = int(_c.key[4:])
    # the five who were never laid to rest already have their own quests (rest_trail)
    _opt = [b for b in _BOSSES if b['tier'] == _t and not b.get('key') and b['id'] not in ('obsidilith_heart', 'pedra_heart', 'forja_heart') and b['id'] not in [f'{r[0]}_heart' for r in REST.values()]]
    for _k, _b in enumerate(_opt):
        _ent = _b['entity'][0] if isinstance(_b['entity'], list) else _b['entity']
        _item = _b.get('existing') or f"{H}:{_b['id']}"
        _c.q(f"hunt_{_b['id']}", f"Caçada: {_b['boss_pt']}", 2 + (_k % 6) * 1.6, getattr(_c, 'hunt_row', 6.0) + (_k // 6) * 1.6, [kill(_ent)],
             D(["Nem todo monstro do reino guarda um selo, mas todo monstro tem um coração.",
                "Os caçadores penduram esses corações como troféus. Os mais ousados os comem, e aprendem o que cada um dá e o que cada um tira."],
               [f"&7(Opcional)&r Derrote &e{_b['boss_pt']}&r e guarde o coração dele como troféu."],
               ["Todo boss deixa o próprio coração, comestível, com bênçãos e pragas próprias."]),
             [xp(250 * _t)], deps=['inicio'], shape='diamond', icon=_item)
        _c.quests[-1]['hide_dependency_lines'] = True

# ---------- mod guides ----------
exec(open(os.path.join(HERE, 'gen_mod_quests.py'), encoding='utf8').read())

# ---------- rewards: XP + loot bag (Comum .. Mítica) ----------
# Bags reward effort the game would not demand anyway:
#  - checkmark-only quests (read and click): a token 5 XP, no bag;
#  - quests ON the path (another quest depends on them) that are simple: XP only - they get done anyway;
#  - on the path but challenging: key boss, forging the heart, the elixir, or time-consuming (6+ tasks, 16+ items of
#    one kind, 10+ kills): a bag;
#  - OFF the path (marked optional, or nothing depends on them: side branches, boss hunts): a better bag.
# Rarity by kind and by the tier the quest sits in (columns = tier 0..8):
BAG_KEYS = ['comum', 'incomum', 'rara', 'epica', 'lendaria', 'mitica']
_C, _I_, _R, _E_, _L_, _M = range(6)
BAG_TABLE = {
    'path_long': [_C, _C, _C, _C, _I_, _I_, _I_, _R, _R],          # on the path, time-consuming
    'elixir':    [_C, _I_, _I_, _I_, _R, _R, _R, _E_, _E_],        # the tier's purifying elixir
    'side':      [_I_, _I_, _I_, _I_, _R, _R, _R, _E_, _E_],       # off the path
    'side_long': [_I_, _I_, _R, _R, _R, _E_, _E_, _L_, _L_],       # off the path and time-consuming
    'boss':      [_I_, _I_, _I_, _R, _R, _E_, _E_, _L_, _L_],      # kill a boss that is not the tier's key boss
    'key':       [_R, _R, _R, _R, _E_, _E_, _L_, _L_, _M],         # the campaign key boss of the tier
    'forge':     [_I_, _I_, _I_, _R, _R, _E_, _E_, _L_, _L_],      # forge the next Tier Heart
}
_BOSS_ENT = {}
for _b in _BOSSES:
    for _e in (_b['entity'] if isinstance(_b['entity'], list) else [_b['entity']]):
        _BOSS_ENT[_e] = _b
_KEY_IDS = {qid(f'quest:tier{_t}:boss'): _t for _t in range(1, 9)}
_FORGE_IDS = {qid(f'quest:tier{_t}:coracao'): _t for _t in range(1, 9)}
_ELIXIR_IDS = {qid(f'quest:tier{_t}:elixir'): _t for _t in range(1, 9)}
_NEEDED = {_d for _c in CHAPTERS for _q in _c.quests for _d in _q.get('dependencies', [])}
# items the campaign itself demands (trail ingredients, the forge): a guide quest asking for one of them is on the path
_PATH_ITEMS = {_x['item']['id'] for _c in CHAPTERS if _c.key.startswith('tier') for _q in _c.quests
               for _x in _q['tasks'] if _x['type'] == 'item'}


def _num(v):
    return int(str(getattr(v, 't', v)).rstrip('L')) if v is not None else 1


def _long(q):
    for _x in q['tasks']:
        if _x['type'] == 'item' and _num(_x.get('count')) >= 16:
            return True
        if _x['type'] == 'kill' and _num(_x.get('value')) >= 10:
            return True
    return len(q['tasks']) >= 6


_HUNT_IDS = {qid(f"quest:tier{_b['tier']}:hunt_{_b['id']}") for _b in _BOSSES}
_talent_quests = 0
_boss_paid = set()   # a boss kill pays the boss bag once: other chapters asking for the same kill are judged normally
_bag_count = {}
for _c in CHAPTERS:   # campaign chapters come first, so the campaign quest is the one paying for each boss
    if _c.key == 'desafios':
        continue   # challenges carry their own rewards
    _ct = int(_c.key[4:]) if _c.key.startswith('tier') else None
    for _q in _c.quests:
        if not _q['rewards']:
            continue   # tier gates
        _oid = _q['id']
        _t = _ct if _ct is not None else QUEST_TIER.get(_oid, 0)
        if all(_x['type'] == 'checkmark' for _x in _q['tasks']):
            _q['rewards'] = [{"id": _q['rewards'][0]['id'], **xp(5)}]
            continue
        _kills = [_x['entity'] for _x in _q['tasks'] if _x['type'] == 'kill']
        _off = bool(_q.get('optional')) or (_oid not in _NEEDED and not any(
            _x['type'] == 'item' and _x['item']['id'] in _PATH_ITEMS for _x in _q['tasks']))
        if _oid in _KEY_IDS:
            _kind = 'key'
            _boss_paid.update(_kills)
        elif _oid in _FORGE_IDS:
            _kind = 'forge'
        elif any((_k in _BOSS_ENT or _k in ('minecraft:wither', 'minecraft:ender_dragon')) and _k not in _boss_paid for _k in _kills):
            _kind = 'boss'
            _boss_paid.update(_kills)
        elif _oid in _ELIXIR_IDS:
            _kind = 'elixir'
        elif _off:
            _kind = 'side_long' if _long(_q) else 'side'
        elif _long(_q):
            _kind = 'path_long'
        else:
            _bag_count[(-1, 'path')] = _bag_count.get((-1, 'path'), 0) + 1
            continue   # simple step on the path: XP only
        _r = BAG_TABLE[_kind][_t]
        if any(_k in ('bosses_of_mass_destruction:obsidilith', f'{H}:a_forja_de_coracoes') for _k in _kills) and _kind in ('key', 'boss'):
            _r = _M
        if _kind == 'key' or _oid in _HUNT_IDS:
            LANG[f"reward.{qid(f'reward:talent:{_oid}')}.title"] = 'Uma brasa de talento (+1 ponto na Árvore de Talentos)'
            _q['rewards'].append({"id": qid(f'reward:talent:{_oid}'), "type": "command", "title": "Uma brasa de talento (+1 ponto na Árvore de Talentos)",
                                  "icon": {"count": 1, "id": f"{H}:tier_heart_5"}, "elevate_perms": True, "silent": True,
                                  "command": "/puffish_skills points add {p} comamigos_balance:talentos 1"})
            _talent_quests += 1
        _q['rewards'].append({"id": qid(f'reward:bag:{_oid}'), "type": "item",
                              "item": {"count": 1, "id": f"{H}:loot_bag_{BAG_KEYS[_r]}"}})
        _bag_count[(_r, _kind)] = _bag_count.get((_r, _kind), 0) + 1
_tot = {}
for (_r, _k), _n in _bag_count.items():
    _tot[_r] = _tot.get(_r, 0) + _n
print('bags:', ', '.join(f'{BAG_KEYS[_r] if _r >= 0 else "sem bolsa"} {_tot[_r]}' for _r in sorted(_tot)))
print('talent point quests:', _talent_quests)
if '--bags' in sys.argv:
    for (_r, _k), _n in sorted(_bag_count.items()):
        print(f'   {BAG_KEYS[_r] if _r >= 0 else "-":9s} {_k:9s} {_n}')

# ---------- validation: every id must exist in the pack (quests_ids/ is dumped with /heartforge dumpids) ----------
def _ids(name):
    p = os.path.join(HERE, 'quests_ids', name)
    return set(open(p, encoding='utf8').read().split()) if os.path.exists(p) else None
_I, _E, _A = _ids('ids_items.txt'), _ids('ids_entities.txt'), _ids('ids_advancements.txt')
if _I is not None:
    _I |= {f'{H}:loot_bag_{_k}' for _k in BAG_KEYS}
_A = (_A or set()) | {f'{H}:tier/tier_{t}' for t in range(1, 9)} | {f'{H}:tier/victory'}
_TIER = {}
for _t in range(2, 9):
    _p = os.path.join(HERE, 'src/main/resources/data', H, 'tags/item', f'tier_{_t}.json')
    for _v in _json.load(open(_p, encoding='utf8'))['values']:
        _TIER[_v['id'] if isinstance(_v, dict) else _v] = _t
_bad, _warn = [], []
for _c in CHAPTERS:
    for _q in _c.quests:
        _where = f"{_c.key}/{_q['title']}"
        _row = QUEST_ROW.get(_q['id'])
        if _q.get('icon') and _I and _q['icon']['id'] not in _I:
            _bad.append(f'{_where}: icon {_q["icon"]["id"]}')
        for _x in _q['tasks'] + _q['rewards']:
            if _x['type'] == 'item' and _I and _x['item']['id'] not in _I:
                _bad.append(f"{_where}: item {_x['item']['id']}")
            if _x['type'] == 'item' and _row and _TIER.get(_x['item']['id'], 1) > _row:
                _warn.append(f"{_where}: {_x['item']['id']} is tier {_TIER[_x['item']['id']]} but sits in row {_row}")
            if _x['type'] == 'kill' and _E and _x['entity'] not in _E:
                _bad.append(f"{_where}: entity {_x['entity']}")
            if _x['type'] == 'advancement' and _x['advancement'] not in _A:
                _bad.append(f"{_where}: advancement {_x['advancement']}")
    if _c.icon and _I and _c.icon not in _I:
        _bad.append(f'{_c.key}: chapter icon {_c.icon}')
for _w in _warn:
    print('WARN', _w)
_bad = GUIDE_ERRORS + _bad
if _bad:
    print(chr(10).join('ERROR ' + b for b in _bad))
    raise SystemExit(f'{len(_bad)} problems')
if '--check' in sys.argv:
    for _c in CHAPTERS:
        if _c.key.startswith('mod_'):
            print(f'{_c.key}: {len(_c.quests)} quests')
    print('CHECK OK (nothing written)')
    raise SystemExit(0)

# Quest texts speak from inside the world: mod names in parentheses ("Derrote Ignis (Cataclysm)") are cut.
_MOD_NAMES = ["Cataclysm", "Myths & Legends", "Mowzie's Mobs", "Ice and Fire", "Iron's Spells 'n Spellbooks", "Iron's Spells n Spellbooks",
              "Iron's Spells", "Born in Chaos", "BFB", "Bosses of Mass Destruction", "Aquamirae", "Occultism", "Stellarity", "Botania",
              "Curios", "Vampirism", "Werewolves", "Block Factory's Bosses", "&6NeoOrigins&r", "NeoOrigins", "Farmer's Delight",
              "Dwarf's Tyranny", "Brutal Bosses", "Create: Enchantment Industry", "Create", "Supplementaries", "Ars Nouveau",
              "Integrated Dungeons and Arise", "Somake Spells", "Simply Swords", "Artifacts", "Sophisticated Backpacks", "Waystones",
              "Create: Complementos"]
import re as _re0
_MOD_RX = _re0.compile(r'\s*\((?:' + '|'.join(_re0.escape(m) for m in sorted(_MOD_NAMES, key=len, reverse=True)) + r')\)')


_MOD_ALT = _re0.compile('|'.join(_re0.escape(m) for m in sorted(_MOD_NAMES, key=len, reverse=True) if not m.startswith('&')))
# phrasings that name a mod outside parentheses, rewritten in the world's voice (applied in order)
_LORE_SUBS = [
    (r'\s*\(Spirit Attuned Gem\)', ''),
    (r'(?:veja|consulte) o capítulo de Vampirism', 'veja o capítulo Vampiros e Caçadores'),
    (r'capítulo de Vampirism', 'capítulo Vampiros e Caçadores'),
    (r'reforçado pelo Stellarity', 'reforçado pelo vazio'),
    (r'o Stellarity o tornou', 'o vazio o tornou'),
    (r'os perigos de Aquamirae', 'os perigos do mar gelado'),
    (r'A faca vem do Farmer.s Delight\.?', 'A faca é a de cozinha.'),
    (r'\(Controles, categoria Iron.s Spells\)', '(veja nos Controles)'),
    (r',\s*(?:' + _MOD_ALT.pattern + r')\)', ')'),
    (r'\s+(?:do|da|de|no|na|pelo|pela) (?:' + _MOD_ALT.pattern + r')(?=[\s.,;:!)]|$)', ''),
    (r'\bO &6EMI&r mostra', 'O &6livro de receitas&r mostra'),
    (r'\bno &6EMI&r', 'no &6livro de receitas&r'),
    (r'\bO EMI mostra', 'O livro de receitas mostra'),
    (r'\b(?:no|pelo) EMI\b', 'no livro de receitas'),
    (r'\bEMI\b', 'livro de receitas'),
    (r'\bmobs\b', 'criaturas'),
    (r'\bmob\b', 'criatura'),
]
_LORE_RX = [(_re0.compile(a), b) for a, b in _LORE_SUBS]


def _nomods(v):
    if isinstance(v, str):
        v = _MOD_RX.sub('', v)
        for rx, rep in _LORE_RX:
            v = rx.sub(rep, v)
        return v
    if isinstance(v, list):
        return [_nomods(x) for x in v]
    return v


for _k in list(LANG):
    LANG[_k] = _nomods(LANG[_k])
GUIDE_GROUPS = {_k: (_nomods(_t), _i) for _k, (_t, _i) in GUIDE_GROUPS.items()}
for _c in CHAPTERS:
    _c.title, _c.subtitle = _nomods(_c.title), _nomods(_c.subtitle)
    for _q in _c.quests:
        for _f in ('title', 'subtitle', 'description'):
            if _f in _q:
                _q[_f] = _nomods(_q[_f])

# =====================================================================================================================
# FTB Quests reads '&' + letter/digit as a color code and rejects a bare '&' ("Invalid formatting"): escape those.
import re as _re
_AMP = _re.compile(r'&(?![0-9a-fk-orA-FK-OR])')


def _esc(v):
    if isinstance(v, str):
        return _AMP.sub(lambda m: chr(92) + '&', v)
    if isinstance(v, list):
        return [_esc(x) for x in v]
    return v


for _k in list(LANG):
    LANG[_k] = _esc(LANG[_k])
for _c in CHAPTERS:
    _c.title = _esc(_c.title)
    _c.subtitle = _esc(_c.subtitle)
    for _q in _c.quests:
        for _f in ('title', 'subtitle', 'description'):
            if _f in _q:
                _q[_f] = _esc(_q[_f])

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'chapters'))
os.makedirs(os.path.join(OUT, 'lang'))
data = {"version": 13, "default_reward_team": False, "default_consume_items": False, "default_autoclaim_rewards": "disabled",
        "default_quest_shape": "circle", "default_quest_disable_jei": False, "emergency_items_cooldown": 300,
        "drop_loot_crates": False, "disable_gui": False, "grid_scale": 0.5, "pause_game": False, "lock_message": "",
        "progression_mode": "linear", "detection_delay": 20, "icon": {"count": 1, "id": f"{H}:tier_heart_8"},
        "title": "Heartforge"}
open(os.path.join(OUT, 'data.snbt'), 'w', encoding='utf8').write(snbt(data) + '\n')
_gl = []
for _gk, (_gt, _gi) in GUIDE_GROUPS.items():
    _gid = qid('group:' + _gk)
    _gl.append({"id": _gid, "icon": {"count": 1, "id": _gi}, "title": _esc(_gt)})
    LANG[f'chapter_group.{_gid}.title'] = _esc(_gt)
open(os.path.join(OUT, 'chapter_groups.snbt'), 'w', encoding='utf8').write(snbt({"chapter_groups": _gl}) + '\n')
for n, c in enumerate(CHAPTERS):
    text('chapter', c.id, c.title)
    LANG[f'chapter.{c.id}.chapter_subtitle'] = [c.subtitle]
    ch = {"default_hide_dependency_lines": False, "default_quest_shape": "", "filename": c.key, "group": qid('group:' + c.group) if c.group else "",
          "icon": {"count": 1, "id": c.icon}, "id": c.id, "order_index": n, "quest_links": [], "quests": c.quests,
          "title": c.title, "subtitle": [c.subtitle]}
    if getattr(c, 'images', None):
        ch["images"] = c.images   # drawn guide lines (challenges page)
    open(os.path.join(OUT, 'chapters', c.key + '.snbt'), 'w', encoding='utf8').write(snbt(ch) + '\n')
lang = snbt(LANG) + '\n'
for loc in ('en_us', 'pt_br'):
    open(os.path.join(OUT, 'lang', loc + '.snbt'), 'w', encoding='utf8').write(lang)
print(len(CHAPTERS), 'chapters,', sum(len(c.quests) for c in CHAPTERS), 'quests')
