"""Retouches d'images (tuiles 2 bits/pixel stockées brutes dans la ROM).

Tuile : 8 lignes de u16 petit-boutiste, pixel x = bits (14-2x, 15-2x).
appliquer(r) est appelé par build.py.

1) Nom sous le portrait de Doris : « DOROTHY » -> « DORIS » (JP ドリス). Le bandeau existe en
   4 exemplaires (expressions) ; les tuiles sont reconnues par la forme des lettres (pixels = 3).
"""


def lire(r, off):
    return [[(int.from_bytes(r[off + 2 * y:off + 2 * y + 2], 'little') >> (14 - 2 * x)) & 3
             for x in range(8)] for y in range(8)]


def ecrire(r, off, px):
    for y in range(8):
        w = 0
        for x in range(8):
            w |= (px[y][x] & 3) << (14 - 2 * x)
        r[off + 2 * y:off + 2 * y + 2] = w.to_bytes(2, 'little')


def masque(px):
    return tuple(sum(1 << x for x in range(8) if px[y][x] == 3) for y in range(8))


# glyphes 5 lignes (lignes 1-5 du bandeau), couleur 3
I_ = ['###', '.#.', '.#.', '.#.', '###']
S_ = ['.###', '#...', '.##.', '...#', '###.']


def dorothy_doris(r):
    # formes des tuiles « R+O », « T+H », « Y+début du trait » (relevées à 0x85FE0, 0x86000, 0x86010)
    roles = {
        (0, 230, 73, 73, 73, 70, 0, 0): 3,
        (0, 165, 164, 180, 36, 36, 0, 0): 4,
        (0, 4, 4, 2, 1, 241, 0, 0): 5,
    }
    n = 0
    for off in range(0x84000, 0x90000, 2):
        px = lire(r, off)
        role = roles.get(masque(px))
        if role is None:
            continue
        x0 = (role - 1) * 8                     # abscisse de la tuile dans le bandeau
        for y in range(0, 7):
            for x in range(8):
                gx = x0 + x
                if 18 <= gx <= 35:
                    px[y][x] = 0
        for gy in range(5):
            for k, ch in enumerate(I_[gy]):
                gx = 18 + k
                if ch == '#' and x0 <= gx < x0 + 8:
                    px[gy + 1][gx - x0] = 3
            for k, ch in enumerate(S_[gy]):
                gx = 22 + k
                if ch == '#' and x0 <= gx < x0 + 8:
                    px[gy + 1][gx - x0] = 3
        for gx in range(27, 40):                 # trait prolongé sous le nom raccourci
            if x0 <= gx < x0 + 8:
                px[5][gx - x0] = 3
        ecrire(r, off, px)
        n += 1
    return n


ETIQ = 0x10E0F6            # bloc de tuiles des étiquettes jaunes (tuile t = ETIQ + 16 t)
POLICE = 0x110466          # police du texte (1 bit/pixel, code = ASCII - 0x20)
# (première tuile, nombre de tuiles, texte) — même nombre de tuiles que l'anglais
ETIQUETTES = [
    (0x2D, 7, 'QG.'),       # Command. (JP しれいぶ)
    (0x34, 2, 'Op.'),       # Tsk     (JP しゅつげき)
    (0x3B, 4, 'Feu!'),      # Attack. (Combat/Assaut trop larges)
    (0x3F, 4, 'Régl.'),     # Set Up. (JP セットアップ)
    (0x43, 5, 'Objets'),    # Item.   (JP アイテム)
]  # Shop. (25-27), Dock. (29-2B), Save (36-38), VS. (39-3A), Base. : gardés (pas la place)


def glyphe(r, ch):
    import police_fr
    code = police_fr.ACCENTS.get(ch, ord(ch) - 0x20)
    rows = r[POLICE + code * 8:POLICE + code * 8 + 8]
    cols = [x for y in range(8) for x in range(8) if rows[y] & (0x80 >> x)]
    if not cols:
        return rows, 0, 3
    return rows, min(cols), max(cols) + 1 - min(cols)


