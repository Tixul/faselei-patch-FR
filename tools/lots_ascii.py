"""Lots de traduction du texte HORS scènes (banque 0x4B000-0x54000).

    python -I -B tools/lots_ascii.py ROM_EU ROM_JP
-> out/lots/lot_A1.tsv, lot_A2.tsv… : id, place, EN, JP (candidats : japonais aligné + voisins)
Exclus : jeux de glyphes des menus (traités par menus.py), octets de tables.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'lots')
import ascii_txt as A  # noqa: E402
import banque  # noqa: E402

# jeux de glyphes des menus (lettres uniques) : NE PAS traduire comme du texte
GLYPHES = {0x4D072, 0x4D08C, 0x4D0A4, 0x4D0BA, 0x4D0D4, 0x4D0F8, 0x4D11C, 0x4D140, 0x4D0FA, 0x4D11E}


def est_glyphes(s):
    import string
    if len(s) >= 6 and (s in string.ascii_uppercase + '.' or s in string.ascii_lowercase or s.rstrip('.') in string.ascii_uppercase):
        return True
    return ' ' not in s.strip() and '$' not in s and len(s) > 14 and len(set(s)) > 0.8 * len(s)


def main():
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    taille = 160
    te = A.tables(A.pointeurs(en))
    cibles = sorted({t for pos, cs in te for t in cs})
    larg = banque.places(en)
    jp_de = A.apparier(en, jp)
    lj = sorted({t for i, t in A.pointeurs(jp) if A.lisible_ok(A.chaine(jp, t), True)})
    rang = {t: k for k, t in enumerate(lj)}
    lignes = []
    for t in cibles:
        b = A.chaine(en, t)
        s = A.lisible_en(b)
        if t in GLYPHES or not A.lisible_ok(b, False) or est_glyphes(s):
            continue
        js = sorted(jp_de.get(t, ()))
        cand = []
        if js:
            k0 = min(rang[y] for y in js if y in rang) if any(y in rang for y in js) else None
            if k0 is not None:
                for k in range(max(0, k0 - 2), min(len(lj), k0 + 3)):
                    x = A.lisible_jp(A.chaine(jp, lj[k]))
                    cand.append(('▶' if lj[k] in js else '') + x)
        lm, nl = larg.get(t, (len(b), b.count(b'$') + 1))
        sur = '(voisinage, à vérifier) '
        lignes.append('A%05X\t%dx%d\t%s\t%s' % (t, lm, nl, s, (sur + ' ‖ '.join(cand)) if cand else ''))
    os.makedirs(SORTIE, exist_ok=True)
    n = 0
    for k in range(0, len(lignes), taille):
        n += 1
        p = os.path.join(SORTIE, 'lot_A%d.tsv' % n)
        tmp = p + '.tmp'
        open(tmp, 'w', encoding='utf-8').write('id\tplace\tEN\tJP_candidats\n' + '\n'.join(lignes[k:k + taille]) + '\n')
        os.replace(tmp, p)
    print('%d chaînes, %d lots' % (len(lignes), n))


if __name__ == '__main__':
    main()
