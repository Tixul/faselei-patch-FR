"""Découpe les boîtes des scènes en lots de traduction.

    python -I -B tools/lots.py ROM_EU ROM_JP [TAILLE=160]
-> out/lots/lot_NN.tsv : id, perso, type, EN, JP   (ordre du jeu, scène par scène)
Le traducteur rend lang/<code>/lot_NN_<code>.tsv : id <TAB> français.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'lots')
import boites     # noqa: E402
import fas        # noqa: E402
import locuteurs  # noqa: E402

PERSOS = {0: 'HÉROS (%N0)', 1: 'Doris?', 2: 'Rico?', 3: 'col. Brest?', 4: 'Hummer?', 5: 'Agnès?',
          6: 'Alen?'}


def main():
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    taille = int(sys.argv[3]) if len(sys.argv) > 3 else 160
    lignes = []
    for s, te, be, tj, bj, jp_de in boites.charger(en, jp):
        loc = locuteurs.locuteurs(en, s)
        boite_de_j = {}
        for n, (b, al) in enumerate(bj):
            for i in b:
                boite_de_j[i] = n
        for b, al in be:
            typ = 'CHOIX' if te[b[0]][4] == 0xA6 else 'BOITE'
            p = loc.get(te[b[0]][0], (None,))[0]
            nom = '' if p is None else PERSOS.get(p, 'perso %d' % p)
            txt_en = ''.join(fas.lisible(te[i][3]) for i in b)
            nj = sorted({boite_de_j[y] for i in b for y in jp_de.get(i, ())})
            txt_jp = ' ‖ '.join(''.join(fas.lisible(tj[i][3], True) for i in bj[n][0]) for n in nj)
            lignes.append('S%02dP%04X\t%s\t%s\t%s\t%s' % (s['n'], te[b[0]][1], nom, typ, txt_en, txt_jp))
    os.makedirs(SORTIE, exist_ok=True)
    n = 0
    for k in range(0, len(lignes), taille):
        n += 1
        p = os.path.join(SORTIE, 'lot_%02d.tsv' % n)
        tmp = p + '.tmp'
        open(tmp, 'w', encoding='utf-8').write('id\tperso\ttype\tEN\tJP\n' + '\n'.join(lignes[k:k + taille]) + '\n')
        os.replace(tmp, p)
    print('%d boîtes, %d lots' % (len(lignes), n))


if __name__ == '__main__':
    main()
