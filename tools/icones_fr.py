"""Icônes des commandes de combat (2 lettres) : Fw Da Bc… -> Av Fo Re…

Planche (struct 0x10E706) : carte 18 x 9 mots à 0x10E73E, puis 100 tuiles à 0x10E882 (VRAM 0x90+).
Table commande -> case : 0x4FAD8 (index (cmd>>4)*9 + (cmd&15) ; case = rangée<<4 | colonne/2).
Icône = 2 x 2 tuiles ; les tuiles sont DÉDOUBLONNÉES (une moitié de lettre sert à plusieurs icônes).
On recompose chaque icône (cadre vide + 2 lettres, ombre couleur 3 sous chaque trait) puis on
redistribue les tuiles dans les seuls numéros déjà réservés aux icônes (la tuile 0 sert ailleurs : intacte).

    python -I -B tools/icones_fr.py ROM.ngc APERCU.png      (aperçu avant/après, sans rien écrire)
"""
import sys

SH = 0x10E73E
T = 0x10E882
W = 18

# case -> code français (commandes = noms courts / descriptions du haut de l'écran)
CODES = {
    0x00: 'Av', 0x01: 'Fo', 0x02: 'Re', 0x03: 'PG', 0x04: 'PD', 0x05: 'GG', 0x06: 'GD', 0x07: 'DT', 0x08: 'At',
    0x20: 'A1', 0x21: 'A2', 0x22: 'A3', 0x23: 'A4', 0x24: 'A5', 0x25: 'A6', 0x26: 'Vi', 0x27: 'Ch',
    0x40: 'Gd', 0x41: 'Bc', 0x42: 'E1', 0x43: 'E2', 0x44: 'E3',
    0x60: 'Rf', 0x61: 'Rc', 0x62: 'An', 0x63: 'EM', 0x64: 'PM', 0x65: 'EB', 0x66: 'Ob',
}

# glyphes : 8 rangées (lettres du jeu : capitales 8 px, minuscules sur les 5 du bas), X = encre
G = {
    'A': ['.XXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXXX', 'XX.XX', 'XX.XX', 'XX.XX'],
    'B': ['XXXX.', 'XX.XX', 'XX.XX', 'XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXX.'],
    'C': ['.XXX.', 'XX.XX', 'XX...', 'XX...', 'XX...', 'XX...', 'XX.XX', '.XXX.'],
    'D': ['XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXX.'],
    'E': ['XXXX', 'XX..', 'XX..', 'XXX.', 'XX..', 'XX..', 'XX..', 'XXXX'],
    'F': ['XXXX', 'XX..', 'XX..', 'XXX.', 'XX..', 'XX..', 'XX..', 'XX..'],
    'G': ['.XXX.', 'XX.XX', 'XX...', 'XX...', 'XX.XX', 'XX.XX', 'XX.XX', '.XXXX'],
    'M': ['X...X', 'XX.XX', 'XXXXX', 'X.X.X', 'X.X.X', 'X...X', 'X...X', 'X...X'],
    'O': ['.XXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', '.XXX.'],
    'P': ['XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXX.', 'XX...', 'XX...', 'XX...'],
    'R': ['XXXX.', 'XX.XX', 'XX.XX', 'XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX'],
    'T': ['XXXXX', '.XX..', '.XX..', '.XX..', '.XX..', '.XX..', '.XX..', '.XX..'],
    'V': ['XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', '.XXX.', '..X..'],
    'b': ['XX...', 'XX...', 'XX...', 'XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXX.'],
    'c': ['....', '....', '....', '.XXX', 'XX..', 'XX..', 'XX..', '.XXX'],
    'd': ['...XX', '...XX', '...XX', '.XXXX', 'XX.XX', 'XX.XX', 'XX.XX', '.XXXX'],
    'e': ['.....', '.....', '.....', '.XXX.', 'XX.XX', 'XXXXX', 'XX...', '.XXXX'],
    'f': ['..XX', '.XX.', '.XX.', 'XXXX', '.XX.', '.XX.', '.XX.', '.XX.'],
    'h': ['XX...', 'XX...', 'XX...', 'XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX'],
    'i': ['.XX', '...', '...', 'XX.', '.XX', '.XX', '.XX', '.XX'],
    'n': ['.....', '.....', '.....', 'XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX'],
    'o': ['.....', '.....', '.....', '.XXX.', 'XX.XX', 'XX.XX', 'XX.XX', '.XXX.'],
    't': ['....', '.XX.', '.XX.', 'XXXX', '.XX.', '.XX.', '.XX.', '..XX'],
    'v': ['.....', '.....', '.....', 'XX.XX', 'XX.XX', 'XX.XX', '.XXX.', '..X..'],
    '1': ['.XX.', 'XXX.', '.XX.', '.XX.', '.XX.', '.XX.', '.XX.', '.XX.'],
    '2': ['.XXX.', 'XX.XX', '...XX', '..XX.', '.XX..', 'XX...', 'XX...', 'XXXXX'],
    '3': ['.XXX.', 'XX.XX', '...XX', '..XX.', '...XX', '...XX', 'XX.XX', '.XXX.'],
    '4': ['...XX', '..XXX', '.XXXX', 'XX.XX', 'XX.XX', 'XXXXX', '...XX', '...XX'],
    '5': ['XXXXX', 'XX...', 'XX...', 'XXXX.', '...XX', '...XX', 'XX.XX', '.XXX.'],
    '6': ['.XXX.', 'XX.XX', 'XX...', 'XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', '.XXX.'],
}


