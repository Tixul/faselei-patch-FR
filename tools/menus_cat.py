"""Catalogue des listes de menus : EN décodé + JP décodé (appariés par ordre dans chaque jeu).

    python -I -B tools/menus_cat.py ROM_EU ROM_JP > out/menus_cat.txt
Une liste = octets < 0x40 (en-tête éventuel 0x2x 0x00 sauté) terminés par FF, dans 0x4C000-0x52000.
Jeu retenu pour une liste EN : celui qui donne un « mot » (lettres, voyelle) ; JP : que des kana.
EN jeu k <-> JP jeu k-1 (l'EN a « ice » en plus, rang 1).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascii_txt as A  # noqa: E402
import menus           # noqa: E402

KANA = re.compile(r'^[぀-ヿー･ ]+$')


def jeux(d, chargeur, jp):
    out = []
    for pc, pp, adr, cap in menus.sites(d, chargeur):
        b = A.chaine(d, adr)
        # glyphes : `{` `}` hors emplacement ; FF xx (sonore) = 2 emplacements
        gl, kata, i = [], False, 0
        while i < len(b):
            c = b[i]
            if c == 0x7B:
                kata = True
            elif c == 0x7D:
                kata = False
            else:
                gl.append(A.lisible_jp(bytes(([0x7B] if kata else []) + [c])) if jp else chr(c))
            i += 1
        out.append((adr, gl))
    return out


def listes(d):
    out = []
    for m in re.finditer(rb'(?:[\x00-\x3f]{1,16}\xff)+', d[0x4C000:0x52000]):
        o = 0x4C000 + m.start()
        for p in re.finditer(rb'[\x00-\x3f]{1,16}\xff', m.group()):
            b = p.group()[:-1]
            a = o + p.start()
            if len(b) > 2 and b[0] >= 0x20 and b[1] == 0:
                a, b = a + 2, b[2:]
            out.append((a, b))
    return out


def decode(b, gl):
    if not b or max(b) >= len(gl):
        return None
    return ''.join(gl[i] for i in b)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    je, jj = jeux(en, 0x203C9C, False), jeux(jp, 0x203C37, True)
    le, lj = listes(en), listes(jp)
    for k, (adr, gl) in enumerate(je):
        if k == 1:
            continue
        kj = k - 1 if k >= 2 else k
        if kj >= len(jj):
            continue
        adj, glj = jj[kj]
        mots_en = [(a, decode(b, gl)) for a, b in le]
        mots_en = [(a, w) for a, w in mots_en
                   if w and re.fullmatch(r"[A-Za-z][A-Za-z .\-'0-9%]*", w) and re.search('[aeiouyAEIOUY]', w) and len(w) >= 2]
        mots_jp = [(a, decode(b, glj)) for a, b in lj]
        mots_jp = [(a, w) for a, w in mots_jp if w and KANA.match(w) and len(w) >= 2]
        print('== jeu EN %X « %s »  |  JP %X « %s »' % (adr, ''.join(gl), adj, ''.join(glj)))
        print('   EN :', ' '.join('%X=%s' % x for x in mots_en))
        print('   JP :', ' '.join('%X=%s' % x for x in mots_jp))


if __name__ == '__main__':
    main()
