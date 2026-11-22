# Faselei! — consignes de traduction française (scènes)

Jeu : tactique au tour par tour avec des robots de combat (TS = « Tactical Soldier »), Sacnoth 1999,
Neo Geo Pocket Color. Royaume fictif d'**Istar** (Moyen-Orient), guerre civile entre l'armée
régulière (gouvernement) et les rebelles ; le joueur est un pilote mercenaire de l'unité **Faselei**,
à bord du croiseur terrestre **Orchid**. Ton : militaire mais vivant, équipe soudée qui se chambre,
méchants hauts en couleur. Public : joueurs français d'aujourd'hui.

## 0. Traduire depuis le JAPONAIS
La version anglaise officielle est médiocre (contresens, fautes, phrases coupées au hasard).
**La colonne JP est la référence** ; l'anglais n'est qu'une aide. Le japonais est en kana sans kanji
(texte d'époque) : lire attentivement. Quand le JP manque ou ne colle pas (alignement automatique,
`‖` sépare plusieurs candidats), se fier au contexte des boîtes voisines.

## 1. ADAPTER, pas traduire (règle n° 1)
- Chaque boîte doit avoir du sens SEULE, dite par CE personnage, comme un Français le dirait à l'oral.
- Se demander ce que le personnage VEUT DIRE dans la scène, puis l'écrire naturellement. Pas de calque.
- Relire en se demandant : « un natif le dirait-il ? », pas seulement « c'est correct ».

## 2. Contraintes techniques (vérifiées par `tools/controle.py` : une erreur = lot refusé)
- Fenêtre : **12 caractères × 4 lignes**. Écrire des phrases normales : **l'outil coupe les lignes
  tout seul** aux espaces. Éviter les mots de plus de 12 lettres (« ravitaillement » → « le ravito »,
  « approvisionnement » → reformuler).
- `|` = **boîte suivante** (on peut allonger : mieux vaut 2 boîtes naturelles qu'une boîte
  télégraphique). Au-delà de 4 lignes sans `|`, l'outil coupe lui-même (avertissement) : préférer
  placer `|` à un endroit naturel. `/` = retour à la ligne voulu (rarement utile).