def etiquette(r, t0, n, texte):
    W = n * 8
    px = [[0] * W for _ in range(8)]
    x = 0
    for ch in texte:
        rows, gauche, larg = glyphe(r, ch)
        for y in range(8):
            for k in range(gauche, 8):
                if rows[y] & (0x80 >> k) and x + k - gauche < W:
                    px[y][x + k - gauche] = 3
        x += larg + 1
    if x - 2 > W:                      # (l ombre de la dernière lettre peut être rognée)
        raise ValueError('étiquette « %s » trop large (%d > %d)' % (texte, x - 1, W))
    for y in range(8):                      # ombre à droite (couleur 1)
        for k in range(W - 1, 0, -1):
            if px[y][k] == 0 and px[y][k - 1] == 3:
                px[y][k] = 1
    for t in range(n):
        ecrire(r, ETIQ + (t0 + t) * 16, [row[t * 8:t * 8 + 8] for row in px])


def composer(r, texte, W, gras=False, espace=3, dy=0, pas=1):
    """Texte -> masque W x 8 (1 = encre) avec la police du jeu ; centré. gras = trait doublé."""
    lettres = []
    for ch in texte:
        if ch == ' ':
            lettres.append(None)
            continue
        rows, gauche, larg = glyphe(r, ch)
        m = [[1 if rows[y] & (0x80 >> k) else 0 for k in range(gauche, gauche + larg)] for y in range(8)]
        if gras:
            m = [[1 if (row[k] or (k > 0 and row[k - 1])) else 0 for k in range(larg)] + [row[-1]]
                 for row in m]
        lettres.append(m)
    total = sum(espace if g is None else len(g[0]) + pas for g in lettres) - pas
    if total > W:
        raise ValueError('« %s » trop large (%d > %d)' % (texte, total, W))
    px = [[0] * W for _ in range(8)]
    x = (W - total) // 2
    for g in lettres:
        if g is None:
            x += espace
            continue
        for y in range(8):
            for k in range(len(g[0])):
                if g[y][k] and 0 <= y + dy < 8:
                    px[y + dy][x + k] = 1
        x += len(g[0]) + pas
    return px


def ecrire_bande(r, off, n, px):
    for t in range(n):
        ecrire(r, off + t * 16, [row[t * 8:t * 8 + 8] for row in px])


def gras_simple(r, off, n, texte, couleur=1):
    """Menu du titre (New Game / Continue) : lettres grasses d'une seule couleur."""
    m = composer(r, texte, n * 8, gras=True)
    ecrire_bande(r, off, n, [[couleur if v else 0 for v in row] for row in m])


def detoure(r, off, n, texte):
    """« PRESS BUTTON A » : remplissage 1, contour 3 (8 voisins)."""
    W = n * 8
    m = composer(r, texte, W, gras=False, espace=4, pas=2 if len(texte) < 11 else 1)
    px = [[1 if m[y][x] else 0 for x in range(W)] for y in range(8)]
    for y in range(8):
        for x in range(W):
            if m[y][x]:
                continue
            if any(0 <= y + a < 8 and 0 <= x + b < W and m[y + a][x + b]
                   for a in (-1, 0, 1) for b in (-1, 0, 1)):
                px[y][x] = 3
    ecrire_bande(r, off, n, px)


# Prologue : 5 écrans. Carte = 20 x 19 mots (tuile - 0x20) à BASE, puis tuiles (t) à BASE + 760 + 16 (t - 0x20).
# Lettres = police du jeu en NÉGATIF (encre 0, fond 3). Texte : {rangée: texte} écrit dès la colonne 1.
PROLOGUE = [
    (0x1C7C7D, {2: '2095', 3: 'Londres', 4: 'Le roi', 5: 'Hamir est', 6: 'assassiné'}, [(6, 12)]),
    (0x1C9421, {13: 'Istar', 14: 'Petit pays du', 15: 'Moyen-Orient'}, []),
    (0x1CAC95, {2: '2096', 3: 'Istar', 4: 'Le prince', 5: 'Aerbel prend', 6: 'le pouvoir'}, []),
    (0x1CC629, {2: '2097', 3: 'La révolte', 4: 'anti-Aerbel', 5: "s'amplifie:", 6: 'guerre civile'}, []),
    (0x1CDE5D, {14: '2099', 15: 'New York', 16: 'Le prince Kein', 17: 'disparaît…'}, []),
]