def mot(r, rg, c):
    a = SH + 2 * (rg * W + c)
    return int.from_bytes(r[a:a + 2], 'little')


def tuile(r, t):
    o = T + 16 * t
    return [[(int.from_bytes(r[o + 2 * y:o + 2 * y + 2], 'little') >> (14 - 2 * x)) & 3 for x in range(8)]
            for y in range(8)]


def ecrire_tuile(r, t, px):
    o = T + 16 * t
    for y in range(8):
        w = 0
        for x in range(8):
            w |= (px[y][x] & 3) << (14 - 2 * x)
        r[o + 2 * y:o + 2 * y + 2] = w.to_bytes(2, 'little')


def cases(case):
    rg, c = case >> 4, (case & 15) * 2
    return [(rg, c), (rg, c + 1), (rg + 1, c), (rg + 1, c + 1)]


def icone(r, case):
    px = [[0] * 16 for _ in range(16)]
    for q, (rg, c) in enumerate(cases(case)):
        w = mot(r, rg, c)
        assert w & 0xC000 == 0, 'retournement inattendu'
        tp = tuile(r, w & 0x1FF)
        for y in range(8):
            for x in range(8):
                px[(q // 2) * 8 + y][(q % 2) * 8 + x] = tp[y][x]
    return px


def cadre_vide(r):
    """Cadre d'icône sans lettres : celui de Fw, zone des lettres (rangées 4-12, colonnes 2-13) en fond."""
    px = [row[:] for row in icone(r, 0x00)]
    for y in range(4, 13):
        for x in range(2, 14):
            px[y][x] = 2
    # bord gauche : encoche (colonnes 0-1) identique sur toutes les icônes d'origine -> gardée
    return px


def composer(fond, code):
    px = [row[:] for row in fond]
    encre = set()
    g1, g2 = G[code[0]], G[code[1]]
    x1 = 2
    x2 = 13 - len(g2[0])
    for g, x0 in ((g1, x1), (g2, x2)):
        for y, ligne in enumerate(g):
            for k, ch in enumerate(ligne):
                if ch == 'X':
                    encre.add((4 + y, x0 + k))
    if x1 + len(g1[0]) >= x2:
        raise ValueError('icône %s : lettres collées' % code)
    for (y, x) in encre:
        px[y][x] = 1
    for (y, x) in encre:                      # ombre (couleur 3) sous chaque trait
        if (y + 1, x) not in encre and y + 1 <= 12:
            px[y + 1][x] = 3
    return px


def quarts(px):
    return [tuple(tuple(px[(q // 2) * 8 + y][(q % 2) * 8 + x] for x in range(8)) for y in range(8))
            for q in range(4)]


def appliquer(r):
    fond = cadre_vide(r)
    # numéros de tuiles réservés aux icônes (hors tuile partagée avec le reste de la planche)
    toutes = {(rg, c) for rg in range(9) for c in range(W)}
    des_icones = set()
    for case in CODES:
        des_icones |= set(cases(case))
    utilisees = {mot(r, rg, c) & 0x1FF for (rg, c) in des_icones}
    ailleurs = {mot(r, rg, c) & 0x1FF for (rg, c) in toutes - des_icones}
    libres = sorted(utilisees - ailleurs)
    nouvelles = {}
    plan = []
    for case, code in CODES.items():
        for (rg, c), q in zip(cases(case), quarts(composer(fond, code))):
            if q not in nouvelles:
                if len(nouvelles) >= len(libres):
                    raise ValueError('icônes : plus de %d tuiles nécessaires' % len(libres))
                nouvelles[q] = libres[len(nouvelles)]
            plan.append((rg, c, nouvelles[q]))
    for q, t in nouvelles.items():
        ecrire_tuile(r, t, [list(l) for l in q])
    for rg, c, t in plan:
        a = SH + 2 * (rg * W + c)
        w = int.from_bytes(r[a:a + 2], 'little')
        r[a:a + 2] = ((w & ~0x1FF) | t).to_bytes(2, 'little')
    return len(nouvelles), len(libres)


def apercu(avant, apres, sortie):
    from PIL import Image
    pal = [(255, 255, 255), (230, 200, 60), (60, 140, 60), (0, 0, 0)]
    im = Image.new('RGB', (len(CODES) * 18, 34), (255, 0, 255))
    for i, case in enumerate(CODES):
        for k, rom in enumerate((avant, apres)):
            px = icone(rom, case)
            for y in range(16):
                for x in range(16):
                    im.putpixel((i * 18 + x, k * 18 + y), pal[px[y][x]])
    im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(sortie)


if __name__ == '__main__':
    rom = bytearray(open(sys.argv[1], 'rb').read())
    avant = bytes(rom)
    print(appliquer(rom))
    apercu(avant, rom, sys.argv[2])
