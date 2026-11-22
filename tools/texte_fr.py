"""Mise en forme d'une boîte française pour la fenêtre de Faselei! (12 x 4, défilement au-delà).

Texte du traducteur :
  - phrases normales, codes du jeu recopiés de l'anglais (%!, %t1, %N0, %w30, %#, $$1 final…) ;
  - `/` (ou `$`) = retour à la ligne voulu ; `|` = nouvelle boîte (devient %#) ;
  - … « » ’ et accents français acceptés.
Le reste est automatique :
  - coupure aux espaces, 12 caractères par ligne (mot plus long : coupé avec un tiret) ;
  - ligne pleine (12) : PAS de `$` (le jeu revient seul à la ligne ; un `$` ferait une ligne vide) ;
  - `$` suivi d'un chiffre = code « N retours » : si la ligne suivante commence par un chiffre,
    la ligne est complétée d'espaces jusqu'à 12 au lieu d'un `$` ;
  - plus de 4 lignes dans une boîte : `%#` inséré (nouvelle boîte).
Largeurs : %N0 (nom du joueur) compté 8 ; autres codes % : 0 ; {XX} : 1.
"""
import re

LARGEUR = 12
LIGNES = 4
NOM = 8
NOUVELLE = '%#%!'   # attendre A puis VIDER la fenêtre (%# seul n'efface pas)

JETON = re.compile(r'%N\d|%t\d+|%w\d+|%[!#$.]|%.|\$\d*|\{[0-9A-Fa-f]{2}\}|[/|]| |[^ /|%${]+|.')


class Erreur(Exception):
    pass


def largeur(tok):
    if tok.startswith('%N'):
        return NOM
    if tok.startswith('%'):
        return 1 if tok == '%$' else 0
    if tok.startswith('{'):
        return 1
    return len(tok)


def mettre_en_forme(txt):
    """Renvoie (texte lisible avec $ et %# placés, avertissements)."""
    avert = []
    # typographie : pas d'espace avant ? ! : ; ni à l'intérieur des guillemets (place comptée)
    txt = re.sub(r'[ \u00a0\u202f]+([?!:;»])', r'\1', txt)
    txt = re.sub(r'«[ \u00a0\u202f]+', '«', txt)
    txt = txt.replace('\u00a0', ' ').replace('\u202f', ' ')
    toks = JETON.findall(txt)
    # mots = suites de jetons sans espace ; séparateurs : ' ', '/', '|', '$N', '%#'
    sortie = []
    ligne = 0            # largeur de la ligne courante
    nlig = 1             # numéro de ligne dans la boîte
    nom = False          # la ligne contient %N0 (largeur réelle variable : 1 à 8)
    mot = []

    def retour():
        nonlocal ligne, nlig, nom
        if ligne == LARGEUR and not nom:
            pass                         # le jeu revient seul à la ligne
        else:
            sortie.append('$')           # ligne avec %N0 : toujours un $ (limitée à 11)
        ligne = 0
        nlig += 1
        nom = False

    def nouvelle_boite():
        nonlocal ligne, nlig, nom
        avert.append('boîte coupée automatiquement (plus de 4 lignes)')
        sortie.append(NOUVELLE)
        ligne = 0
        nlig = 1
        nom = False

    def poser_mot(m, espace):
        nonlocal ligne, nom
        w = sum(largeur(t) for t in m)
        if w == 0:
            sortie.extend(m)
            return
        avec_nom = any(t.startswith('%N') for t in m)
        besoin = w + (1 if espace and ligne > 0 else 0)
        limite = LARGEUR - 1 if (nom or avec_nom) else LARGEUR
        if ligne + besoin > limite and ligne > 0:
            if nlig >= LIGNES:
                nouvelle_boite()
            else:
                retour()
            besoin = w
        elif espace and ligne > 0:
            sortie.append(' ')
            ligne += 1
        if w > LARGEUR:
            # mot trop long : couper avec tiret
            s = ''.join(m)
            while len(s) > LARGEUR - ligne:
                n = LARGEUR - ligne - 1
                sortie.append(s[:n] + '-')
                ligne = LARGEUR
                s = s[n:]
                if nlig >= LIGNES:
                    nouvelle_boite()
                else:
                    retour()
            sortie.append(s)
            ligne += len(s)
            avert.append('mot coupé : %s' % ''.join(m))
            return
        sortie.extend(m)
        ligne += w
        nom = nom or avec_nom

    espace = False
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == ' ':
            # un nombre ne commence jamais une ligne : collé au mot d'avant par une espace insécable
            # (sinon « $ » + chiffre = code du jeu, et le bourrage d'UNE espace n'est pas affiché :
            # « À partir de4 / h05 » vu à l'écran 22/11)
            suiv = toks[i + 1] if i + 1 < len(toks) else ''
            if mot and suiv[:1].isdigit() and sum(largeur(x) for x in mot) + 1 + len(suiv) <= LARGEUR:
                mot.append('\x01')
                i += 1
                continue
            if mot:
                poser_mot(mot, espace)
                mot = []
            espace = True
        elif t in ('/', '$') or re.fullmatch(r'\$\d+', t):
            if mot:
                poser_mot(mot, espace)
                mot = []
            n = 1 if t in ('/', '$') else int(t[1:])
            fin = all(x in ('$', '/', ' ') or re.fullmatch(r'\$\d+|%.*', x) for x in toks[i + 1:])
            if fin:
                sortie.append(t if t != '/' else '$')      # codes de fin recopiés tels quels
                ligne = 0
            else:
                for _ in range(n):
                    if nlig >= LIGNES:
                        nouvelle_boite()
                    else:
                        retour()
            espace = False
        elif t in ('|', '%#'):
            if mot:
                poser_mot(mot, espace)
                mot = []
            fin = all(x in ('$', '/', ' ', '|', '%#') or re.fullmatch(r'\$\d+|%.*', x) for x in toks[i + 1:])
            sortie.append('%#' if (t == '%#' and fin) else NOUVELLE)
            ligne = 0
            nlig = 1
            nom = False
            espace = False
        else:
            mot.append(t)
        i += 1
    if mot:
        poser_mot(mot, espace)
    s = ''.join(sortie).replace('\x01', ' ')
    # « $ » suivi d'un chiffre (non voulu) : compléter la ligne d'espaces à la place
    s = corriger_dollar_chiffre(s)
    if nb_lignes_max(s) > LIGNES:
        avert.append('trop long : %d lignes dans une boîte (4 max, retours finaux compris)'
                     % nb_lignes_max(s))
    return s, avert


