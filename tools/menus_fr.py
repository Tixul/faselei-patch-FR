"""Traduction des menus (jeux de glyphes + listes d'indices) et des textes du chargeur de glyphes.

Fichier trad/menus_fr.tsv (UTF-8, # = commentaire) :
    L<liste>  <jeu>  <français>     liste d'indices (adresse fichier) qui puise dans le jeu <jeu>
    J<jeu>    <français>            texte chargé tel quel par le chargeur (Comm error…, Name, List…)

Principe sûr : les glyphes d'origine du jeu RESTENT à leur rang ; les lettres manquantes sont AJOUTÉES
à la suite (capacité = argument du chargeur). Les listes non traduites restent donc valides.
Jeu allongé ou texte plus long -> copie sur la puce 2 et réécriture des pushw de TOUS ses appels.
Liste plus longue que l'anglaise -> puce 2 + réécriture des pointeurs u32 vers elle (sinon erreur).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascii_txt as A   # noqa: E402
import banque           # noqa: E402
import menus            # noqa: E402


class Erreur(Exception):
    pass


def lire(p):
    listes, textes = [], {}
    lire.miroirs = []
    lire.lda = []
    lire.exclusif = {}
    lire.plafond = {}
    lire.retouche = {}
    if not os.path.exists(p):
        return listes, textes
    for n, l in enumerate(open(p, encoding='utf-8').read().splitlines()):
        if not l.strip() or l.startswith('#'):
            continue
        c = l.split('\t')
        if c[0].startswith('L'):
            listes.append((int(c[0][1:], 16), int(c[1], 16), c[2]))
        elif c[0].startswith('J'):
            textes[int(c[0][1:], 16)] = c[1]
        elif c[0].startswith('M'):
            lire.miroirs.append((int(c[0][1:], 16), int(c[1], 16)))
        elif c[0].startswith('R'):
            lire.lda.append((int(c[0][1:], 16), int(c[1], 16)))
        elif c[0].startswith('P'):
            # retouche d'un glyphe EN PLACE (ex. « Name » -> « Nom » : index 1 a -> o) ; les listes
            # qui utilisaient l'ancien glyphe doivent être retraduites (L…)
            lire.retouche.setdefault(int(c[0][1:], 16), []).append((int(c[1]), c[2]))
        elif c[0].startswith('X'):
            # reconstruction EXCLUSIVE : le jeu ne garde que ce préfixe puis les lettres des listes
            # données (pas d'ajout possible : d'autres glyphes sont chargés juste derrière)
            lire.exclusif[int(c[0][1:], 16)] = c[1] if len(c) > 1 else ''
            if len(c) > 2:                  # plafond de glyphes explicite (zone de tuiles connue)
                lire.plafond[int(c[0][1:], 16)] = int(c[2])
        else:
            raise Erreur('%s:%d : ligne inconnue' % (p, n + 1))
    return listes, textes


def glyphes(octets):
    """Découpe un jeu (octets bruts) en glyphes (1 par emplacement ; `{` `}` ne comptent pas)."""
    out, kata, i = [], False, 0
    while i < len(octets):
        c = octets[i]
        if c == 0x7B:
            kata = True
        elif c == 0x7D:
            kata = False
        else:
            out.append((kata, c))
        i += 1
    return out


def reencode(gl):
    out, kata = bytearray(), False
    for k, c in gl:
        if k != kata:
            out.append(0x7B if k else 0x7D)
            kata = k
        out.append(c)
    if kata:
        out.append(0x7D)
    return bytes(out)


def glyphe_de(ch):
    """Caractère français -> (mode katakana, octet)."""
    b = banque.encode(ch)
    if b[0] == 0x7B:
        return (True, b[1])
    return (False, b[0])


def appliquer(r, en, chemin, libre, avert):
    listes, textes = lire(chemin)
    if not listes and not textes:
        return libre, 0
    sites = menus.sites(en)
    appels = {}
    for pos_call, pos_push, adr, cap in sites:
        appels.setdefault(adr, []).append((pos_push, cap))
    # jeux désignés par `lda XWA,(adr24)` = F2 lo mid hi 30 (ex. écran État 0x20B3C0), capacité en R…
    for adr, cap in lire.lda:
        pat = bytes([0xF2]) + (adr + 0x200000).to_bytes(3, 'little') + bytes([0x30])
        i = 0
        while (i := en.find(pat, i)) >= 0:
            appels.setdefault(adr, []).append((-(i + 1), cap))      # position négative = lda
            i += 1

    def poser_jeu(adr, octets):
        nonlocal libre
        cap = min(c for p, c in appels[adr])
        if len(octets) + 1 > cap:
            raise Erreur('jeu %X : %d octets > capacité %d' % (adr, len(octets) + 1, cap))
        orig = A.chaine(en, adr)
        if len(octets) <= len(orig):
            r[adr:adr + len(orig) + 1] = octets + bytes(len(orig) + 1 - len(octets))
            return
        r[libre:libre + len(octets) + 1] = octets + b'\x00'
        cpu = libre - 0x200000 + 0x800000
        for pos_push, c in appels[adr]:
            if pos_push < 0:                                         # lda XWA,(adr24)
                p = -pos_push - 1
                r[p + 1:p + 4] = cpu.to_bytes(3, 'little')
                continue
            # 0B cap 00 | 0B hi 00 | 0B lo lo
            assert r[pos_push] == 0x0B and r[pos_push + 3] == 0x0B and r[pos_push + 6] == 0x0B
            r[pos_push + 4] = cpu >> 16
            r[pos_push + 7:pos_push + 9] = (cpu & 0xFFFF).to_bytes(2, 'little')
        libre += len(octets) + 1

    # textes chargés tels quels
    for adr, fr in textes.items():
        if adr not in appels:
            raise Erreur('J%X : pas un appel du chargeur' % adr)
        poser_jeu(adr, banque.encode(fr))
    # jeux + listes
    par_jeu = {}
    for liste, jeu, fr in listes:
        par_jeu.setdefault(jeu, []).append((liste, fr))
    ptrs = {}
    for i in range(0, 0x54000 - 3):
        v = int.from_bytes(en[i:i + 4], 'little') - 0x200000
        if 0x40000 <= v < 0x54000:
            ptrs.setdefault(v, []).append(i)
    pushw = banque.pushs(en)
    n = 0
    for jeu, ls in par_jeu.items():
        if jeu not in appels:
            raise Erreur('jeu %X : pas un appel du chargeur' % jeu)
        gl = glyphes(A.chaine(en, jeu))
        for k, ch in lire.retouche.get(jeu, []):
            gl[k] = glyphe_de(ch)
        if jeu in lire.exclusif:
            gl = [glyphe_de(ch) for ch in lire.exclusif[jeu]]
            n0 = lire.plafond.get(jeu, len(glyphes(A.chaine(en, jeu))))
        for liste, fr in ls:
            idx = []
            for ch in fr:
                g = glyphe_de(ch)
                if g not in gl:
                    gl.append(g)
                idx.append(gl.index(g))
            orig = en[liste:en.index(b'\xff', liste)]
            b = bytes(idx) + b'\xff'
            if len(b) <= len(orig) + 1:
                r[liste:liste + len(b)] = b
            elif liste not in ptrs and (liste - 2) in ptrs and en[liste - 1] == 0:
                # liste à en-tête (2 octets, ex. 24 00) : le pointeur vise l'en-tête -> déplacer les deux
                b = en[liste - 2:liste] + b
                r[libre:libre + len(b)] = b
                cpu = libre - 0x200000 + 0x800000
                for pos in ptrs[liste - 2]:
                    r[pos:pos + 4] = cpu.to_bytes(4, 'little')
                libre += len(b)
            elif liste not in ptrs and liste in pushw:
                # liste désignée par `0B 24 00 0B lo hi` : copie puce 2, réécriture mot haut + mot bas
                r[libre:libre + len(b)] = b
                cpu = libre - 0x200000 + 0x800000
                for pos in pushw[liste]:
                    if pos < 0:
                        raise Erreur('L%X : référence lda non gérée' % liste)
                    r[pos + 1:pos + 3] = (cpu >> 16).to_bytes(2, 'little')
                    r[pos + 4:pos + 6] = (cpu & 0xFFFF).to_bytes(2, 'little')
                libre += len(b)
            else:
                if liste not in ptrs:
                    raise Erreur('L%X « %s » : plus long que l\'anglais (%d > %d) et aucun pointeur'
                                 % (liste, fr, len(b) - 1, len(orig)))
                r[libre:libre + len(b)] = b
                cpu = libre - 0x200000 + 0x800000
                for pos in ptrs[liste]:
                    r[pos:pos + 4] = cpu.to_bytes(4, 'little')
                libre += len(b)
            n += 1
        if jeu in lire.exclusif and len(gl) > n0:
            raise Erreur('jeu %X exclusif : %d glyphes > %d d\'origine' % (jeu, len(gl), n0))
        poser_jeu(jeu, reencode(gl))
        for src, copie in lire.miroirs:
            if src == jeu:
                if glyphes(A.chaine(en, copie)) != glyphes(A.chaine(en, jeu)):
                    raise Erreur('miroir %X -> %X : jeux d\'origine différents' % (jeu, copie))
                poser_jeu(copie, reencode(gl))
    return libre, n
