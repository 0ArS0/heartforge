# Exemplo de formato (arquivos começando com "_" não entram no livro).
CHAPTER = dict(key='exemplo', title='&7Exemplo', icon='dwarfs_tyranny:mythril_ingot', order=999,
               subtitle='Formato de referência', intro_title='Crônica das Profundezas',
               intro=['Antes das forjas de vapor, os anões já cavavam onde a luz não chega.',
                      'Suas cidades dormem sob a pedra, e o mythril corre nelas como sangue frio.',
                      '',
                      'Comece descendo: as colônias anãs ficam nas cavernas profundas.'])

QUESTS = [
    Q('colonia', 1, 'Vozes sob a pedra',
      lore=['Martelos ecoam onde ninguém deveria viver. Os anões ainda resistem lá embaixo.'],
      goal=['Encontre uma colônia anã nas cavernas profundas e fale com seus habitantes.'],
      tasks=[adv('dwarfs_tyranny:progression/meet_the_locals')],
      tip=['As colônias costumam ficar abaixo da camada 0.']),
    Q('mythril', 1, 'O metal que canta',
      lore=['Dizem que o mythril canta quando sente o calor da forja.'],
      goal=['Minere &6mythril bruto&r e funda-o em lingotes numa fornalha.'],
      tasks=[item('dwarfs_tyranny:mythril_ingot', 4)], deps=['colonia']),
] + [
    Q(f"boss_{b['id']}", b['tier'], b['name'],
      lore=['Um rei sem carne ainda guarda seu trono.'],
      goal=[f"Derrote &c{b['name']}&r e reclame seu &ccoração&r como troféu."],
      tasks=[kill(b['entity'])], icon=b['heart'], deps=['mythril'])
    for b in BOSSES('dwarfs_tyranny')
]