- **Codes du jeu à recopier** (les mêmes que dans l'anglais, place libre dans la phrase) :
  - `%N0` = nom de code du joueur (compte 8 caractères).
  - en début de boîte : `%!`, `%t1`, `%t3`… (les garder en tête).
  - `%w30`, `%w15`… = pause ; `%$` = symbole monétaire ; `%.` = à garder tel quel.
  - **fin de boîte** : recopier la fin anglaise : `%#` (le plus courant), ou `$`, `$$1` (question
    suivie d'un choix Oui/Non : la question doit alors tenir en **3 lignes**), `%#%t2`, etc.
- Type **CHOIX** (Oui/Non, noms de coéquipiers) : 12 caractères max, une ligne, pas de code.
- Caractères : lettres, chiffres, `. , ; : ! ? - ' " ( ) + & %` et `…` (points de suspension).
  Accents : **é è ê ë à â ù û ô î ï ç É È Ê À Ç œ** (les autres capitales accentuées : sans accent).
  Guillemets : « » acceptés (affichés comme "). **Pas d'espace avant ! ? : ;** (place).
- `@` dans l'anglais/japonais = « … » ; `$` = retour à la ligne ; `$1`, `$2` = sauts de lignes.

## 3. Noms et vocabulaire — LE JAPONAIS A LE DERNIER MOT (décision de Tixul)
Quand l'anglais a CHANGÉ un nom ou un grade, on reprend le japonais. Les simples transcriptions
anglaises du même nom sont gardées (Aerbel, Yoshia, Kein, Takatsu, Tominaga, Macotto, Yuko, Barbara,
Gannon, Praio, Van, Alen, Hummer, Rico, Brest, Johnny, Celia, Garou, Magnolia, Mazisker, Akira…).
- Personnages : **Doris** (ドリス ; l'anglais disait « Dorothy » : NE PAS l'utiliser), **Agnès** (アニエス).
- Croiseur du joueur : **l'Orchidée** (オルキデ, « Orchid » en anglais). Navires ennemis : **Nelke** (ネルケ),
  **Iris**. Unité du joueur : **Faselei** (ファーゼライ). Pays : **Istar** (イスタル). Le roi **Hamir**, le
  prince/président **Aerbel**. **Jackals** (ジャッカルズ), frères **Dusk** (ダスク・ブロス), **Dollhouse** (ドールハウス).
- Lieux (JP) : **Elzam City** (エルザムシティ ; anglais « NewCity »), **Metra City** (メトラシティ ;
  anglais « OldCity »), **fort Galeria** (ガレリアようさい), **plateau de Golaon** (ゴラオンこうげん ;
  anglais « Golan Plains »), **mines de Sodom** (ソドムこうざん), **monts Ramla** (ラムラさんがく),
  **désert de Naaba** (ナーバさばく), **lande de Dothan** (ドタンのこうや), **lande de Banyas**
  (バニヤスのこうや), **forêt de Moïse** (モーゼスのもり), **steppe de Habbel** (ハッベルそうげん),
  **porte Sud** (サウスゲート), **ligne Bunker**. Autres : transcrire le japonais simplement.
- **Grades = japonais** : たいさ **colonel** (Brest est COLONEL, pas capitaine), ちゅうさ lieutenant-colonel,
  しょうさ commandant, たいい capitaine, ちゅうい lieutenant, しょうい sous-lieutenant, じゅんい adjudant,
  ぐんそう sergent, ごちょう caporal. Abréviations si la place manque : « col. », « cne », « lt ».
- **TS** invariable (« un TS », « les TS »). ヘリ = hélico ; ホキュウキチ = base de ravitaillement (« base de
  ravito » si la place manque) ; ラジャー = « Reçu ! » / « Compris ! » ; ヨウヘイ = mercenaire(s).

## 4. Personnages et registre (japonais = référence)
- Colonne `perso` = indice DÉDUIT par l'outil (portrait du côté qui parle) : fiable en mission,
  approximatif à la base (scène 1). Le japonais tranche (あたし, おれ, わし, です/ます…).
- 0 = le **héros** (pilote, nom de code %N0). 1 = **Doris**, jeune pilote pétillante. 2 = **Rico**,
  pilote. 3 = **colonel Brest**, commandant de l'Orchidée. 4 = **Hummer** (mécano, gouailleur).
  5 = **Agnès**, opératrice radar de l'Orchidée. 6 = **Alen** (armée régulière). Autres : d'après le texte.
- **Registre = celui du japonais** : です/ます, ください → **vous** (Agnès, polie, VOUVOIE le héros et le
  colonel) ; langage familier entre jeunes / coéquipiers → **tu** ; le colonel tutoie son équipage ;
  « vous » aussi pour le pluriel et les adultes inconnus. Ennemis : selon le ton japonais.
- Garder les tics de langage visibles en japonais (accent, parler rustre, langage soutenu, ♡).

## 5. Format de rendu
Fichier `lang/fr/lot_NN_fr.tsv` en UTF-8 : une ligne par boîte, `id<TAB>français`, TOUTES les
boîtes du lot, dans l'ordre. Puis `python tools/controle.py --rom ROM_EU.ngc lang/fr/lot_NN_fr.tsv`
jusqu'à 0 erreur (les avertissements « boîte coupée » sont permis mais à limiter).

## 6. Texte HORS scènes (lots `lot_A1` … `lot_A5`)
Objets, TS, armes, pièces, nourriture, descriptions, briefings de missions, lieux, commandes de
programmation, répliques de combat, radio, boutique, aides du menu de la base.
- Colonnes : `id`, `place` (= **largeur × lignes**), `EN`, `JP_candidats`. ⚠ Le japonais de ces lots
  est un simple VOISINAGE (alignement par position, souvent FAUX ; `▶` = candidat le plus probable).
  Ne l'utiliser que s'il correspond manifestement au sens ; sinon traduire le SENS de l'anglais.
  Quand le japonais correspond (ex. répliques de combat au même préfixe `A3`, `B2`…), il a le dernier mot.
- **place 1 ligne** (noms d'objets, de TS, lieux, commandes) : tenir dans la largeur, abréger au
  besoin (« Répar-L », « Bazooka », « Sniper »…), pas de `/`. Les codes techniques d'objets type
  « REPA-L », « JET-MG », « BPAC-4 » peuvent rester proches de l'anglais s'ils sont des sigles.
- **place N lignes** : phrases normales, l'outil coupe à la largeur (12 en général), N lignes max.
  `/` = retour voulu. Ignorer les `$`, `$1`, `$2` de l'anglais (mise en page) : ne pas les recopier.
- Répliques de combat et radio : **garder le préfixe** de 2 caractères en tête (`A3`, `B0`, `[2`…),
  tel quel, puis le texte. Codes `%.`, `%#`, `%N0`, `%d`, `%s`, `%?`… à recopier.
- Lieux (1 ligne, 8-9 car.) : noms japonais courts (« Elzam », « Metra », « Galeria », « Golaon »,
  « Naaba », « Ramla », « Sodom », « Dothan », « Banyas », « Moïse », « Habbel »…).
- Même ton que les scènes (Sanchan, le marchand : familier et blagueur ; Hummer, gouailleur).
- Rendu : `lang/fr/lot_AN_fr.tsv` (id<TAB>français, toutes les lignes) puis
  `python tools/controle.py --rom ROM_EU.ngc lang/fr/lot_AN_fr.tsv` jusqu'à 0 erreur.
