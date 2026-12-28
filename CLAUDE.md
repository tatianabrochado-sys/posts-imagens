# Manual do projeto Conhecimento Expandido

Este é o manual único que toda tarefa lê antes de criar, revisar ou publicar um post do perfil da Tatiana.
Quando uma regra mudar, atualize ESTE arquivo (e a memória do projeto) no mesmo dia, com a data.
Se a memória do projeto e este manual divergirem, vale a regra mais recente; corrija o lado desatualizado.

> Este repositório é público (hospeda as imagens). Não escreva aqui ids de contas, de anúncios,
> de tarefas agendadas, tokens nem dados pessoais: eles ficam só na memória do projeto.

## Propósito

Informação pública de interesse público, fácil de entender, com dados oficiais e sem viés ideológico.
Critério central (Tatiana, 26/11): **ajudar as pessoas a conversarem por meio de dados.** Meta: 100 mil seguidores.

## Pauta e quantidade

- **3 posts por dia** (regra de 30/11), sendo **1 de Reflexão** (livros ou virtudes). Só o mais impactante.
  Pesam mais: posts pessoais, Reflexões, o que é útil no dia e boatos desmentidos. Notícia e economia só se de grande impacto.
- **No máximo 1 post de cada tema (cluster) por dia** (8/12), salvo notícia bombástica. Ex.: nunca 2 Reflexões no mesmo dia; série de governança = 1 por dia.
- **Assunto quente do dia passa na frente** da fila planejada e sai no mesmo dia.
- **Notícia importante sai na véspera (antecipando) ou no dia, nunca depois** (8/11; o ENEM passou sem post).
- **Significado do dia** (9/12): olhar 7 dias à frente as datas da ONU, as datas nacionais e os aniversários de fatos marcantes; quando valer, post na véspera ou no dia, com dados que ajudem a refletir.
- Monitorar todo dia: agenda (Copom, IPCA, Caged, PIB, ENEM...), casos de outros países comparáveis ao Brasil,
  eleições lá fora, gastos públicos polêmicos, custo de promessas eleitorais e notícias grandes do mundo.
- Toda pesquisa que a Tatiana pede vira post (carrossel + story + reel), sem perguntar (11/11).
- Antes de criar post de livro, confira na página se ele já saiu.

## Isenção e dados

- Sem adjetivo e sem opinião. Em tema polêmico: checar o fato, explicar o rito, dizer o que o ato significa e o que NÃO significa, mostrar os dois lados com os mesmos dados.
- **Todo número com régua de comparação** (outros países, histórico do Brasil, meta oficial) e com fonte e data.
- Livro de autor que é parte de disputa: dizer quem é o autor e trazer a decisão da Justiça. Ciência controversa: apresentar sem endossar e dizer o que a ciência diz.
- Nada de exagero nem dado falso para viralizar.

## Formato de cada post

- **Carrossel 1080x1350**, 5 a 10 lâminas: capa chamativa, um número grande por lâmina, fonte em toda lâmina com dado,
  e lâmina final **"O impacto para você"** com chamada (salvar, compartilhar, seguir).
- **Roteiro viral** na capa e no reel (21/11): headline → intensificador → conteúdo notável (prático, curiosidade inédita,
  jeito único de ver, ou reflexão compartilhável) → CTA pedindo para salvar ou seguir.
- **Cores por cluster** (10/11), definidas pelo campo `cluster` da fonte:

  | cluster | nome | fundo | destaque |
  |---|---|---|---|
  | `bolso` | Seu bolso | azul-escuro #0F1E33 | âmbar #F4B43A |
  | `contas` | Contas e economia | verde #0E3A37 | #7FD6CC |
  | `sociedade` | Sociedade | marrom #5A1F17 | coral #F5A48F |
  | `reflexao` | Reflexões (livros, virtudes) | roxo #2B2145 | lilás #CDB7F2 |

- **Fotos reais nas lâminas** (9/12, "chamam mais atenção"): capa e lâminas com foto em destaque e menos texto, crédito da imagem na própria lâmina.
  Só imagens de uso livre (domínio público, governo, NASA/ESA, Wikimedia Commons com licença livre, Unsplash/Pexels) ou do próprio perfil; nunca foto de banco pago ou de veículo de imprensa.
  Gerador: `modelo/photo.js <spec.json> <pasta>` (exemplo em `2026-12-08_telescopio-roman/fotos/spec.json`; as cores estão fixas em Sociedade, ajuste para o cluster do post).
- **Reflexões e virtudes levam desenho minimalista, não foto** (9/12): traço simples na cor do cluster, na capa, com moldura lilás.
  Gerador: acrescente o SVG em `modelo/desenhos.js` (chave = slug) e rode `node modelo/capa_desenho.js <fonte.js> <slug> <saida>`;
  depois refaça story (`story_cover.js`), faixa e reel. A capa antiga fica em `<pasta>/desenho/`.
- **Story 1080x1920** na cor do cluster + versão `story-faixa.jpg` com a faixa "Post completo no meu perfil" (30/11).
- **Reel 1080x1920** feito das lâminas (`modelo/reel.py <pasta> <saida.mp4> 5 <cluster>`), sem música (ela escolhe no app).
- **Textos das redes** no `<fonte>_redes.json`: `legenda` (com "Fontes:" e chamada), `threads` (até 500 caracteres),
  `x` (fio de 3 a 5 posts, até 280 cada, link e fontes só no último), `reel` (roteiro) e, só quando couber, `linkedin`.
