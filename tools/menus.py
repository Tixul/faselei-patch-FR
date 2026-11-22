"""Menus : jeux de glyphes (chargeur 0x203C9C) + listes d'indices.

Appel type : `0B cc 00` (pushw capacité) `0B hh 00` (pushw mot haut de l'adresse, 0x0024)
`0B ll mm` (pushw mot bas) ... `1D 9C 3C 20` (call 0x203C9C).
    python -I -B tools/menus.py ROM_EU ROM_JP
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascii_txt as A  # noqa: E402

APPEL = re.compile(rb'\x0b(.)\x00\x0b(.)\x00\x0b(..)', re.S)


def sites(d, chargeur=0x203C9C):
    """[(position de l'appel, position des 3 pushw, adresse fichier, capacité)]"""
    out = []
    pat = bytes([0x1D]) + chargeur.to_bytes(3, 'little')
    i = 0
    while (i := d.find(pat, i)) >= 0:
        fen = d[i - 24:i]
        best = None
        for m in APPEL.finditer(fen):
            cap, hi, lo = m.group(1)[0], m.group(2)[0], int.from_bytes(m.group(3), 'little')
            adr = (hi << 16 | lo) - 0x200000
            if 0 <= adr < 0x200000:
                best = (i - 24 + m.start(), adr, cap)
        if best:
            out.append((i, best[0], best[1], best[2]))
        i += 1
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    se, sj = sites(en), sites(jp, 0x203C37)
    print('appels EN %d, JP %d' % (len(se), len(sj)))
    for k in range(max(len(se), len(sj))):
        a = se[k] if k < len(se) else None
        b = sj[k] if k < len(sj) else None
        ta = A.lisible_en(A.chaine(en, a[2])) if a else ''
        tb = A.lisible_jp(A.chaine(jp, b[2])) if b else ''
        print('%2d EN %06X cap %02X %-34s | JP %06X cap %02X %s' % (
            k, a[2] if a else 0, a[3] if a else 0, ta[:34], b[2] if b else 0, b[3] if b else 0, tb[:30]))


if __name__ == '__main__':
    main()
