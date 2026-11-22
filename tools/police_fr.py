"""Lettres accentuées françaises dans la police 8x8 1 bit/pixel de Faselei!.

Police : fichier 0x110466 + code*8 (CPU 0x310466, pointeur RAM 0x454E), code = ASCII - 0x20.
Les codes 0x60-0xFF contiennent encore les kana de la version japonaise, jamais utilisés
par le texte anglais : on remplace les katakana 0x80.. par les accents.

    python -I -B tools/police_fr.py ROM_EU SORTIE.png   (planche de contrôle)
"""
import sys

POLICE = 0x110466


def _g(lignes):
    out = []
    for l in lignes:
        v = 0
        for i, ch in enumerate(l.ljust(8, '.')):
            if ch == '#':
                v |= 0x80 >> i
        out.append(v)
    assert len(out) == 8
    return bytes(out)


E_MIN = ['.####...', '#....#..', '#.####..', '#.......', '.#####..']   # lignes 2-6 de « e »
A_MIN = ['.#####..', '#....#..', '#....#..', '.###.#..']               # lignes 3-6 de « a »
U_MIN = ['#....#..', '#....#..', '#....#..', '.#####..']
O_MIN = ['.####...', '#....#..', '#....#..', '.####...']
C_MIN = ['.####...', '#.......', '#.......', '.#####..']
I_TIGE = ['...#....', '...#....', '...#....']                         # lignes 4-6 de « i »
E_MAJ = ['######..', '#.......', '#.###...', '#.......', '######..']          # 5 lignes
A_MAJ = ['.####...', '#....#..', '#.####..', '#....#..', '#....#..']
C_MAJ = ['.####...', '#....#..', '#.......', '#....#..', '.####...']

AIGU2 = ['....#...', '...#....']
GRAVE2 = ['.#......', '..#.....']
CIRC2 = ['..##....', '.#..#...']
VIDE = ['........']

GLYPHES = {
    # « e » commence ligne 2 : accent lignes 0-1
    'é': (0x80, _g(AIGU2 + E_MIN + VIDE)),
    'è': (0x81, _g(GRAVE2 + E_MIN + VIDE)),
    'ê': (0x82, _g(CIRC2 + E_MIN + VIDE)),
    'ë': (0x83, _g(VIDE + ['.#..#...'] + E_MIN + VIDE)),
    # a, u, o commencent ligne 3 : accent lignes 0-1, ligne 2 vide
    'à': (0x84, _g(GRAVE2 + VIDE + A_MIN + VIDE)),
    'â': (0x85, _g(CIRC2 + VIDE + A_MIN + VIDE)),
    'ù': (0x86, _g(GRAVE2 + VIDE + U_MIN + VIDE)),
    'û': (0x87, _g(CIRC2 + VIDE + U_MIN + VIDE)),
    'ô': (0x88, _g(CIRC2 + VIDE + O_MIN + VIDE)),
    'î': (0x89, _g(['...#....', '..#.#...', '........', '........'] + I_TIGE + VIDE)),
    'ï': (0x8A, _g(VIDE + ['..#.#...', '........', '........'] + I_TIGE + VIDE)),
    'ç': (0x8B, _g(VIDE * 3 + C_MIN + ['..#.....'])),
    # capitales sur 5 lignes (2-6), accent lignes 0-1
    'É': (0x8C, _g(AIGU2 + E_MAJ + VIDE)),
    'È': (0x8D, _g(GRAVE2 + E_MAJ + VIDE)),
    'Ê': (0x8E, _g(CIRC2 + E_MAJ + VIDE)),
    'À': (0x8F, _g(GRAVE2 + A_MAJ + VIDE)),
    'Ç': (0x90, _g(VIDE + ['.####...', '#....#..', '#.......', '#.......', '#....#..', '.####...', '..#.....'])),
    'œ': (0x91, _g(VIDE * 3 + ['.##.##..', '#..#..#.', '#..###..', '.##.###.', '........'])),
}

ACCENTS = {ch: code for ch, (code, g) in GLYPHES.items()}
ACCENTS['…'] = 0x20          # « @ » du jeu = points de suspension
ACCENTS['«'] = ord('"') - 0x20
ACCENTS['»'] = ord('"') - 0x20
ACCENTS['’'] = ord("'") - 0x20


def appliquer(rom):
    for ch, (code, g) in GLYPHES.items():
        rom[POLICE + code * 8:POLICE + code * 8 + 8] = g


def main():
    from PIL import Image
    rom = bytearray(open(sys.argv[1], 'rb').read())
    appliquer(rom)
    txt = 'Déjà vu ! Où ça ? Garçon, élève, fenêtre, Noël, âme, sûr, rôle, île, maïs. ÉÈÊÀÇ cœur'
    codes = []
    for ch in txt:
        codes.append(ACCENTS[ch] if ch in ACCENTS else ord(ch) - 0x20)
    W = 32
    im = Image.new('L', (W * 8, 8 * ((len(codes) + W - 1) // W)), 0)
    for i, c in enumerate(codes):
        for y in range(8):
            b = rom[POLICE + c * 8 + y]
            for x in range(8):
                if b & (0x80 >> x):
                    im.putpixel(((i % W) * 8 + x, (i // W) * 8 + y), 255)
    im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(sys.argv[2])
    print(sys.argv[2])


if __name__ == '__main__':
    main()