- **LinkedIn recebe livros inspiradores sobre liderança ou virtudes** (26/11) **e posts sobre governança corporativa** (6/12, têm a ver com o perfil dela). Nada de notícia, política, Sociedade ou Contas e economia.

## Onde ficam as coisas

- Geradores: `/mnt/project-files/instagram/modelo/` (`render.js` lê a fonte `.js` com `MOD=`; `story_faixa.py`; `reel.py`).
- PNGs: `/mnt/project-files/instagram/<AAAA-MM-DD_tema>/`.
- JPEGs públicos para publicar: este repositório, `<AAAA-MM-DD>/<slug>/NN.jpg`, `story.jpg`, `story-faixa.jpg`, `x.jpg`.
- Aprovação: página "Posts para aprovar" (mesmo link sempre; ver memória do projeto). Status dos posts fica no banco da página.
  Limite da página: 16 MB; enxugar quando passar de ~14 MB.

## Fluxo de um post (obrigatório)

1. **Plano curto antes de produzir** (dica 2): tese em uma frase, cluster, números com fonte e régua de comparação, dia de publicação.
2. Escrever a fonte `.js` e o `_redes.json`, gerar lâminas, story, faixa e reel.
3. **Rodar o verificador e corrigir todo ERRO** (dica 3):
   ```
   python3 ferramentas/verificar_post.py --fonte /mnt/project-files/instagram/modelo/<fonte>.js [--post <dir>] \
       --imagens /mnt/project-files/instagram/<dir> --imagens <AAAA-MM-DD>/<slug>
   ```
   Leia também os AVISOS (números da legenda que não estão nas lâminas, primeira linha longa, palavras de opinião)
   e corrija o que fizer sentido. Diga na entrega quantos erros e avisos sobraram e por quê.
4. Só então pôr o post na página como **Para aprovar**. Nunca marcar **Aprovado** sem a Tatiana aprovar.
5. Publicação: posts saem às **7h (Brasília)**; a Tatiana aprova na véspera e confere às 19h, então tudo do dia seguinte
   precisa estar na página até as 19h da véspera. Espalhar os horários: não publicar vários posts no mesmo minuto.
6. Impulsionar (boost) só com o OK e o valor dela.

## Correções da Tatiana: não repetir (dica 5)

Toda vez que a Tatiana corrigir algo, no mesmo turno:
1. acrescente uma linha abaixo (data, o que aconteceu, a regra);
2. se der para checar por programa, acrescente um `check_*` em `ferramentas/verificar_post.py`;
3. atualize a memória do projeto.

| Data | O que aconteceu | Regra | No verificador? |
|---|---|---|---|
| 3/11 | Post só em texto | Todo post sai como carrossel pronto, com capa e lâmina de impacto | sim (tamanhos, capa, impacto) |
| 4/11 | Posts só no Instagram | Todo post vai também a Threads e X | sim |
| 8/11 | ENEM passou sem post | Notícia importante na véspera ou no dia | não (pauta) |
| 10/11 | Cores iguais para tudo | Cada cluster com sua cor | sim (capa e story) |
| 21/11 | Capas e reels sem gancho | Roteiro viral (headline, intensificador, conteúdo, CTA) | parcial (roteiro do reel) |
| 26/11 | Post de notícia (Wynn-Williams) ia ao LinkedIn | LinkedIn só livros de liderança ou virtudes | sim |
| 26/11 | Muitos posts por dia, pouco alcance | Até 3 por dia (30/11: 3, sendo 1 Reflexão) | não (pauta) |
| 26/11 | 5 posts publicados no mesmo minuto renderam pouco | Espalhar horários | não (agenda) |
| 30/11 | Tocar no story não levava ao post | Faixa em todo story + adesivo de link | sim (story-faixa) |
| 1/12 | Revisão com as dicas do Claude Code | Verificador obrigatório antes de "Para aprovar" | — |
| 6/12 | Tatiana pediu posts de governança também no LinkedIn | LinkedIn: livros/virtudes + governança corporativa (Contas e economia NÃO) | sim (palavra governança) |
| 8/12 | Dias com 2 ou 3 Reflexões | No máximo 1 post de cada tema por dia, salvo notícia bombástica | não (agenda) |
| 9/12 | Posts só com texto chamam pouca atenção | Fotos reais (uso livre) nas lâminas, com crédito, menos texto; Reflexões com desenho minimalista | aviso (pasta fotos/ ou desenho/) |
| 9/12 | Dia contra a Corrupção passou sem post | Olhar o significado do dia (datas da ONU, datas nacionais, aniversários de fatos marcantes) com 7 dias de antecedência e fazer o post na véspera ou no dia, com dados para refletir | não (pauta) |
| 24/12 | Título "O 6º trabalho do CEO" (governança 9) não se explicava sem a parte 8 | Título de lâmina se entende sozinho: não depender de post anterior da série; a referência vai numa linha abaixo | não |
| 28/12 | Post da múmia (Teti Nefer) ligou a umidade da tumba a "como guardar fotos em casa": comparação forçada | A utilidade sai do próprio fato (ex.: o lugar era úmido, por isso o corpo não estava intacto); nada de analogia puxada para dar "dica prática". Curiosidade sem utilidade (pirâmide x velocidade da luz) também não serve | não |
