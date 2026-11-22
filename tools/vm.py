"""Machine virtuelle des scènes de Faselei! (interpréteur 0x204BA5, table 0x24C57E).

Taille des opérandes (relevée dans les gestionnaires, 21/11/2026) :
  00-0A : 0 | 0B 0C : 1 | 0D 0E : 2 | 0F : 4 | 10-18 : 1
  19 : u16 décalage TEXTE (base 0x5058) | 1A : u16 cible CODE + 1 octet (nb d'args) | 1B : u16 adresse CODE
  1C-7F : 0 (0x30-0x6F = opérations sur la pile ; le reste = arrêt/attente)
  80-FF : 1 (nb d'arguments, appel d'une fonction native : tables 0x24C60A / 0x24C64A / 0x24CC36)
"""
import struct

ARCH = 0x54000


def taille(op):
    if op <= 0x0A:
        return 0
    if op in (0x0B, 0x0C):
        return 1
    if op in (0x0D, 0x0E):
        return 2
    if op == 0x0F:
        return 4
    if 0x10 <= op <= 0x18:
        return 1
    if op in (0x19, 0x1B):
        return 2
    if op == 0x1A:
        return 3
    if op < 0x80:
        return 0
    return 1


def entrees(d):
    n = struct.unpack_from('<H', d, ARCH + 2)[0]
    offs = struct.unpack_from('<%dI' % n, d, ARCH + 4)
    B = ARCH + 4 + 4 * n
    res = []
    for i, o in enumerate(offs):
        e = B + o
        fin = B + offs[i + 1] if i + 1 < n else None
        z, ta, tb = struct.unpack_from('<3H', d, e)
        res.append(dict(n=i, entree=e, base=e + 6, ta=ta, tb=tb, fin=fin))
    return res


def decode(d, s):
    """Liste (position relative, op, opérande bytes) sur tout le code [0, ta)."""
    base, ta = s['base'], s['ta']
    p = 0
    out = []
    while p < ta:
        op = d[base + p]
        t = taille(op)
        out.append((p, op, d[base + p + 1:base + p + 1 + t]))
        p += 1 + t
    return out, p == ta


POUSSE = (0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x13, 0x14, 0x16, 0x17, 0x19, 0x1B)
APPELS_TEXTE = (0xAA, 0xA6, 0xAB)   # AA = afficher, A6 = choix (Oui/Non), AB = ?


def refs_texte(ins):
    """Indices des instructions 19 qui sont de VRAIS renvois de texte : consommés par un appel
    AA/A6/AB après au plus quelques empilements. Les autres (10, identiques EN/JP) = données."""
    bons = []
    for k, (p, op, a) in enumerate(ins):
        if op != 0x19:
            continue
        for j in range(k + 1, min(k + 5, len(ins))):
            o = ins[j][1]
            if o >= 0x80:
                if o in APPELS_TEXTE:
                    bons.append(k)
                break
            if o not in POUSSE:
                break
    return bons
