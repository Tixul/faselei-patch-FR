"""Contrôle de fichiers de traduction.

    python tools/controle.py --rom ROM_EU.ngc lang/<code>/lot_*.tsv

Chaque `lot_NN_<code>.tsv` est comparé à son lot source `lot_NN.tsv` (même dossier, sinon `out/lots/`,
produit par lots.py / lots_ascii.py). La ROM n'est lue que pour les lots A (texte hors scènes).
Vérifie pour chaque ligne : identifiant connu, caractères codables, codes du jeu conservés (%N0, %w..,
%t.., %!, codes de fin), mise en forme (débordement = erreur ; boîte coupée automatiquement =
avertissement), CHOIX : 12 caractères max, pas de | ni de /. Lots A : place (largeur x lignes) et
longueur (plus long que l'anglais seulement si un pointeur permet de déplacer la chaîne).
Les fichiers sans lot source (compléments, lot B) ne sont contrôlés qu'à la fabrication.
Code de retour 1 s'il reste une erreur.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build     # noqa: E402
import texte_fr  # noqa: E402

# décision Tixul 21/11 : le japonais a le dernier mot (CONSIGNES §3)
INTERDITS = [r'Dorothy', r'New ?City', r'Old ?City', r'\bOrchid\b', r'capitaine Brest', r'\bcap\. Brest',
             r'Golan', r'\bAgnes\b']

CODES = re.compile(r'%N\d|%t\d+|%w\d+|%!|%\$|%\.')


def fin_codes(s):
    """Codes de fin d'une boîte anglaise ($, $$1, %#, %w.., %t..)."""
    m = re.search(r'((?:\$\d*|%#|%w\d+|%t\d+|%!)+)$', s)
    return m.group(1) if m else ''


ROM_EU = None   # --rom


def source(p):
    """Lot source d'un fichier traduit : lot_NN_fr.tsv -> lot_NN.tsv (même dossier, sinon out/lots/)."""
    nom = re.sub(r'_[A-Za-z]+[.]tsv$', '.tsv', os.path.basename(p))
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for d in (os.path.dirname(p), os.path.join(racine, 'out', 'lots')):
        q = os.path.join(d, nom)
        if os.path.exists(q) and os.path.abspath(q) != os.path.abspath(p):
            return q
    return None


def controle_banque(p):
    """Lots A (texte hors scènes) : place (largeur x lignes), codables, codes % conservés,
    plus long que l'anglais seulement si un pointeur permet de déplacer la chaîne."""
    import ascii_txt as A
    import banque
    en = open(ROM_EU, 'rb').read()
    pl = banque.places(en)
    ptrs = {t for pos, t in A.pointeurs(en)}
    src = source(p)
    ref = {l.split('\t')[0]: l.split('\t') for l in open(src, encoding='utf-8').read().splitlines()[1:]}
    err, vus = [], set()
    for n, l in enumerate(open(p, encoding='utf-8').read().splitlines()):
        if not l.strip() or l.startswith('id\t') or l.startswith('#'):
            continue
        c = l.split('\t')
        ident, fr = c[0].strip(), c[-1]
        if ident not in ref:
            err.append('%s : identifiant inconnu' % ident)
            continue
        vus.add(ident)
        try:
            b, av = banque.preparer(ident, fr, en, pl)
        except Exception as e:  # noqa: BLE001
            err.append('%s : %s' % (ident, e))
            continue
        err.extend('%s : %s (place %s)' % (ident, a, ref[ident][1]) for a in av)
        t = int(ident[1:], 16)
        if len(b) > len(A.chaine(en, t)) + 1 and t not in ptrs:
            err.append('%s : plus long que l\'anglais (%d > %d octets) : raccourcir'
                       % (ident, len(b) - 1, len(A.chaine(en, t))))
        en_txt = ref[ident][2]
        if sorted(re.findall(r'%[0-9]*[ds]|%N\d|%#|%\.', en_txt)) != sorted(re.findall(r'%[0-9]*[ds]|%N\d|%#|%\.', fr)):
            err.append('%s : codes %% différents de l\'anglais' % ident)
        for interdit in INTERDITS:
            if re.search(interdit, fr, re.I):
                err.append('%s : nom anglais à remplacer par le japonais (%s)' % (ident, interdit))
    manquants = set(ref) - vus
    if manquants:
        err.append('%d identifiants non traduits : %s' % (len(manquants), ', '.join(sorted(manquants)[:8])))
    for e in err:
        print('ERREUR', e)
    print('%s : %d lignes, %d erreurs' % (p, len(vus), len(err)))
    return len(err)


