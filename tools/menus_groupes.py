"""Groupes de listes de menus (tables de pointeurs) et jeu de glyphes qui les décode.

    python -I -B tools/menus_groupes.py ROM_EU > out/menus_groupes.txt
Table = suite de >= 2 pointeurs u32 (0x24C000-0x251FFF) vers des listes (octets < 0x40 terminés FF,
en-tête éventuel « 2x 00 »). Pour chaque table, chaque jeu de glyphes est essayé ; score = nombre
de listes qui décodent en un mot du vocabulaire anglais du jeu (mots des textes + des jeux).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascii_txt as A  # noqa: E402
import menus           # noqa: E402


def vocab(d):
    mots = set()
    for m in re.finditer(rb'[A-Za-z][A-Za-z.\-]{1,12}', d[0x4B000:0x54000]):
        mots.add(m.group().decode().lower().rstrip('.'))
    mots |= {'name', 'atk', 'def', 'avd', 'mavd', 'cap', 'price', 'move', 'attack', 'defense', 'aux',
             'ammo', 'repair', 'mine', 'item', 'wpn', 'ts', 'cpu', 'chip', 'jammer', 'coat', 'armor',
             'rstr', 'setup', 'equip', 'no', 'pt', 'm', 'b-bomb', 't-bomb'}
    return mots


def liste(d, a):
    if a + 1 < len(d) and d[a] >= 0x20 and d[a] < 0x40 and d[a + 1] == 0:
        a += 2
    e = d.find(b'\xff', a)
    b = d[a:e]
    if e < 0 or e - a > 20 or any(x >= 0x40 for x in b):
        return None, a
    return b, a


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = open(sys.argv[1], 'rb').read()
    voc = vocab(d)
    jeux = [(adr, A.chaine(d, adr).decode('latin-1')) for pc, pp, adr, cap in menus.sites(d)]
    # tables de pointeurs
    tables = []
    i = 0x4C000
    while i < 0x52000:
        run = []
        j = i
        while j < 0x52000:
            v = int.from_bytes(d[j:j + 4], 'little') - 0x200000
            if 0x4C000 <= v < 0x52000 and liste(d, v)[0] is not None:
                run.append((j, v))
                j += 4
            else:
                break
        if len(run) >= 2:
            tables.append(run)
            i = j
        else:
            i += 1
    for run in tables:
        ls = [(v,) + liste(d, v) for p, v in run]
        meilleur = None
        for adr, s in jeux:
            mots = []
            ok = 0
            for v, b, a in ls:
                if b is None or (b and max(b) >= len(s)):
                    mots.append(None)
                    continue
                w = ''.join(s[k] for k in b)
                mots.append(w)
                if w.strip().lower().rstrip('.:') in voc:
                    ok += 1
            if meilleur is None or ok > meilleur[0]:
                meilleur = (ok, adr, mots)
        ok, adr, mots = meilleur
        print('table %X (%d listes) -> jeu %X  score %d/%d' % (run[0][0], len(run), adr, ok, len(run)))
        print('   ' + ' | '.join('%X=%s' % (a, w) for (v, b, a), w in zip(ls, mots)))


if __name__ == '__main__':
    main()
