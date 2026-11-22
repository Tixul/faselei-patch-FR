"""Légendes de l'intro animée (avant l'écran titre) : « Fortress Galleria », « Sho! when this war ends… »,
« Show me… whether you are my enemy!! », « Arms all green!! … Sortie!! » (en anglais dans les DEUX
versions, japonaise et européenne ; l'européenne a changé deux phrases). Traduites d'après le japonais.

Images 20 x 19 : carte de mots (0x2000 = case vide, bits 0-8 = indice de tuile, 9-12 = palette,
15 = miroir H), tuiles 2 bits/pixel à TUILES + 16 x indice. Le texte est écrit dans une police fine
(encre 3, fond 0) ; chaque case de texte a sa tuile propre.
Méthode : les tuiles des cases de texte d'origine (utilisées NULLE PART ailleurs dans les cartes qui
partagent ces tuiles) forment la réserve ; le français est composé avec la police P ci-dessous, découpé
en cases, chaque case non vide reçoit une tuile de la réserve (cases identiques partagées) ; les
anciennes cases de texte sont vidées. Tout reste sur place (puce 1), rien n'est déplacé.

    python -I -B tools/intro_fr.py ROM_EU APERCU.png       (aperçu avant/après, n'écrit rien)
"""

# Police fine (style de l'intro) : 7 rangées = lignes 1 à 7 de la case (ligne 0 vide).
# Minuscules : hauteur d'x lignes 3-6, hampes dès la ligne 1, jambages ligne 7. Espace entre lettres : 1.
_ = '.'
P = {
    'A': ['.333.', '3...3', '3...3', '33333', '3...3', '3...3', '.....'],
    'F': ['33333', '3....', '3....', '3333.', '3....', '3....', '.....'],
    'G': ['.3333', '3....', '3....', '3..33', '3...3', '.3333', '.....'],
    'M': ['3...3', '33.33', '3.3.3', '3...3', '3...3', '3...3', '.....'],
    'P': ['3333.', '3...3', '3...3', '3333.', '3....', '3....', '.....'],
    'S': ['.3333', '3....', '.333.', '....3', '....3', '3333.', '.....'],
    'V': ['3...3', '3...3', '3...3', '3...3', '.3.3.', '..3..', '.....'],
    'a': ['.....', '.....', '.333.', '....3', '.3333', '.3333', '.....'],
    'à': ['.3...', '..3..', '.333.', '....3', '.3333', '.3333', '.....'],
    'c': ['....', '....', '.333', '3...', '3...', '.333', '....'],
    'd': ['....3', '....3', '.3333', '3...3', '3...3', '.3333', '.....'],
    'e': ['....', '....', '.33.', '3333', '3...', '.333', '....'],
    'é': ['..3.', '.3..', '.33.', '3333', '3...', '.333', '....'],
    'f': ['..33', '.3..', '3333', '.3..', '.3..', '.3..', '....'],
    'g': ['.....', '.....', '.3333', '3...3', '3...3', '.3333', '3333.'],
    'h': ['3....', '3....', '3333.', '3...3', '3...3', '3...3', '.....'],
    'i': ['3', '.', '3', '3', '3', '3', '.'],
    'l': ['3', '3', '3', '3', '3', '3', '.'],
    'm': ['.....', '.....', '33.3.', '3.3.3', '3.3.3', '3.3.3', '.....'],
    'n': ['....', '....', '333.', '3..3', '3..3', '3..3', '....'],
    'o': ['....', '....', '.33.', '3..3', '3..3', '.33.', '....'],
    'p': ['....', '....', '333.', '3..3', '3..3', '333.', '3...'],
    'q': ['....', '....', '.333', '3..3', '3..3', '.333', '...3'],
    'r': ['...', '...', '3.3', '33.', '3..', '3..', '...'],
    's': ['....', '....', '.333', '33..', '..33', '333.', '....'],
    't': ['...', '.3.', '333', '.3.', '.3.', '..3', '...'],
    'u': ['....', '....', '3..3', '3..3', '3..3', '.333', '....'],
    'v': ['.....', '.....', '3...3', '3...3', '.3.3.', '..3..', '.....'],
    'y': ['....', '....', '3..3', '3..3', '3..3', '.333', '333.'],
    '!': ['3', '3', '3', '3', '.', '3', '.'],
    '.': ['.', '.', '.', '.', '.', '3', '.'],
    '…': ['.....', '.....', '.....', '.....', '.....', '3.3.3', '.....'],
    '-': ['...', '...', '...', '333', '...', '...', '...'],
}
ESPACE = 3

# (carte, tuiles, rangées de texte d'origine, [(rangée, alignement, x, texte)]) ;
# alignement 'g' : x = 1re colonne de pixels ; 'd' : x = dernière colonne de pixels + 1.
# Adresses fichier de la ROM européenne.
LEGENDES = [
    # « Ft. Galeria » (JP « Fortress Galleria ») : vue du fort
    (0x1C0FC3, 0x1C0FC3 + 760, (16,), [(16, 'd', 150, 'Fort Galeria')]),
    # « Sho! / when this war ends... »
    (0x1C2009, 0x1C2009 + 760, (2, 3), [(2, 'g', 8, 'Sho!'), (3, 'g', 8, 'quand la guerre finira…')]),
    # EU « Let's see how tough / you really are! » ; JP « Show me... / whether you are / my enemy!! »
    # (= voyons si tu vaux d'être mon adversaire)
    (0x1C53B9, 0x1C53B9 + 760, (3, 4), [(3, 'd', 152, 'Voyons voir…'), (4, 'd', 152, 'si tu es à ma hauteur!!')]),
    # EU « All systems go! / Descent preparation / completed! / Move out! » (carte superposée 0x1C6581,
    # tuiles de l'image 0x1C6879) ; JP « Arms all green!! / Descent preparation / is completed. / Sortie!! »
    (0x1C6581, 0x1C6879 + 760, (11, 13, 14, 16),
     [(11, 'g', 8, 'Armes au vert!!'), (13, 'g', 8, 'Préparatifs de largage'), (14, 'g', 8, 'terminés.'),
      (16, 'g', 8, 'Sortie!!')]),
]
# autres cartes qui utilisent les mêmes tuiles (une tuile de texte ne doit servir qu'au texte)
PARTAGE = {0x1C6581: (0x1C6879,)}