def main():
    global ROM_EU
    sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    if '--rom' in args:
        i = args.index('--rom')
        ROM_EU = args[i + 1]
        del args[i:i + 2]
    total = 0
    for p in args:
        if source(p) is None:
            print('%s : pas de lot source (contrôlé à la fabrication)' % p)
            continue
        if os.path.basename(p).startswith('lot_A'):
            if ROM_EU is None:
                raise SystemExit('lots A : --rom ROM_EU.ngc nécessaire')
            total += controle_banque(p)
        else:
            total += controle_scenes(p)
    print('TOTAL : %d erreur(s)' % total)
    sys.exit(1 if total else 0)


def controle_scenes(p):
    src = source(p)
    ref = {}
    for l in open(src, encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        ref[c[0]] = (c[2], c[3])
    err, avert, vus = [], [], set()
    for n, l in enumerate(open(p, encoding='utf-8').read().splitlines()):
        if not l.strip() or l.startswith('id\t') or l.startswith('#'):
            continue
        c = l.split('\t')
        if len(c) < 2:
            err.append('ligne %d : pas de tabulation' % (n + 1))
            continue
        ident, fr = c[0].strip(), c[-1]
        if ident not in ref:
            err.append('%s : identifiant inconnu' % ident)
            continue
        if ident in vus:
            err.append('%s : en double' % ident)
        vus.add(ident)
        typ, en = ref[ident]
        try:
            if typ == 'CHOIX':
                if '|' in fr or '/' in fr or len(fr) > 12:
                    err.append('%s : CHOIX = 12 caractères max, sans | ni /' % ident)
                build.encode(fr)
                continue
            mis, av = texte_fr.mettre_en_forme(fr)
            build.encode(mis)
        except Exception as e:  # noqa: BLE001
            err.append('%s : %s' % (ident, e))
            continue
        for a in av:
            (err if a.startswith('trop long') or a.startswith('mot coupé') else avert).append('%s : %s' % (ident, a))
        for interdit in INTERDITS:
            if re.search(interdit, fr, re.I):
                err.append('%s : nom anglais à remplacer par le japonais (%s)' % (ident, interdit))
        ce = sorted(x for x in CODES.findall(en))
        cf = sorted(x for x in CODES.findall(fr))
        if ce != cf:
            err.append('%s : codes %s attendus, trouvés %s' % (ident, ce, cf))
        fe = re.sub(r'\$\d*', '$', fin_codes(en).replace('%#', '|'))
        ff = re.sub(r'\$\d*', '$', fin_codes(mis).replace('%#', '|'))
        if fe.endswith('|') != ff.endswith('|') or fe.endswith('$') != ff.endswith('$'):
            err.append('%s : fin de boîte « %s » attendue, trouvée « %s »' % (ident, fin_codes(en), fin_codes(mis)))
    manquants = set(ref) - vus
    if manquants:
        err.append('%d identifiants non traduits : %s' % (len(manquants), ', '.join(sorted(manquants)[:8])))
    for e in err:
        print('ERREUR', e)
    for a in avert:
        print('avert.', a)
    print('%s : %d lignes, %d erreurs, %d avertissements' % (p, len(vus), len(err), len(avert)))
    return len(err)


if __name__ == '__main__':
    main()
