"""Titres de chapitre (« Chap.1 / Dawn Giant »…) : 2 images de 20 tuiles de large, 1 chapitre = 48 px de haut.

Image = en-tête 14 octets (… 14 h …), carte 20 x h mots (0x2000 = vide, bit 15 = miroir H), puis tuiles 2 bpp.
  0x112EAE : h = 42 (chap. 1-7, 188 tuiles)   0x116574 : h = 39 (chap. 8-13 + « Chap.13 » final, 205 tuiles)
Bloc d'un chapitre : « Chap.N » (gardé : « Chap. » est français) en y 5-16, titre en dessous.
Police proportionnelle : ~220 tuiles pour 188 de place -> images RELOGÉES sur la puce 2 (voir ENTREES).
Lettres dessinées ici (traits de 2 px, capitales de 9 rangées, penchées d'1 px toutes les 4 rangées).
Titres d'après le JAPONAIS (Tixul 22/11 : « si tu changes celui-là, il faut tous les traduire »).

    python -I -B tools/titres_fr.py ROM_EN APERCU.png     (aperçu, n'écrit rien)
"""
import sys

IMAGES = [(0x112EAE, 0x2A), (0x116574, 0x27)]
# archive de ressources (pointeur RAM 0x4B10 = 0x284000) : paquet 3 (base 0x307DCE, 26 entrées),
# ressources 0x10 / 0x13 = ces 2 images (appel natif 0x231F9E, chap. < 8 -> 0x10). Entrée = u32 relatif
# à 0x307DCE + 4 + 4*26 = 0x307E3A -> image RELOGÉE sur la puce 2 (place illimitée).
ENTREES = [0x107E12, 0x107E1E]
BASE_REL = 0x307E3A

# titres français (d'après le japonais) : (image, bloc) -> lignes (20 caractères max)
TITRES = {
    (0, 0): ["Le Géant de l'aube"],                  # 黎明の巨人
    (0, 1): ['Interception !'],                       # 敵TSを迎撃せよ！
    (0, 2): ['Poursuite !', 'Le Météore rouge !'],    # 追撃！紅の流星！
    (0, 3): ['Le Champ de', 'bataille gris'],         # 灰色の戦場
    (0, 4): ['Le Jour', 'des Jackals'],               # ジャッカルズの日
    (0, 5): ['Duel à mort !', 'Entre mercenaires'],   # 死闘！傭兵vs傭兵
    (0, 6): ['Les roses', "s'effeuillent…"],          # 散りゆく薔薇に…
    (1, 0): ['Le Monstre du', 'fort Galeria'],        # ガレリア要塞の怪物
    (1, 1): ["La Riposte d'Alen"],                    # 逆襲のアレン
    (1, 2): ['La Veille de', 'la bataille'],          # 決戦前夜
    (1, 3): ['Elzam en flammes'],                     # 炎のエルザム
    (1, 4): ['La Montagne', 'du jugement'],           # 審判の山
    (1, 5): ["Combat d'hommes"],                      # 男の戦い
}
ENTETES = {(1, 6): 'Chap. final'}                     # 最終話 (l'anglais répétait « Chap.13 »)
BASES = {1: [34], 2: [33, 45]}    # le jeu affiche les rangées 0-2 (« Chap.N ») PUIS 3-5 : titre en y 24-47
BASE_ENTETE = 14