def mot(r, a):
    return r[a] | r[a + 1] << 8


def largeur(txt):
    return sum(ESPACE + 1 if ch == ' ' else len(P[ch][0]) + 1 for ch in txt) - 1


def composer(txt):
    """Bande de 8 lignes (liste de listes de pixels)."""
    w = largeur(txt)
    px = [[0] * w for _ in range(8)]
    x = 0
    for ch in txt:
        if ch == ' ':
            x += ESPACE + 1
            continue
        g = P[ch]
        for y, row in enumerate(g):
            for i, c in enumerate(row):
                if c == '3':
                    px[1 + y][x + i] = 3
        x += len(g[0]) + 1
    return px


def tuile(px8):
    """8 lignes de 8 pixels -> 16 octets (u16 petit-boutiste, pixel x = bits 14-2x)."""
    out = bytearray()
    for row in px8:
        v = 0
        for x, p in enumerate(row):
            v |= p << (14 - 2 * x)
        out += v.to_bytes(2, 'little')
    return bytes(out)


def appliquer(r):
    n = 0
    for carte, tuiles, rangees, lignes in LEGENDES:
        cases = [(l, c) for l in rangees for c in range(20) if mot(r, carte + 2 * (l * 20 + c)) != 0x2000]
        reserve = []
        for l, c in cases:
            t = mot(r, carte + 2 * (l * 20 + c)) & 0x1FF
            if t not in reserve:
                reserve.append(t)
        palette = mot(r, carte + 2 * (cases[0][0] * 20 + cases[0][1])) & 0x1E00
        # une tuile de la réserve ne doit pas servir ailleurs
        for m in (carte,) + PARTAGE.get(carte, ()):
            for k in range(380):
                if m == carte and (k // 20, k % 20) in cases:
                    continue
                w = mot(r, m + 2 * k)
                if w != 0x2000 and (w & 0x1FF) in reserve:
                    raise ValueError('intro %X : tuile %X partagée avec l\'image' % (carte, w & 0x1FF))
        for l, c in cases:
            r[carte + 2 * (l * 20 + c):carte + 2 * (l * 20 + c) + 2] = (0x2000).to_bytes(2, 'little')
        dessins = {}
        libres = list(reserve)
        for l, al, x, txt in lignes:
            px = composer(txt)
            w = len(px[0])
            x0 = x if al == 'g' else x - w
            if x0 < 0 or x0 + w > 160:
                raise ValueError('intro %X : « %s » sort de l\'écran (%d px)' % (carte, txt, w))
            for c in range(x0 // 8, (x0 + w - 1) // 8 + 1):
                if mot(r, carte + 2 * (l * 20 + c)) != 0x2000:
                    raise ValueError('intro %X : case %d,%d occupée' % (carte, l, c))
                bloc = [[px[y][X - x0] if 0 <= X - x0 < w else 0 for X in range(c * 8, c * 8 + 8)]
                        for y in range(8)]
                data = tuile(bloc)
                if data == bytes(16):
                    continue
                if data not in dessins:
                    if not libres:
                        raise ValueError('intro %X : plus de %d tuiles nécessaires' % (carte, len(reserve)))
                    t = libres.pop(0)
                    dessins[data] = t
                    r[tuiles + 16 * t:tuiles + 16 * t + 16] = data
                r[carte + 2 * (l * 20 + c):carte + 2 * (l * 20 + c) + 2] = \
                    (dessins[data] | palette).to_bytes(2, 'little')
        for t in libres:                                    # tuiles devenues inutiles : vidées
            r[tuiles + 16 * t:tuiles + 16 * t + 16] = bytes(16)
        n += 1
    return n


def rendu(r, carte, tuiles):
    from PIL import Image
    im = Image.new('L', (160, 152), 0)
    px = im.load()
    for l in range(19):
        for c in range(20):
            w = mot(r, carte + 2 * (l * 20 + c))
            if w == 0x2000:
                continue
            off = tuiles + 16 * (w & 0x1FF)
            for y in range(8):
                v = mot(r, off + 2 * y)
                for x in range(8):
                    p = (v >> (14 - 2 * x)) & 3
                    px[c * 8 + (7 - x if w & 0x8000 else x), l * 8 + y] = 85 * p
    return im


def main():
    import sys
    from PIL import Image
    rom = bytearray(open(sys.argv[1], 'rb').read())
    avant = [rendu(rom, c, t) for c, t, _, _ in LEGENDES]
    appliquer(rom)
    apres = [rendu(rom, c, t) for c, t, _, _ in LEGENDES]
    sh = Image.new('L', (164 * len(LEGENDES), 308), 128)
    for k, (a, b) in enumerate(zip(avant, apres)):
        sh.paste(a, (164 * k, 0))
        sh.paste(b, (164 * k, 156))
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(sys.argv[2])
    print(sys.argv[2])


if __name__ == '__main__':
    main()
