#!/usr/bin/env python3
"""Verificador de post do Conhecimento Expandido.

Roda ANTES de o post entrar em "Posts para aprovar". Confere imagens, textos das
redes e as regras da Tatiana (ver CLAUDE.md na raiz do repositório).

Uso:
  python3 ferramentas/verificar_post.py --fonte <modelo/arquivo.js> [--post <dir>]
         [--redes <arquivo_redes.json>] [--imagens <pasta>]... [--cluster bolso|contas|sociedade|reflexao]

  --fonte    o .js do gerador (module.exports=[{dir, cluster, slides}]).
  --post     o "dir" do post, quando o .js tem mais de um.
  --redes    o _redes.json (padrão: mesmo nome da fonte + _redes.json; se for um
             dicionário por post, pega a chave do dir).
  --imagens  pasta com NN.png/jpg e story (pode repetir: PNGs do project-files e
             JPEGs do repo). Padrão: /mnt/project-files/instagram/<dir>.

Saída: lista de ERRO (bloqueia: corrigir antes de pôr para aprovar) e AVISO
(conferir). Código de saída 1 se houver ERRO.

Para acrescentar uma regra nova (dica 5: cada correção vira checagem), crie uma
função check_* e chame em main(). Anote a data e o motivo no comentário.
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys

MODELO = '/mnt/project-files/instagram/modelo'
PROJ = '/mnt/project-files/instagram'

# Fundo escuro de cada cluster (regra de 10/11). Capa e story começam nessa cor.
CLUSTER_NAVY = {
    'bolso': (15, 30, 51),       # azul-escuro + âmbar
    'contas': (14, 58, 55),      # verde
    'sociedade': (90, 31, 23),   # marrom/coral
    'reflexao': (43, 33, 69),    # roxo/lilás
}

# Palavras que puxam opinião (regra de isenção: sem adjetivo, dois lados, mesmos dados).
PALAVRAS_OPINIAO = [
    'vergonha', 'absurdo', 'absurda', 'escândalo', 'escandaloso', 'escandalosa', 'ridículo',
    'ridícula', 'roubalheira', 'ladrão', 'ladrões', 'bandido', 'golpista', 'mentiroso',
    'mentirosa', 'lacrou', 'destruiu', 'humilhou', 'desastre total', 'inacreditável',
]

erros, avisos = [], []


def erro(msg):
    erros.append(msg)


def aviso(msg):
    avisos.append(msg)


# ---------- leitura ----------

def carregar_fonte(fonte, post_dir):
    js = ("const p=require(process.argv[1]);const a=Array.isArray(p)?p:(p.posts||[p]);"
          "console.log(JSON.stringify(a))")
    try:
        out = subprocess.run(['node', '-e', js, os.path.abspath(fonte)], capture_output=True,
                             text=True, timeout=60, check=True).stdout
        posts = json.loads(out)
    except Exception as e:  # noqa: BLE001
        erro(f'Não consegui ler a fonte {fonte}: {e}')
        return None
    if post_dir:
        posts = [p for p in posts if p.get('dir') == post_dir]
        if not posts:
            erro(f'O post {post_dir} não está em {fonte}')
            return None
    elif len(posts) > 1:
        erro(f'{fonte} tem {len(posts)} posts; diga qual com --post ({", ".join(p.get("dir", "?") for p in posts)})')
        return None
    return posts[0]


def carregar_redes(caminho, post_dir):
    if not caminho or not os.path.exists(caminho):
        erro(f'Faltam os textos das redes (_redes.json): {caminho}')
        return {}
    d = json.load(open(caminho, encoding='utf-8'))
    if 'legenda' not in d and post_dir:
        for k in (post_dir, post_dir.split('_', 1)[-1]):
            if k in d:
                return d[k]
        erro(f'{caminho} não tem a chave do post {post_dir}')
        return {}
    return d


def texto_slides(post):
    """Todo o texto das lâminas, sem HTML."""
    partes = []

    def walk(x):
        if isinstance(x, str):
            partes.append(x)
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(post.get('slides', []))
    return re.sub(r'<[^>]+>', '', ' \n '.join(partes))


# ---------- imagens ----------

def check_imagens(pastas, cluster):
    from PIL import Image
    achou = False
    for pasta in pastas:
        if not os.path.isdir(pasta):
            continue
        laminas = sorted(f for f in glob.glob(os.path.join(pasta, '*'))
                         if re.fullmatch(r'\d\d\.(png|jpe?g)', os.path.basename(f)))
        if not laminas:
            continue
        achou = True
        nome = os.path.relpath(pasta)
        n = len(laminas)
        if n > 20:
            erro(f'{nome}: {n} lâminas; o Instagram aceita no máximo 20')
        elif not 5 <= n <= 10:
            aviso(f'{nome}: {n} lâminas; o padrão é de 5 a 10')
        hashes = {}
        for f in laminas:
            im = Image.open(f)
            if im.size != (1080, 1350):
                erro(f'{os.path.basename(f)} em {nome} tem {im.size[0]}x{im.size[1]}; o carrossel é 1080x1350')
            h = hashlib.md5(open(f, 'rb').read()).hexdigest()
            if h in hashes:
                erro(f'{os.path.basename(f)} é idêntica a {hashes[h]} em {nome}')
            hashes[h] = os.path.basename(f)
        if cluster in CLUSTER_NAVY:
            capa = Image.open(laminas[0]).convert('RGB')
            px = capa.getpixel((5, 5))
            if not perto(px, CLUSTER_NAVY[cluster]):
                erro(f'Capa de {nome} com fundo {px}, mas o cluster "{cluster}" pede {CLUSTER_NAVY[cluster]}')
        stories = [f for f in glob.glob(os.path.join(pasta, 'story*')) if re.search(r'\.(png|jpe?g)$', f)]
        if not stories:
            aviso(f'{nome}: sem imagem de story')
        for s in stories:
            im = Image.open(s).convert('RGB')
            if im.size != (1080, 1920):
                erro(f'{os.path.basename(s)} em {nome} tem {im.size[0]}x{im.size[1]}; story é 1080x1920')
            elif cluster in CLUSTER_NAVY and not perto(im.getpixel((5, 5)), CLUSTER_NAVY[cluster]):
                aviso(f'{os.path.basename(s)} em {nome} não parece estar na cor do cluster "{cluster}"')
        # Regra de 30/11: todo story leva a faixa "Post completo no meu perfil".
        if stories and laminas[0].endswith(('.jpg', '.jpeg')) and not any('faixa' in s for s in stories):
            aviso(f'{nome}: falta story-faixa.jpg (faixa "Post completo no meu perfil", regra de 30/11)')
    if not achou:
        aviso('Não achei as lâminas (NN.png ou NN.jpg). Passe a pasta com --imagens')


def perto(a, b, tol=12):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


# ---------- conteúdo das lâminas ----------

def check_slides(post):
    slides = post.get('slides', [])
    tipos = [s.get('type') for s in slides]
    if tipos and tipos[0] != 'cover':
        aviso('A primeira lâmina não é capa (type "cover")')
    if 'impact' not in tipos and post.get('cluster') != 'reflexao':
        aviso('Falta a lâmina final de impacto ("O impacto para você"), padrão desde 3/11')
    for i, s in enumerate(slides, 1):
        if s.get('type') in ('num', 'chart', 'list') and not s.get('src'):
            txt = re.sub(r'<[^>]+>', '', json.dumps(s, ensure_ascii=False))
            if re.search(r'\d', txt):
                aviso(f'Lâmina {i} ({s.get("type")}) tem número e não tem fonte (campo src)')


# ---------- textos ----------

NUM = re.compile(r'(?:R\$\s?)?\d[\d.,]*\d%?|\d%|R\$\s?\d')


def numeros_relevantes(texto):
    """Números que valem conferência: %, R$, decimais, milhares. Ignora anos e datas."""
    out = set()
    for m in NUM.finditer(texto):
        t = m.group(0)
        nucleo = re.sub(r'[^\d,]', '', t.replace('.', ''))
        if not nucleo:
            continue
        if re.fullmatch(r'(19|20)\d\d', nucleo) or (len(nucleo) < 2 and '%' not in t):
            continue
        if '%' in t or 'R$' in t or ',' in t or '.' in t or len(nucleo) >= 3:
            out.add(nucleo.rstrip(','))
    return out


def check_legenda(leg, cluster):
    if not leg:
        erro('Falta a legenda do Instagram')
        return
    if len(leg) > 2200:
        erro(f'Legenda com {len(leg)} caracteres; o Instagram aceita 2.200')
    if not re.search(r'fonte|dados:', leg, re.I):
        erro('Legenda sem "Fontes:" ou "Dados:" (todo dado com fonte)')
    tags = re.findall(r'#\w+', leg)
    if len(tags) > 5:
        aviso(f'{len(tags)} hashtags; o Instagram passou a limitar a 5 (dez/2025)')
    if not re.search(r'salv|compartilh|sig[ao]|coment|mand[ae]', leg, re.I):
        aviso('Legenda sem chamada (salvar, compartilhar, seguir ou comentar)')
    primeira = leg.strip().split('\n')[0]
    if len(primeira) > 125:
        aviso('A primeira linha da legenda passa de 125 caracteres e fica cortada no "mais"')


def check_threads(t):
    if not t:
        erro('Falta o texto do Threads (regra de 4/11: todo post vai ao Threads)')
    elif len(t) > 500:
        erro(f'Texto do Threads com {len(t)} caracteres; o limite é 500')


def tamanho_x(s):
    return len(re.sub(r'https?://\S+|is\.gd/\S+', 'x' * 23, s))


def check_x(fio):
    if not fio:
        erro('Falta o fio do X (regra de 4/11: todo post vai ao X)')
        return
    if isinstance(fio, str):
        fio = [fio]
    if not 1 <= len(fio) <= 6:
        aviso(f'Fio do X com {len(fio)} posts; o padrão é de 3 a 5')
    for i, p in enumerate(fio, 1):
        n = tamanho_x(p)
        if n > 280:
            erro(f'Post {i} do fio do X com {n} caracteres; o limite é 280')
        if i < len(fio) and re.search(r'https?://|is\.gd', p):
            aviso(f'Post {i} do X tem link; o link vai só no último (o X reduz o alcance)')


def check_linkedin(redes, cluster, post):
    # Regra de 26/11: LinkedIn só para livros de liderança ou virtudes; 6/12: também posts de governança corporativa.
    governanca = 'governança' in (redes.get('legenda', '') + ' ' + redes.get('linkedin', '')).lower()
    if redes.get('linkedin') and cluster != 'reflexao' and not governanca:
        erro(f'Tem texto de LinkedIn num post de "{cluster}". LinkedIn só recebe livros de liderança ou virtudes e posts de governança corporativa (6/12)')


def check_fotos(fonte, pastas):
    # Regra de 9/12: todo post leva fotos reais (uso livre), com crédito na lâmina.
    txt = open(fonte, encoding='utf-8').read() if os.path.exists(fonte) else ''
    tem = 'photo.js' in txt or any(os.path.isdir(os.path.join(p, d)) for p in pastas for d in ('fotos', 'desenho'))
    if not tem:
        aviso('Post sem imagem (regra de 9/12): foto real com crédito (modelo/photo.js, pasta fotos/) ou, em Reflexão, desenho minimalista (modelo/capa_desenho.js, pasta desenho/)')


def check_reel(redes):
    r = redes.get('reel')
    if not r:
        aviso('Falta o roteiro do reel (chave "reel")')
        return
    # Regra de 21/11: headline, intensificador, conteúdo notável, CTA.
    faltam = [k for k, pat in (('headline', r'headline|gancho'), ('intensificador', r'intensific'),
                               ('CTA', r'cta|salv|sig'))
              if not re.search(pat, r, re.I)]
    if faltam:
        aviso(f'Roteiro do reel sem {", ".join(faltam)} (roteiro viral de 21/11)')


def check_isencao(textos):
    tudo = ' '.join(textos).lower()
    achadas = sorted({p for p in PALAVRAS_OPINIAO if re.search(r'\b' + re.escape(p) + r'\b', tudo)})
    if achadas:
        aviso(f'Palavras de opinião (isenção): {", ".join(achadas)}')


def check_digitacao(nome, t):
    if not t:
        return
    for pat, msg in ((r'(?<!\n) {2,}(?=\S)', 'espaço duplo'), (r'\s+[,.;:!?](?!\d)', 'espaço antes de pontuação'),
                     (r'\b(\w{2,})\s+\1\b', 'palavra repetida'), (r'R\$(?=\d)', 'R$ sem espaço')):
        m = re.search(pat, t, re.I)
        if m:
            trecho = t[max(0, m.start() - 20):m.end() + 20].replace('\n', ' ')
            aviso(f'{nome}: {msg} em "…{trecho}…"')
    for a, b in (('(', ')'), ('“', '”')):
        if t.count(a) != t.count(b):
            aviso(f'{nome}: {a}{b} sem par')
    if t.count('"') % 2:
        aviso(f'{nome}: aspas sem par')


def valor(n):
    try:
        return float(n.replace(',', '.'))
    except ValueError:
        return None


def bate(n, base_vals):
    """Aceita arredondamento (até 5%) e escalas de 'mil', 'milhão', 'bilhão', 'trilhão'."""
    x = valor(n)
    if x is None:
        return True
    if x == 0:
        return 0 in base_vals
    for v in base_vals:
        for esc in (1, 1e3, 1e6, 1e9, 1e12, 1e-3, 1e-6, 1e-9, 1e-12):
            y = x * esc
            if v and abs(y - v) / abs(v) <= 0.05:
                return True
    return False


def check_numeros(redes, slides_txt):
    base = numeros_relevantes(slides_txt)
    if not base:
        return
    base_vals = [v for v in (valor(b) for b in base) if v is not None]
    leg_vals = [v for v in (valor(b) for b in numeros_relevantes(redes.get('legenda', ''))) if v is not None]
    for nome in ('legenda', 'threads', 'x'):
        v = redes.get(nome)
        if not v:
            continue
        txt = ' '.join(v) if isinstance(v, list) else v
        ref = base_vals + (leg_vals if nome != 'legenda' else [])
        soltos = sorted(n for n in numeros_relevantes(txt) if not bate(n, ref))
        if soltos:
            aviso(f'{nome}: números que não aparecem nas lâminas (confira se batem): {", ".join(soltos[:8])}')


# ---------- principal ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--fonte', required=True)
    ap.add_argument('--post')
    ap.add_argument('--redes')
    ap.add_argument('--imagens', action='append', default=[])
    ap.add_argument('--cluster', choices=list(CLUSTER_NAVY))
    a = ap.parse_args()

    post = carregar_fonte(a.fonte, a.post) or {}
    pdir = post.get('dir') or a.post or ''
    cluster = a.cluster or post.get('cluster')
    if not cluster:
        aviso('Post sem "cluster" na fonte; a cor não foi conferida (use --cluster)')

    redes_path = a.redes or re.sub(r'\.js$', '_redes.json', a.fonte)
    redes = carregar_redes(redes_path, pdir)

    pastas = a.imagens or [os.path.join(PROJ, pdir)]
    check_imagens(pastas, cluster)
    if post:
        check_slides(post)
    check_legenda(redes.get('legenda', ''), cluster)
    check_threads(redes.get('threads', ''))
    check_x(redes.get('x'))
    check_linkedin(redes, cluster, post)
    check_reel(redes)
    check_fotos(a.fonte, pastas)
    slides_txt = texto_slides(post) if post else ''
    textos = [slides_txt, redes.get('legenda', ''), redes.get('threads', ''),
              ' '.join(redes.get('x') or []) if isinstance(redes.get('x'), list) else (redes.get('x') or ''),
              redes.get('linkedin', '')]
    check_isencao(textos)
    for nome, t in (('legenda', textos[1]), ('threads', textos[2]), ('x', textos[3]), ('linkedin', textos[4])):
        check_digitacao(nome, t)
    check_numeros(redes, slides_txt)

    titulo = pdir or a.fonte
    print(f'Verificação de {titulo} (cluster: {cluster or "?"})')
    for m in erros:
        print('  ERRO  ', m)
    for m in avisos:
        print('  AVISO ', m)
    if not erros and not avisos:
        print('  OK, nada a corrigir.')
    print(f'Resultado: {len(erros)} erro(s), {len(avisos)} aviso(s).'
          + (' Corrija os erros antes de pôr para aprovar.' if erros else ''))
    sys.exit(1 if erros else 0)


if __name__ == '__main__':
    main()