# (jambage, dessin) : dessin DROIT, 5 px de large max (6 pour m), jambage = rangées sous la base
P_ = {
    'A': (0, ['.XXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXXX', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX']),
    'C': (0, ['.XXXX', 'XX...', 'XX...', 'XX...', 'XX...', 'XX...', 'XX...', 'XX...', '.XXXX']),
    'D': (0, ['XXXXX.', 'XXX.XX'] + ['XX..XX'] * 5 + ['XXX.XX', 'XXXXX.']),
    'E': (0, ['XXXXX', 'XX...', 'XX...', 'XX...', 'XXXX.', 'XX...', 'XX...', 'XX...', 'XXXXX']),
    'G': (0, ['.XXXX', 'XX...', 'XX...', 'XX...', 'XX.XX', 'XX.XX', 'XX.XX', 'XX.XX', '.XXXX']),
    'I': (0, ['XX'] * 9),
    'J': (0, ['...XX'] * 6 + ['XX.XX', 'XX.XX', '.XXX.']),
    'L': (0, ['XX...'] * 8 + ['XXXXX']),
    'M': (0, ['XX...XX', 'XXX.XXX', 'XXXXXXX', 'XX.X.XX', 'XX...XX', 'XX...XX', 'XX...XX', 'XX...XX', 'XX...XX']),
    'P': (0, ['XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXX.', 'XX...', 'XX...', 'XX...', 'XX...']),
    'R': (0, ['XXXX.', 'XX.XX', 'XX.XX', 'XX.XX', 'XXXX.', 'XX.X.', 'XX.XX', 'XX.XX', 'XX.XX']),
    'V': (0, ['XX..XX'] * 6 + ['.XXXX.', '..XX..', '..XX..']),
    'a': (0, ['.XXX.', '...XX', '.XXXX', 'XX.XX', 'XX.XX', 'XX.XX', '.XXXX']),
    'b': (0, ['XX...'] * 3 + ['XXXX.'] + ['XX.XX'] * 5 + ['XXXX.']),
    'c': (0, ['.XXXX'] + ['XX...'] * 5 + ['.XXXX']),
    'd': (0, ['...XX'] * 3 + ['.XXXX'] + ['XX.XX'] * 5 + ['.XXXX']),
    'e': (0, ['.XXX.', 'XX.XX', 'XX.XX', 'XXXXX', 'XX...', 'XX...', '.XXXX']),
    'f': (0, ['..XXX', '.XX..', '.XX..', 'XXXX.'] + ['.XX..'] * 6),
    'g': (2, ['.XXXX'] + ['XX.XX'] * 5 + ['.XXXX', '...XX', '.XXX.']),
    'h': (0, ['XX...'] * 3 + ['XXXX.'] + ['XX.XX'] * 6),
    'i': (0, ['XX', '..'] + ['XX'] * 7),
    'j': (2, ['..XX', '....'] + ['..XX'] * 8 + ['XXX.']),
    'k': (0, ['XX...'] * 3 + ['XX.XX', 'XX.XX', 'XXXX.', 'XXX..', 'XXXX.', 'XX.XX', 'XX.XX']),
    'l': (0, ['XX'] * 10),
    'm': (0, ['XXXXXXX.'] + ['XX.XX.XX'] * 6),
    'n': (0, ['XXXX.'] + ['XX.XX'] * 6),
    'o': (0, ['.XXX.'] + ['XX.XX'] * 5 + ['.XXX.']),
    'p': (2, ['XXXX.'] + ['XX.XX'] * 5 + ['XXXX.', 'XX...', 'XX...']),
    'r': (0, ['XX.XX', 'XXX..'] + ['XX...'] * 5),
    's': (0, ['.XXXX', 'XX...', 'XX...', '.XXX.', '...XX', '...XX', 'XXXX.']),
    't': (0, ['.XX..', '.XX..', 'XXXX.'] + ['.XX..'] * 5 + ['..XXX']),
    'u': (0, ['XX.XX'] * 6 + ['.XXXX']),
    'v': (0, ['XX.XX'] * 5 + ['.XXX.', '..X..']),
    'z': (0, ['XXXXX', '...XX', '..XX.', '.XX..', 'XX...', 'XX...', 'XXXXX']),
    '!': (0, ['XX'] * 6 + ['..', 'XX', 'XX']),
    "'": (-6, ['XX', 'XX', '.X']),            # jambage négatif = posé en haut
    '.': (0, ['XX', 'XX']),
    '…': (0, ['XX.XX.XX', 'XX.XX.XX']),
}
ACCENTS = {'é': ('e', ['..XX', '.XX.']), 'à': ('a', ['XX..', '.XX.'])}


def image(rom, a, h):
    m0 = a + 14
    t0 = m0 + 0x28 * h
    P = [[0] * 160 for _ in range(h * 8)]
    for r in range(h):
        for c in range(20):
            w = int.from_bytes(rom[m0 + 0x28 * r + 2 * c:m0 + 0x28 * r + 2 * c + 2], 'little')
            if w == 0x2000:
                continue
            o = t0 + 16 * (w & 0x1FF)
            for y in range(8):
                v = int.from_bytes(rom[o + 2 * y:o + 2 * y + 2], 'little')
                for x in range(8):
                    xx = 7 - x if w & 0x8000 else x
                    yy = 7 - y if w & 0x4000 else y
                    P[r * 8 + yy][c * 8 + xx] = (v >> (14 - 2 * x)) & 3
    return P


def penche(r):
    return r // 4


def police():
    """{car: points (y relatif à la base, x dans la case de 8 px)}."""
    pol = {}
    for ch, (sous, dessin) in P_.items():
        n = len(dessin)
        larg = max(len(l) for l in dessin)
        dx = 0 if larg >= 6 else (5 - larg) // 2 + 1 if larg < 5 else 1
        if ch == '…':
            dx = 0
        pts = set()
        for i, l in enumerate(dessin):
            r = n - 1 - i - sous
            for j, v in enumerate(l):
                if v == 'X':
                    pts.add((-r, dx + j + (0 if ch == '…' else penche(r))))
        pol[ch] = pts
    for ch, (base, acc) in ACCENTS.items():
        pts = set(pol[base])
        haut = min(p[0] for p in pts)
        for i, l in enumerate(acc):
            y = haut - 1 - len(acc) + i
            for j, v in enumerate(l):
                if v == 'X':
                    pts.add((y, 1 + j + penche(-y)))
        pol[ch] = pts
    manque = {ch for ls in list(TITRES.values()) + [[t] for t in ENTETES.values()] for l in ls for ch in l
              if ch != ' ' and ch not in pol}
    if manque:
        raise ValueError('titres : lettres manquantes %s' % ''.join(sorted(manque)))
    return pol


ESPACE = 4


def avance(pol, ch):
    if ch == ' ':
        return ESPACE
    xs = [b for a, b in pol[ch]]
    return max(xs) - min(xs) + 2


def largeur(pol, txt):
    return sum(avance(pol, ch) for ch in txt) - 1


def ecrire(P, pol, txt, y_base):
    w = largeur(pol, txt)
    if w > 158:
        raise ValueError('titre « %s » : %d px > 158' % (txt, w))
    x = (160 - w) // 2
    for ch in txt:
        if ch != ' ':
            x0 = min(b for a, b in pol[ch])
            for a, b in pol[ch]:
                if 0 <= y_base + a < len(P):
                    P[y_base + a][x + b - x0] = 3
        x += avance(pol, ch)


def recomposer(rom, pol):
    out = []
    for k, (a, h) in enumerate(IMAGES):
        P = image(rom, a, h)
        for (kk, blk), lignes in TITRES.items():
            if kk != k:
                continue
            y = blk * 48
            for yy in range(y + 17, min(y + 48, len(P))):
                P[yy] = [0] * 160
            for t, b in zip(lignes, BASES[len(lignes)]):
                ecrire(P, pol, t, y + b)
        for (kk, blk), t in ENTETES.items():
            if kk != k:
                continue
            y = blk * 48
            for yy in range(y, min(y + 17, len(P))):
                P[yy] = [0] * 160
            ecrire(P, pol, t, y + BASE_ENTETE)
        out.append(P)
    return out


def tuiles(P):
    """Carte + tuiles dédoublonnées (miroir H compris), dans l'ordre de lecture."""
    h = len(P) // 8
    liste, index, carte = [], {}, []
    for r in range(h):
        for c in range(20):
            t = tuple(tuple(P[r * 8 + y][c * 8 + x] for x in range(8)) for y in range(8))
            if not any(any(l) for l in t):
                carte.append(0x2000)
                continue
            miroir = tuple(tuple(reversed(l)) for l in t)
            if t in index:
                carte.append(index[t])
            elif miroir in index:
                carte.append(index[miroir] | 0x8000)
            else:
                index[t] = len(liste)
                liste.append(t)
                carte.append(index[t])
    return carte, liste


def nb_tuiles(rom, a, h):
    m0 = a + 14
    mots = [int.from_bytes(rom[m0 + 2 * i:m0 + 2 * i + 2], 'little') for i in range(20 * h)]
    return max(w & 0x1FF for w in mots if w != 0x2000) + 1


def appliquer(r, libre):
    """Écrit les 2 images recomposées sur la puce 2 à partir de `libre` (fichier). Renvoie le nouveau libre."""
    pol = police()
    images = recomposer(r, pol)
    stats = []
    for (a, h), P, ent in zip(IMAGES, images, ENTREES):
        assert int.from_bytes(r[ent:ent + 4], 'little') + BASE_REL == a + 0x200000, 'entrée %X inattendue' % ent
        carte, liste = tuiles(P)
        if len(liste) > 0x200 - 0x90:
            raise ValueError('titres %X : %d tuiles (VRAM 0x90+)' % (a, len(liste)))
        blob = bytearray(r[a:a + 14])
        blob[6:8] = len(liste).to_bytes(2, 'little')          # nombre de tuiles (0xBC / 0xCD d'origine)
        for w in carte:
            blob += w.to_bytes(2, 'little')
        for t in liste:
            for y in range(8):
                w = 0
                for x in range(8):
                    w |= t[y][x] << (14 - 2 * x)
                blob += w.to_bytes(2, 'little')
        libre += libre & 1                                    # alignement pair
        r[libre:libre + len(blob)] = blob
        cpu = libre - 0x200000 + 0x800000
        r[ent:ent + 4] = (cpu - BASE_REL).to_bytes(4, 'little')
        libre += len(blob)
        stats.append((len(liste), nb_tuiles(r, a, h)))
    return libre, stats


def apercu(rom, sortie):
    from PIL import Image
    images = recomposer(rom, police())
    H = max(len(P) for P in images)
    im = Image.new('RGB', (330, H), (60, 0, 60))
    for k, P in enumerate(images):
        for y, l in enumerate(P):
            for x, v in enumerate(l):
                if v:
                    im.putpixel((k * 170 + x, y), (255, 255, 255))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(sortie)


if __name__ == '__main__':
    rom = bytearray(open(sys.argv[1], 'rb').read())
    apercu(rom, sys.argv[2])
    rom += bytes(0x400000 - len(rom))
    print(appliquer(rom, 0x3F0000))