def tuile_lettre(px):
    vals = {v for row in px for v in row}
    return vals <= {0, 3} and all(v == 3 for v in px[0]) and 0 in vals


def prologue(r):
    import police_fr
    n = 0
    for base, lignes, effacer in PROLOGUE:
        carte = [[int.from_bytes(r[base + 2 * (l * 20 + c):base + 2 * (l * 20 + c) + 2], 'little')
                  for c in range(20)] for l in range(19)]

        def off(t):
            return base + 760 + 16 * (t - 0x20)
        # emplacements de lettres : cases dont la tuile ressemble à un glyphe négatif
        lettres = set()
        cases = set()
        for l in range(19):
            for c in range(20):
                t = (carte[l][c] & 0x1FF) + 0x20
                if t != 0x20 and tuile_lettre(lire(r, off(t))):
                    lettres.add(t)
                    cases.add((l, c))
        # une tuile utilisée aussi ailleurs que dans des cases de lettres n'est pas libre
        for l in range(19):
            for c in range(20):
                t = (carte[l][c] & 0x1FF) + 0x20
                if (l, c) not in cases and t in lettres:
                    lettres.discard(t)
        libres = sorted(lettres)
        for (l, c) in list(cases) + list(effacer):  # effacer l'ancien texte (+ tuiles mixtes lettre/image)
            carte[l][c] = 0
        cases |= set(effacer)
        besoin = []
        for l, txt in lignes.items():
            for ch in txt:
                if ch != ' ' and ch not in besoin:
                    besoin.append(ch)
        if len(besoin) > len(libres):
            raise ValueError('prologue %X : %d lettres pour %d emplacements' % (base, len(besoin), len(libres)))
        place = dict(zip(besoin, libres))
        for ch, t in place.items():
            code = police_fr.ACCENTS.get(ch, ord(ch) - 0x20)
            rows = r[POLICE + code * 8:POLICE + code * 8 + 8]
            ecrire(r, off(t), [[0 if rows[y] & (0x80 >> x) else 3 for x in range(8)] for y in range(8)])
        for l, txt in lignes.items():
            for k, ch in enumerate(txt):
                c = 1 + k
                if c >= 20:
                    raise ValueError('prologue %X rangée %d : trop long' % (base, l))
                if ch == ' ':
                    continue
                avant = (int.from_bytes(r[base + 2 * (l * 20 + c):base + 2 * (l * 20 + c) + 2], 'little') & 0x1FF) + 0x20
                if avant != 0x20 and (l, c) not in cases:
                    raise ValueError('prologue %X rangée %d col %d : déborde sur l\'image' % (base, l, c))
                carte[l][c] = place[ch] - 0x20
        for l in range(19):
            for c in range(20):
                r[base + 2 * (l * 20 + c):base + 2 * (l * 20 + c) + 2] = carte[l][c].to_bytes(2, 'little')
        n += 1
    return n


def pv_pa(r):
    """HP -> PV, AP -> PA (combat).
    - « HP. » du haut de l'écran : tuiles 0x110EEE (H) et 0x110EFE (P + point), dégradé par rangée.
    - cadre « AP » de la barre : tuiles 0x32 / 0x33 de la planche des icônes (0x10E882 + 16 t) :
      on échange les deux lettres (P à gauche, A à droite), même dessin."""
    coul = {1: 1, 2: 2, 3: 3, 4: 3, 5: 2, 6: 1}         # couleur de chaque rangée du « HP. » d'origine
    P = {1: (1, 2, 3, 4, 5), 2: (1, 2, 5, 6), 3: (1, 2, 5, 6), 4: (1, 2, 5, 6), 5: (1, 2, 3, 4, 5), 6: (1, 2)}
    V = {1: (0, 1, 4, 5), 2: (0, 1, 4, 5), 3: (0, 1, 4, 5), 4: (0, 1, 4, 5), 5: (1, 2, 3, 4), 6: (2, 3)}
    h = lire(r, 0x110EEE)
    p = lire(r, 0x110EFE)
    point = [(y, x) for y in range(8) for x in range(6, 8) if p[y][x]]
    for y in range(8):
        for x in range(8):
            h[y][x] = coul[y] if y in P and x in P[y] else 0
            p[y][x] = coul[y] if y in V and x in V[y] else (p[y][x] if (y, x) in point else 0)
    ecrire(r, 0x110EEE, h)
    ecrire(r, 0x110EFE, p)
    base = 0x10E882
    a = lire(r, base + 16 * 0x32)
    b = lire(r, base + 16 * 0x33)
    na = [row[:] for row in a]
    nb = [row[:] for row in b]
    for y in range(8):
        na[y][1:7] = b[y][0:6]
        nb[y][0:6] = a[y][1:7]
    ecrire(r, base + 16 * 0x32, na)
    ecrire(r, base + 16 * 0x33, nb)
    return 2