def corriger_dollar_chiffre(s):
    out = []
    i = 0
    debut_ligne = 0      # index dans out du début de la ligne visible
    lig = ''
    while i < len(s):
        if s[i] == '$' and i + 1 < len(s) and s[i + 1].isdigit() and not re.match(r'\$\d+(%|\$|$)', s[i:]):
            # le chiffre est du texte : remplacer « $ » par des espaces jusqu'à 12
            vis = len(re.sub(r'%N\d', 'x' * NOM, re.sub(r'%(t\d+|w\d+|[!#.])', '', lig)))
            out.append(' ' * max(0, LARGEUR - vis))
            lig = ''
            i += 1
            continue
        if s[i] == '$' or s.startswith('%#', i):
            lig = ''
        else:
            lig += s[i]
        out.append(s[i])
        i += 1
    return ''.join(out)


def nb_lignes_max(s):
    """Nombre max de lignes visibles dans une boîte (contrôle)."""
    pire = 0
    for boite in s.split('%#'):
        n, w = 1, 0
        for t in JETON.findall(boite):
            if t == '$' or re.fullmatch(r'\$\d+', t):
                n += 1 if t == '$' else int(t[1:])
                w = 0
            else:
                w += largeur(t)
                while w > LARGEUR:
                    n += 1
                    w -= LARGEUR
        pire = max(pire, n)
    return pire


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for t in ['%!%t1Où veux-tu aller ?%#',
              '%!%t1Salut ! Alors comme ça, tu viens régler ton TS ?%#',
              'Debout, %N0 ! On est arrivés, c\'est l\'heure de l\'attaque !%#',
              'Encore 30 secondes avant la base ennemie de ravitaillement ! Prêt ?%#',
              '%!Est-ce bien la mission que tu veux ?$',
              '%!%t1Bon retour. Tu veux sauvegarder ?$$1',
              'Anticonstitutionnellement parlant, non.%#']:
        r, a = mettre_en_forme(t)
        print(r, a, nb_lignes_max(r))
