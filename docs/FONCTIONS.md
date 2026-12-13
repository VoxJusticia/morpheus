# Fonctions de l'application / App functions

*English version: [see below](#english).*

Ce document décrit chaque fonction de l'interface de Morpheus, ce qu'elle accepte et ce qu'elle refuse.
Le détail de chaque valeur réglable (avec schéma coté) est dans [PARAMETRES.md](PARAMETRES.md).

## Sommaire

1. [Lancement](#1-lancement)
2. [Fichier](#2-fichier)
3. [Coupe et plan de joint](#3-coupe-et-plan-de-joint)
4. [Silicone et zones](#4-silicone-et-zones)
5. [Parties du moule activables](#5-parties-du-moule-activables)
6. [Calcul et génération](#6-calcul-et-génération)
7. [Vue 3D](#7-vue-3d)
8. [Résultats](#8-résultats)
9. [Envoyer vers une autre application](#9-envoyer-vers-une-autre-application)
10. [Ce qui est refusé](#10-ce-qui-est-refusé)
11. [Avertissements](#11-avertissements)
12. [Limites connues](#12-limites-connues)

---

## 1. Lancement

| Moyen | Effet |
|---|---|
| `Lancer l'application.bat` (double-clic) | Ouvre l'interface. |
| `.venv\Scripts\python -m morpheus` | Idem. |
| `.venv\Scripts\python -m morpheus fichier` | Ouvre l'interface puis le fichier : un scan (`.step`, `.stp`, `.stl`) ou un projet (`.json`). |
| Raccourci Bureau / menu Démarrer | Créé par `.venv\Scripts\python -m morpheus.raccourci` (Windows seulement). |

- Un **écran de démarrage** (logo, version, barre de chargement) suit le chargement des bibliothèques, puis
  la fenêtre s'ouvre agrandie. La version est affichée dans le titre.
- Si le démarrage échoue, une fenêtre d'erreur s'affiche ; le détail est enregistré dans
  `.cache\erreur_demarrage.txt`.
- `python -m morpheus.raccourci` crée aussi `.venv\Scripts\Morpheus.exe`, copie du Python de l'environnement
  à l'icône et au nom de l'appli, pour que le Gestionnaire des tâches affiche « Morpheus ». À relancer après
  une mise à jour de Python.
- `python -m morpheus verifier` : contrôle rapide de l'installation (bibliothèques, OpenCascade, décalage
  réel sur une sphère, carte graphique).

## 2. Fichier

| Fonction | Ce qu'elle fait | Accepté / refusé |
|---|---|---|
| **Ouvrir…** | Charge le scan du moignon. | Formats : STEP (`.step`, `.stp`) et STL. Le maillage doit être **fermé** (aucune arête de bord, aucune arête non-manifold), sinon refus. Un STEP sans face triangulable est refusé. |
| **Projet…** | Recharge un projet enregistré (`.json`) : réglages, zones, point d'injection, parties cochées, scan. | Le scan référencé doit toujours exister au même endroit. |
| **Enregistrer le projet** | Enregistre tous les réglages dans un `.json`. | — |
| **Axe vertical du moignon** | Z, Y ou X : axe du fichier qui correspond à la hauteur du moignon. | Changer d'axe **efface les zones et le point d'injection** (ils dépendent du repère). |

- La première lecture d'un STEP peut prendre une minute ; le maillage converti est gardé dans `.cache`, les
  lectures suivantes sont immédiates.
- Les normales sont réorientées automatiquement vers l'extérieur.

## 3. Coupe et plan de joint

| Fonction | Ce qu'elle fait | Accepté / refusé |
|---|---|---|
| **Hauteur de coupe** (champ + curseur) | Hauteur où le moignon est coupé : bas du noyau et ouverture du liner. Aperçu en direct : plan orange, contour rouge, support et ergots. | Limitée à la hauteur du scan (0,5 mm de marge en haut et en bas). Il faut que le plan coupe le moignon : sinon « Pas de section à cette hauteur » et « Générer » reste grisé. |
| **Plan de joint : angle** | Orientation du plan qui sépare les demi-moules A et B. | « auto » = inclinaison du moignon + 90°. Décocher « auto » pour saisir l'angle (−360 à 360°). |
| **Plan de joint : décalage** (groupe Moule) | Déplace le plan de joint parallèlement à lui-même. | Seule valeur, avec l'angle du drain, qui peut être négative. |

- Un ergot coupé par le plan de joint est affiché en rouge dans l'aperçu : changer son angle pour qu'il soit
  entièrement d'un côté.
- Si la coupe donne plusieurs contours, le principal est gardé ; les petits contours en plus sont bouchés à plat
  (avertissement).

## 4. Silicone et zones

| Fonction | Ce qu'elle fait | Accepté / refusé |
|---|---|---|
| **Épaisseur de base** | Épaisseur du silicone partout où il n'y a pas de zone. | Minimum 0,1 mm dans le champ, mais le calcul refuse une épaisseur inférieure à **2 × pas de grille** (1 mm avec le pas par défaut de 0,5 mm). |
| **Épaisseur de la zone** | Épaisseur de la zone sélectionnée dans la liste, ou de la prochaine zone tracée. | Minimum 0,1 mm (même limite de calcul). |
| **+ Nouvelle zone** | Commence un contour : clic gauche **sans glisser** sur la peau pour poser chaque point. | Glisser fait tourner la vue (pas de point). Un clic hors de la peau est refusé. |
| **Annuler le point** | Retire le dernier point ; après fermeture, rouvre le contour. | — |
| **Fermer le tracé** | Relie les points en un contour fermé qui suit la peau. | **3 points minimum.** Les points sont reliés chacun à leurs plus proches voisins, **quel que soit l'ordre des clics** (pas de croisement). Refus si des points ne sont pas reliés sur la surface (morceaux séparés). |
| Choix de la région | Après fermeture, les régions séparées par le contour sont **colorées** ; un clic dans l'une d'elles choisit la région à épaissir (intérieur ou extérieur du contour). | Un clic sur le contour lui-même est refusé : cliquer franchement d'un côté. |
| **Liste des zones** | Sélectionner une zone l'entoure en rouge ; « Épaisseur de la zone » la modifie alors. | — |
| **Supprimer la zone sélectionnée** | Retire la zone. | — |

- Dans une zone, l'épaisseur est pleine dans toute la région (jamais réduite) ; la transition vers l'épaisseur
  de base est progressive et sa largeur est automatique.
- La case **Carte des épaisseurs** (barre de la vue 3D) colore la peau selon l'épaisseur de silicone.

## 5. Parties du moule activables

La case dans le titre d'un groupe ajoute ou retire cette partie du moule.

| Partie | Par défaut | Indispensable | Si décochée |
|---|---|---|---|
| Moule moignon (support) | cochée | **oui** | « Générer » grisé. |
| Injection | cochée | non | Pas de tube d'injection. Cochée, elle exige un **point d'injection** (« Placer le point d'injection », clic sur la peau ; « Retirer » l'enlève). |
| Air sous pression | décochée | non | Pas de trous d'air. Cochée : un trou par demi-moule, hauteur auto (milieu de la cavité) ou saisie. |
| Vis d'assemblage | cochée | non | Ni trous de vis ni trous d'angle. |
| Cadre et plaque de joint | cochée | **oui** | « Générer » grisé. |
| Congés | cochée | non | Arêtes vives. **Avertissement** : sans congés, la coque s'amincit par endroits (1,5 mm mesuré à l'essai pour 3 mm demandés). |

Valeurs de chaque groupe : voir [PARAMETRES.md](PARAMETRES.md). Particularités de saisie :
- « Ergots : angles » est une liste d'angles en degrés séparés par des virgules.
- « Répartition » des vis : **pas** (distance entre trous) ou **nombre** (nombre de trous).
- Toutes les valeurs sont positives, sauf le décalage du plan de joint et l'angle du drain.

## 6. Calcul et génération

| Fonction | Ce qu'elle fait | Accepté / refusé |
|---|---|---|
| **Pas de grille** | Finesse du calcul de l'épaississement. | 0,2 à 2 mm. Plus petit = plus précis et plus long. Doit rester ≤ la moitié de la plus petite épaisseur. |
| **Surfaces organiques** | `nurbs` (défaut) : peau et cavité en vraies surfaces lisses, extérieur de coque à facettes avec congés. `facettes` : tout à facettes. `nurbs-integral` : tout en NURBS (expérimental). | Si la NURBS est impossible (contre-dépouille, écart au scan), repli automatique en facettes avec avertissement. |
| **Faces des surfaces organiques** | Nombre de triangles des surfaces à facettes. | 5 000 à 500 000. |
| **Utiliser la carte graphique** | Calcul accéléré sur carte NVIDIA (CuPy). | Sans carte NVIDIA, sans pilote récent ou sans CuPy : calcul sur tous les cœurs du processeur, mêmes résultats. Le type de calcul utilisé est affiché dessous. |
| **Coque en triangles uniformes** (expérimental) | Triangles réguliers, plus simples à reprendre en CAO. | Décochée par défaut : assemblage parfois beaucoup plus long. |
| **Dossier de sortie** | Où les pièces sont écrites (`sortie\moule` par défaut). | — |
| **Générer moignon + moule** | Lance le calcul (plusieurs minutes) dans un processus séparé. | **Grisé** tant qu'il manque quelque chose ; la raison est écrite dessous : scan non ouvert, coupe hors du moignon, partie indispensable décochée, injection cochée sans point. |
| **Annuler** | Arrête le calcul en cours. | — |
| Barre de progression, journal | Suivent les étapes du calcul. | — |
| Résumé | Pièces valides ou non, dimensions du moule, nombre de vis, volume de silicone, écart d'épaisseur, coque au plus mince, volume de chaque pièce, avertissements. La durée s'affiche dans la barre d'état. | — |
| **Ouvrir le dossier des résultats** | Ouvre le dossier de sortie. | Actif après un calcul. |

## 7. Vue 3D

- Clic gauche + glisser : tourner. Molette : zoom. Clic gauche **sans glisser** : placer un point (selon
  l'action en cours).
- Cases de la barre : **Peau**, **Plan de coupe** (plan, support et ergots en aperçu), **Plan de joint**,
  **Carte des épaisseurs**, puis les pièces générées **Noyau**, **Demi-moule A**, **Demi-moule B**,
  **Liner (silicone)**.
- **Ombres** : assombrit creux et angles pour mieux lire le relief.
- **Écarter** : éloigne les pièces les unes des autres (vue éclatée).

## 8. Résultats

Dans le dossier de sortie :

| Fichier | Contenu |
|---|---|
| `moule_moignon.step` / `.stl` | Noyau : le moignon imprimable avec son support, ses ergots et son drain. |
| `moule_final_A.step` / `.stl`, `moule_final_B.step` / `.stl` | Les deux demi-moules (coque, plaque de joint, cadre, vis, tube, trous d'air). |
| `liner.step` / `.stl` | Le silicone : moignon épaissi moins moignon d'origine. |
| `rapport.json` | Mesures : volume de silicone, écart d'épaisseur, épaisseur mini de coque, validité de chaque solide, congés réussis ou refusés, durées, avertissements. |
| `projet.json` | Les réglages utilisés (rechargeables avec « Projet… »). |

Chaque pièce STEP est un **solide unique et valide** (contrôlé avant export).

Pour vérifier l'épaisseur du liner, couper **perpendiculairement à la paroi** : une coupe horizontale traverse
la paroi en biais là où la peau est inclinée et paraît plus large que l'épaisseur réelle.

## 9. Envoyer vers une autre application

- **Envoyer les pièces vers…** (actif après un calcul) : ouvre le noyau, les deux demi-moules et le liner, en
  STEP ou en STL, dans une autre application compatible (par exemple Atlas).
- Aucune application compatible trouvée : un message demande de lancer une fois l'application de destination
  pour qu'elle s'enregistre.
- Une autre application peut envoyer un scan ou un projet à Morpheus, qui l'ouvre au démarrage.
- Fonctionnement : [LIENS_APPLIS.md](LIENS_APPLIS.md).

## 10. Ce qui est refusé

| Message | Cause | Que faire |
|---|---|---|
| La peau doit être un maillage fermé : N arêtes de bord, N arêtes non-manifold | Scan troué ou mal formé. | Réparer le scan (le boucher) dans un logiciel de maillage, puis le rouvrir. |
| Format non géré | Fichier autre que STEP / STL. | Exporter le scan en STEP ou STL. |
| Lecture STEP impossible / Le STEP ne contient aucune face triangulable | Fichier STEP illisible ou sans surface. | Réexporter le STEP, ou passer par un STL. |
| Pas de section à la hauteur de coupe choisie | Le plan de coupe ne traverse pas le moignon. | Déplacer la hauteur de coupe. |
| Il faut au moins 3 points | Contour de zone fermé avec moins de 3 points. | Ajouter des points. |
| Points de zone non reliés sur la surface | Points posés sur des morceaux séparés de la peau. | Poser tous les points sur la même surface continue. |
| Clic hors de la peau / Clic sur le contour lui-même | Clic dans le vide, ou sur la ligne du contour au moment de choisir la région. | Cliquer sur la peau, franchement d'un côté du contour. |
| Épaisseur minimale … trop faible pour un pas de grille de … | Épaisseur (base ou zone) inférieure à 2 × pas de grille. | Augmenter l'épaisseur ou diminuer le pas de grille. |
| Enveloppe noyau incorrecte / arêtes non-manifold à la coupe | La coupe passe dans une zone du scan mal formée. | Déplacer légèrement la hauteur de coupe, ou réparer le scan. |
| … morceaux séparés au lieu d'un seul solide / résultat vide / solide invalide | Échec d'une opération booléenne d'OpenCascade (géométrie limite). | Voir le journal ; changer légèrement un réglage (coupe, angle, congés) ou passer en surfaces `facettes`. |
| NURBS de la cavité ou de la coque impossible | La surface lisse n'a pas pu être construite. | Relancer en surfaces `facettes`. |
| « Générer » grisé | Voir la raison affichée sous le bouton. | Compléter ce qui manque. |

## 11. Avertissements

Le calcul continue, mais le signale dans le journal, le résumé et `rapport.json` :

| Avertissement | Signification |
|---|---|
| N petit(s) contour(s) supplémentaire(s) à la coupe, bouché(s) à plat | La coupe traverse aussi de petits morceaux du scan, fermés à plat. |
| peau NURBS : écart local de … mm au scan | La surface lisse s'écarte localement du scan (arête vive). Le mode `facettes` le reproduit exactement. |
| NURBS impossible : surfaces à facettes | Repli automatique en facettes. |
| ergot à …° coupé par le plan de joint | Changer l'angle de l'ergot pour qu'il soit d'un seul côté. |
| le drain touche un ergot | Changer l'angle du drain ou des ergots. |
| trou d'air : pas de cavité à … mm | La hauteur des trous d'air est hors de la cavité. |
| assemblage : repli après … | La première méthode d'assemblage a échoué ; une méthode de secours a été utilisée (plus longue). |
| … éclat(s) de moins de … mm³ retiré(s) | Minuscules morceaux isolés supprimés après un booléen. |

## 12. Limites connues

- **Ce n'est pas un dispositif médical** : chaque pièce doit être contrôlée par une personne qualifiée.
- Les surfaces lisses fermées (liner, cavité) ont une **ligne de couture** visible en CAO : c'est la jonction
  de la surface sur elle-même, sans effet sur la géométrie.
- Mode `nurbs-integral` : les congés entre la coque NURBS et les pièces planes sont souvent refusés.
- Coque en triangles uniformes : expérimental, assemblage parfois beaucoup plus long.
- Sans congés : coque amincie par endroits.
- Congés : OpenCascade peut refuser d'arrondir certaines arêtes, qui restent alors vives ; le nombre de congés
  réussis et refusés est dans `rapport.json` (`conges`).
- Carte graphique : NVIDIA seulement (CUDA). Les autres cartes et les Mac calculent sur le processeur.
- Raccourcis et lanceur `Morpheus.exe` : Windows seulement.
- Le calcul complet prend plusieurs minutes (une dizaine pour un moignon courant) ; sur batterie, un portable
  peut être beaucoup plus lent.

---

## English

This document describes every function of the Morpheus interface, what it accepts and what it rejects.
Each adjustable value (with a dimensioned diagram) is detailed in [PARAMETRES.md](PARAMETRES.md).
The interface and its messages are in French; French labels are quoted below.

### 1. Starting

- `Lancer l'application.bat`, or `.venv\Scripts\python -m morpheus [file]`: opens the interface, then the
  scan (`.step`, `.stp`, `.stl`) or project (`.json`) given, if any.
- A splash screen (logo, version, progress bar) follows the loading, then the window opens maximized. If
  startup fails, an error window appears and details go to `.cache\erreur_demarrage.txt`.
- `python -m morpheus.raccourci` (Windows): desktop and Start menu shortcuts, plus `.venv\Scripts\Morpheus.exe`
  so that Task Manager shows « Morpheus ».
- `python -m morpheus verifier`: quick installation check.

### 2. File

- **Ouvrir…** (open): STEP or STL scan. The mesh must be **closed** (no boundary or non-manifold edges),
  otherwise it is rejected. The first STEP read can take a minute; it is cached in `.cache`.
- **Projet…** / **Enregistrer le projet**: load / save all settings, zones and injection point (`.json`).
- **Axe vertical du moignon**: Z, Y or X. Changing it **clears zones and the injection point**.

### 3. Cut and parting plane

- **Hauteur de coupe** (cut height): field and slider, limited to the scan height. The plane must cross the
  limb, otherwise « Générer » stays greyed out. Live preview of plane, outline, support and lugs.
- **Plan de joint** (parting plane): angle auto (limb tilt + 90°) or manual; offset in the « Moule » group.
  A lug crossed by the parting plane is shown in red: change its angle.

### 4. Silicone and zones

- **Épaisseur de base** / **Épaisseur de la zone**: silicone thickness. The computation rejects any thickness
  below **2 × grid step** (1 mm with the default 0.5 mm step).
- **+ Nouvelle zone**: left click **without dragging** on the skin to place points (dragging rotates the view).
- **Fermer le tracé** (close): **3 points minimum**; points are joined to their nearest neighbours on the skin,
  **whatever the click order**. The regions separated by the outline are then **coloured**: click inside the one
  to thicken. Clicking on the outline itself, or outside the skin, is rejected.
- **Annuler le point** (undo), zone list (selected zone outlined in red, thickness editable),
  **Supprimer la zone sélectionnée** (delete).
- Full thickness inside the zone, automatic smooth transition. **Carte des épaisseurs** colours the skin by
  thickness.

### 5. Mold parts that can be switched off

| Part | Default | Required | When off |
|---|---|---|---|
| Support (core) | on | **yes** | « Générer » greyed out |
| Injection | on | no | no tube; when on, an **injection point** is required |
| Compressed air | off | no | no air holes |
| Bolts | on | no | no bolt or corner holes |
| Frame and parting plate | on | **yes** | « Générer » greyed out |
| Fillets | on | no | sharp edges; **warning**: the shell gets thinner in places (1.5 mm measured for 3 mm requested) |

### 6. Computation

- **Pas de grille** (grid step) 0.2–2 mm; **Surfaces organiques**: `nurbs` (default), `facettes`,
  `nurbs-integral` (experimental); automatic fallback to facets when NURBS is impossible.
- **Faces des surfaces organiques**: 5,000–500,000. **GPU**: NVIDIA only, otherwise all CPU cores, same
  results. **Uniform triangles**: experimental, off by default.
- **Générer moignon + moule**: greyed out while something is missing, with the reason shown below it.
  **Annuler** stops the run. Progress bar, log, summary, **Ouvrir le dossier des résultats**.

### 7. 3D view

Left drag: rotate; wheel: zoom; left click without dragging: place a point. Layer check boxes (skin, cut plane,
parting plane, thickness map, core, half-molds A and B, liner), **Ombres** (ambient occlusion), **Écarter**
(exploded view).

### 8. Results

`moule_moignon`, `moule_final_A`, `moule_final_B`, `liner` in STEP and STL (each STEP is a single valid solid),
`rapport.json` (measurements, validity, fillets, warnings), `projet.json` (settings used).
To check the liner thickness, cut **perpendicular to the wall**: a horizontal cut crosses a slanted wall at an
angle and looks wider than the real thickness.

### 9. Sending to another app

**Envoyer les pièces vers…** opens the parts in another compatible app (e.g. Atlas); if none is registered, a
message asks to start it once. Other apps can send a scan or project to Morpheus. See
[LIENS_APPLIS.md](LIENS_APPLIS.md).

### 10. What is rejected

See the French table [above](#10-ce-qui-est-refusé): open or non-manifold scan, unsupported format, unreadable
STEP, cut plane outside the limb, fewer than 3 zone points, zone points on separate pieces, click outside the skin
or on the outline, thickness below 2 × grid step, malformed cut section, OpenCascade Boolean failure, impossible
NURBS. Each entry gives the cause and what to do.

### 11. Warnings and 12. Known limits

Warnings (computation continues) and known limits are listed in the French sections
[11](#11-avertissements) and [12](#12-limites-connues). Most important: **this is not a medical device**;
closed smooth surfaces show a harmless **seam line** in CAD; `nurbs-integral` fillets are often refused;
no fillets means a thinner shell; GPU is NVIDIA only; shortcuts are Windows only.