# Étiquettes violettes des emplacements (hangar, boutique) : bloc ETIQ, police 4 x 5 (rangées 1-5).
# Moitié gauche = CÔTÉ (partagée par S et H), moitié droite = « : » + PARTIE (partagée par L et R)
# -> ordre imposé côté:partie : L:H -> G:M, R:H -> D:M, L:S -> G:É, R:S -> D:É.
MINI = {
    'G': ['.XXX', 'X...', 'X.XX', 'X..X', '.XXX'],
    'D': ['XXX.', 'X..X', 'X..X', 'X..X', 'XXX.'],
    'M': ['X..X', 'XXXX', 'XXXX', 'X..X', 'X..X'],
    'É': ['..X.', 'XXXX', 'XXX.', 'X...', 'XXXX'],
    'C': ['.XXX', 'X...', 'X...', 'X...', '.XXX'],
    'P': ['XXX.', 'X..X', 'XXX.', 'X...', 'X...'],
    'U': ['X..X', 'X..X', 'X..X', 'X..X', '.XX.'],
    'S': ['.XXX', 'X...', '.XX.', '...X', 'XXX.'],
    'a': ['....', '.XXX', 'X..X', 'X..X', '.XXX'],
    'c': ['....', '.XXX', 'X...', 'X...', '.XXX'],
}
# (tuile du bloc, lettre, colonne de la lettre, inversé)
EMPLACEMENTS = [
    (0x4A, 'G', 3, False), (0x48, 'D', 3, False), (0x50, 'M', 2, False), (0x49, 'É', 2, False),
    (0x5F, 'G', 3, True), (0x5D, 'D', 3, True), (0x60, 'M', 2, True), (0x5E, 'É', 2, True),
]
MOTS_EMPL = [(0x58, 'CPU'), (0x54, 'Sac')]          # Com / B-Pack (3 tuiles)


def emplacements(r):
    for t, ch, x0, inv in EMPLACEMENTS:
        px = lire(r, ETIQ + 16 * t)
        fond, encre = (1, 0) if inv else (2, 1)
        for y in range(1, 6):
            for x in range(x0, x0 + 4):
                px[y][x] = encre if MINI[ch][y - 1][x - x0] == 'X' else fond
        ecrire(r, ETIQ + 16 * t, px)
    for t0, mot in MOTS_EMPL:
        px = [lire(r, ETIQ + 16 * (t0 + k)) for k in range(3)]
        larg = 4 * len(mot) + len(mot) - 1
        x0 = 3 + (19 - larg) // 2
        for y in range(1, 6):
            for X in range(3, 22):
                px[X // 8][y][X % 8] = 2
            for i, ch in enumerate(mot):
                for k in range(4):
                    if MINI[ch][y - 1][k] == 'X':
                        X = x0 + 5 * i + k
                        px[X // 8][y][X % 8] = 1
        for k in range(3):
            ecrire(r, ETIQ + 16 * (t0 + k), px[k])
    return len(EMPLACEMENTS) + len(MOTS_EMPL)


def appliquer(r):
    emplacements(r)
    for t0, n, texte in ETIQUETTES:
        etiquette(r, t0, n, texte)
    # écran titre (JP : はじめから / つづきから)
    gras_simple(r, 0x118214, 6, 'Début')
    gras_simple(r, 0x118274, 6, 'Suite')
    detoure(r, 0x11B142, 10, 'APPUIE SUR A')
    return {'doris': dorothy_doris(r), 'etiquettes': len(ETIQUETTES), 'titre': 3, 'prologue': prologue(r), 'pv_pa': pv_pa(r)}
