# Paramètres / Parameters

Chaque réglage de l'interface a un bouton **?** qui ouvre le même schéma et la même explication. Les schémas sont des vues de principe, pas à l'échelle ; la cote du paramètre est en rouge. En ligne de commande, tout paramètre se change avec `--param nom=valeur`.

*Every setting in the interface has a **?** button showing the same diagram and explanation. Diagrams are not to scale; the dimension of the parameter is in red. On the command line, any parameter can be changed with `--param name=value`. Diagram labels are in French.*

Parties activables dans l'interface (case dans le titre du groupe) : support et cadre (indispensables), injection, vis, congés (cochées par défaut), air sous pression et casings EMG (décochées par défaut).

*Parts that can be switched on/off in the interface (check box in the group title): support and frame (required), injection, bolts, fillets (on by default), compressed air and EMG casings (off by default).*

## Coupe et plan de joint / Cut and parting plane

### Hauteur de coupe / Cut height

`zCut` — défaut / default : `auto`

![Hauteur de coupe](schemas/zCut.svg)

Hauteur (repère du scan) où le moignon est coupé. Au-dessus : la partie moulée en silicone. En dessous : remplacée par le support du noyau.

*Height (scan coordinates) where the limb is cut. Above: the part moulded in silicone. Below: replaced by the core support.*

### Plan de joint : angle / Parting plane: angle

`partAngle` — défaut / default : `auto`

![Plan de joint : angle](schemas/partAngle.svg)

Orientation du plan qui sépare les deux demi-moules, donnée par l'angle de sa normale. « auto » : inclinaison du moignon + 90°.

*Orientation of the plane splitting the two mold halves, given by the angle of its normal. "auto": limb inclination + 90°.*

### Plan de joint : décalage / Parting plane: offset

`partOffset` — défaut / default : `0`

![Plan de joint : décalage](schemas/partOffset.svg)

Déplace le plan de joint parallèlement à lui-même (peut être négatif).

*Moves the parting plane parallel to itself (may be negative).*

## Silicone / Silicone

### Épaisseur de silicone de base / Base silicone thickness

`liner` — défaut / default : `3`

![Épaisseur de silicone de base](schemas/liner.svg)

Épaisseur du liner partout où aucune zone n'est tracée. C'est un vrai décalage : chaque point de la peau est au moins à cette distance de la surface extérieure du silicone.

*Liner thickness wherever no zone is drawn. It is a true offset: every point of the skin is at least this far from the outer surface of the silicone.*

### Épaisseur de la zone / Zone thickness

`zoneThick` — défaut / default : `—`

![Épaisseur de la zone](schemas/zoneThick.svg)

Épaisseur du silicone dans la zone sélectionnée (ou la prochaine zone tracée). La transition avec l'épaisseur de base est progressive.

*Silicone thickness in the selected zone (or the next one drawn). The transition with the base thickness is smooth.*

## Moule moignon (support) / Core (support)

### Hauteur du support / Support height

`baseH` — défaut / default : `30`

![Hauteur du support](schemas/baseH.svg)

Hauteur du support du noyau, sous le plan de coupe. Il tient le noyau dans son logement au fond du moule.

*Height of the core support, below the cut plane. It holds the core in its pocket at the bottom of the mold.*

### Ergots : angles / Locating pins: angles

`ergAngles` — défaut / default : `-16, 142, -107`

![Ergots : angles](schemas/ergAngles.svg)

Position des ergots autour du support, en degrés, séparés par des virgules. 0° = normale au plan de joint, sens trigonométrique. Un ergot coupé par le plan de joint s'affiche en rouge.

*Positions of the locating pins around the support, in degrees, comma-separated. 0° = parting plane normal, counter-clockwise. A pin cut by the parting plane is shown in red.*

### Largeur ergot / Pin width

`ergW` — défaut / default : `20`

![Largeur ergot](schemas/ergW.svg)

Largeur de chaque ergot, mesurée le long du contour du support.

*Width of each pin, measured along the support outline.*

### Saillie ergot / Pin protrusion

`ergDepth` — défaut / default : `4.5`

![Saillie ergot](schemas/ergDepth.svg)

De combien l'ergot dépasse du support.

*How far the pin sticks out of the support.*

### Hauteur ergot / Pin height

`ergH` — défaut / default : `20`

![Hauteur ergot](schemas/ergH.svg)

Hauteur de chaque ergot.

*Height of each pin.*

### Ergot : hauteur depuis le bas / Pin: height from bottom

`ergZ` — défaut / default : `5`

![Ergot : hauteur depuis le bas](schemas/ergZ.svg)

Distance entre le bas du support et le bas de l'ergot.

*Distance from the bottom of the support to the bottom of the pin.*

### Jeu ergot / poche / Pin / pocket clearance

`ergClear` — défaut / default : `0.5`

![Jeu ergot / poche](schemas/ergClear.svg)

Jeu entre l'ergot et sa poche dans le moule, sur chaque face.

*Clearance between the pin and its pocket in the mold, on each face.*

### Congé du pied des ergots / Pin foot fillet

`ergFillet` — défaut / default : `0.1`

![Congé du pied des ergots](schemas/ergFillet.svg)

Petit arrondi entre l'ergot et le support (les autres arêtes de l'ergot restent vives).

*Small fillet between the pin and the support (the other pin edges stay sharp).*

### Jeu support / logement / Support / pocket clearance

`baseClear` — défaut / default : `0.3`

![Jeu support / logement](schemas/baseClear.svg)

Jeu entre le support du noyau et son logement dans le moule, sur chaque face.

*Clearance between the core support and its pocket in the mold, on each face.*

### Rainure de drain / Drain groove

`drainOn` — défaut / default : `1`

![Rainure de drain](schemas/drainOn.svg)

Rainure verticale creusée dans le support : elle reste vide (le liner est calculé sans elle).

*Vertical groove cut into the support: it stays empty (the liner is computed without it).*

### Drain : angle / Drain: angle

`drainAngle` — défaut / default : `75`

![Drain : angle](schemas/drainAngle.svg)

Position du drain autour du support (même repère que les ergots).

*Position of the drain around the support (same reference as the pins).*

### Drain : Ø / Drain: diameter

`drainD` — défaut / default : `19.35`

![Drain : Ø](schemas/drainD.svg)

Diamètre de la rainure de drain.

*Diameter of the drain groove.*

### Drain : profondeur / Drain: depth

`drainDepth` — défaut / default : `5`

![Drain : profondeur](schemas/drainDepth.svg)

Profondeur de la rainure dans le support, mesurée depuis son contour.

*Depth of the groove into the support, measured from its outline.*

## Moule / Mold

### Épaisseur de coque / Shell thickness

`shell` — défaut / default : `3`

![Épaisseur de coque](schemas/shell.svg)

Épaisseur de la coque du moule autour du silicone.

*Thickness of the mold shell around the silicone.*

### Paroi du support : dépassement de la coque / Support wall: protrusion past the shell

`ringExtra` — défaut / default : `5`

![Paroi du support : dépassement de la coque](schemas/ringExtra.svg)

Paroi du moule autour du logement du support (en bas du moule). Elle est plus épaisse que la coque pour faciliter l'impression : épaisseur = silicone au bord de coupe + coque + cette valeur, donc elle dépasse la coque de cette valeur.

*Mold wall around the support pocket (bottom of the mold). It is thicker than the shell to ease printing: thickness = silicone at the cut edge + shell + this value, so it sticks out past the shell by this value.*

## Injection / Injection

### Tube : Ø intérieur / Tube: inner diameter

`tubeID` — défaut / default : `6.1`

![Tube : Ø intérieur](schemas/tubeID.svg)

Diamètre du passage du silicone.

*Diameter of the silicone channel.*

### Tube : Ø extérieur / Tube: outer diameter

`tubeOD` — défaut / default : `8.5`

![Tube : Ø extérieur](schemas/tubeOD.svg)

Diamètre extérieur du tube d'injection.

*Outer diameter of the injection tube.*

### Tube : dépassement hors cadre / Tube: extension past frame

`tubeExt` — défaut / default : `15`

![Tube : dépassement hors cadre](schemas/tubeExt.svg)

Longueur du tube qui dépasse de la face extérieure du cadre (pour brancher la seringue ou le tuyau).

*Length of tube sticking out past the outer face of the frame (to connect the syringe or hose).*

### Renfort à 45° sous le tube / 45° support under the tube

`tubeSupport` — défaut / default : `1`

![Renfort à 45° sous le tube](schemas/tubeSupport.svg)

Ajoute sous le tube un renfort incliné à 45° : il soutient le tube et s'imprime sans support.

*Adds a 45° rib under the tube: it supports the tube and prints without supports.*

### Renfort : longueur libre / Support: free length

`tubeFree` — défaut / default : `15`

![Renfort : longueur libre](schemas/tubeFree.svg)

Longueur au bout du tube laissée sans renfort.

*Length at the end of the tube left without rib.*

### Renfort : largeur / Support: width

`tubeSupportW` — défaut / default : `Ø ext. du tube`

![Renfort : largeur](schemas/tubeSupportW.svg)

Largeur du renfort. 0 = Ø extérieur du tube (flancs tangents au tube).

*Width of the rib. 0 = tube outer diameter (sides tangent to the tube).*

## Air sous pression / Compressed air

### Trous d'air : Ø / Air holes: diameter

`airD` — défaut / default : `4`

![Trous d'air : Ø](schemas/airD.svg)

Diamètre des trous d'air (un par demi-moule), pour démouler à l'air sous pression.

*Diameter of the air holes (one per mold half), to release the part with compressed air.*

### Trous d'air : hauteur / Air holes: height

`airZ` — défaut / default : `auto`

![Trous d'air : hauteur](schemas/airZ.svg)

Hauteur des trous d'air depuis le bas du moule. « auto » : milieu de la cavité.

*Height of the air holes from the bottom of the mold. "auto": middle of the cavity.*

## Vis d'assemblage / Assembly bolts

### Ø des trous de vis / Bolt hole diameter

`boltD` — défaut / default : `5`

![Ø des trous de vis](schemas/boltD.svg)

Diamètre des trous de vis traversant les deux plaques de joint.

*Diameter of the bolt holes through both parting plates.*

### Répartition des vis / Bolt layout

`boltMode` — défaut / default : `pas`

![Répartition des vis](schemas/boltMode.svg)

« pas » : la distance entre vis est imposée ; « nombre » : le nombre de vis est imposé. Les vis sont réparties régulièrement autour de la coque.

*"pas" (pitch): the distance between bolts is set; "nombre" (count): the number of bolts is set. Bolts are spread evenly around the shell.*

### Pas entre trous / Bolt pitch

`boltPitch` — défaut / default : `25`

![Pas entre trous](schemas/boltPitch.svg)

Distance entre deux vis voisines (mode « pas »).

*Distance between two neighbouring bolts ("pas" mode).*

### Nombre de trous / Number of bolts

`boltN` — défaut / default : `12`

![Nombre de trous](schemas/boltN.svg)

Nombre de vis (mode « nombre »).

*Number of bolts ("nombre" mode).*

### Distance bord du trou / coque / Hole edge / shell distance

`boltOffset` — défaut / default : `6.5`

![Distance bord du trou / coque](schemas/boltOffset.svg)

Distance entre le bord des trous de vis et la silhouette de la coque.

*Distance between the edge of the bolt holes and the outline of the shell.*

### Trous d'angle / Corner holes

`pinOn` — défaut / default : `0`

![Trous d'angle](schemas/pinOn.svg)

Ajoute quatre trous dans les angles de la plaque.

*Adds four holes in the corners of the plate.*

### Trous d'angle : Ø / Corner holes: diameter

`pinD` — défaut / default : `3.4`

![Trous d'angle : Ø](schemas/pinD.svg)

Diamètre des trous d'angle.

*Diameter of the corner holes.*

### Trous d'angle : retrait en haut / Corner holes: top inset

`pinInset` — défaut / default : `4`

![Trous d'angle : retrait en haut](schemas/pinInset.svg)

Distance entre le haut du cadre et le bord des trous d'angle du haut.

*Distance from the top of the frame to the edge of the upper corner holes.*

## Cadre et plaque de joint / Frame and parting plate

### Plaque de joint / Parting plate

`plateT` — défaut / default : `3`

![Plaque de joint](schemas/plateT.svg)

Épaisseur de la plaque de joint de chaque demi-moule (le joint fait donc deux fois cette valeur).

*Parting plate thickness of each mold half (the joint is therefore twice this value).*

### Fond / Bottom

`bottomT` — défaut / default : `5`

![Fond](schemas/bottomT.svg)

Épaisseur du fond du moule.

*Thickness of the mold bottom.*

### Cadre (poignées) : épaisseur / Frame (handles): thickness

`frameWall` — défaut / default : `5`

![Cadre (poignées) : épaisseur](schemas/frameWall.svg)

Épaisseur des parois du cadre aux deux extrémités de la plaque et de leurs rebords.

*Thickness of the frame walls at both ends of the plate and of their lips.*

### Cadre : rebord de prise / Frame: grip lip

`frameLip` — défaut / default : `10`

![Cadre : rebord de prise](schemas/frameLip.svg)

Longueur des rebords du cadre, sur lesquels on tire pour séparer les demi-moules.

*Length of the frame lips, pulled on to separate the mold halves.*

### Jeu coque / cadre / Shell / frame gap

`frameGap` — défaut / default : `2`

![Jeu coque / cadre](schemas/frameGap.svg)

Retrait de la coque par rapport aux faces extérieures du cadre : la coque reste en retrait de cette distance.

*Set-back of the shell from the outer faces of the frame: the shell stays this far behind them.*

### Marge latérale / Side margin

`sideMargin` — défaut / default : `18`

![Marge latérale](schemas/sideMargin.svg)

Distance minimale entre la coque et l'extérieur des parois d'extrémité du cadre (agrandie automatiquement si les vis l'exigent).

*Minimum distance between the shell and the outside of the frame end walls (enlarged automatically if the bolts need it).*

### Marge en haut / Top margin

`topMargin` — défaut / default : `20`

![Marge en haut](schemas/topMargin.svg)

Hauteur du cadre au-dessus du haut de la coque.

*Height of the frame above the top of the shell.*

## Casings EMG / EMG casings

### Casings : nombre par anneau / Casings: number per ring

`casingN` — défaut / default : `6`

![Casings : nombre par anneau](schemas/casingN.svg)

Nombre de casings EMG sur chaque anneau autour du bras. Si une zone à éviter ou l'écart minimal en écarte, ils sont replacés (même anneau d'abord, puis les autres) ; un message n'apparaît que si c'est impossible.

*Number of EMG casings on each ring around the arm. If a zone to avoid or the minimum gap pushes some away, they are placed again (same ring first, then the others); a message only appears if this is impossible.*

### Casings : répartition / Casings: layout

`casingSpread` — défaut / default : `nombre`

![Casings : répartition](schemas/casingSpread.svg)

« nombre » : casings répartis régulièrement sur 360°. « pas » : un casing tous les « pas angulaire » degrés à partir de l'angle du premier (arc partiel possible).

*"nombre": casings spread evenly over 360°. "pas": one casing every "angle step" degrees from the first angle (a partial arc is possible).*

### Casings : angle du premier / Casings: first angle

`casingAngle0` — défaut / default : `0`

![Casings : angle du premier](schemas/casingAngle0.svg)

Position du premier casing autour du bras. 0° = côté du pli du coude ; les angles tournent autour de l'axe orienté du coude vers le bout du moignon (sens direct).

*Position of the first casing around the arm. 0° = elbow crease side; angles turn around the axis pointing from the elbow to the end of the limb (right-hand rule).*

### Casings : pas angulaire / Casings: angle step

`casingAngleStep` — défaut / default : `90`

![Casings : pas angulaire](schemas/casingAngleStep.svg)

Angle entre deux casings voisins d'un anneau, en mode « pas ».

*Angle between two neighbouring casings on a ring, in "pas" mode.*

### Casings : un seul anneau / Casings: single ring

`casingOneRing` — défaut / default : `1`

![Casings : un seul anneau](schemas/casingOneRing.svg)

Cochée (par défaut) : tous les casings sont sur un seul anneau, et un casing écarté par une zone à éviter est replacé sur ce même anneau. Décochée : plusieurs anneaux le long du bras (nombre d'anneaux, pas entre anneaux).

*Checked (default): all casings are on a single ring, and a casing pushed away by a zone to avoid is placed again on that same ring. Unchecked: several rings along the arm (number of rings, ring pitch).*

### Casings : nombre d'anneaux / Casings: number of rings

`casingRings` — défaut / default : `1`

![Casings : nombre d'anneaux](schemas/casingRings.svg)

Nombre d'anneaux de casings le long du bras (« un seul anneau » décoché).

*Number of casing rings along the arm ("single ring" unchecked).*

### Casings : distance au pli du coude / Casings: distance from elbow crease

`casingFirst` — défaut / default : `30`

![Casings : distance au pli du coude](schemas/casingFirst.svg)

Distance entre le pli du coude (point placé sur la peau) et le bord des casings le plus proche du coude, mesurée le long de l'axe du moignon, vers le bout.

*Distance from the elbow crease (point placed on the skin) to the edge of the casings nearest the elbow, measured along the limb axis, towards the end.*

### Casings : pas entre anneaux / Casings: ring pitch

`casingRingPitch` — défaut / default : `30`

![Casings : pas entre anneaux](schemas/casingRingPitch.svg)

Distance entre deux anneaux voisins, le long de l'axe (« un seul anneau » décoché).

*Distance between two neighbouring rings, along the axis ("single ring" unchecked).*

### Casings : jeu plot / noyau / Casings: plug / core gap

`casingGap` — défaut / default : `0.4`

![Casings : jeu plot / noyau](schemas/casingGap.svg)

Le plot de la coque descend vers la peau et s'arrête à cette distance du noyau, pour que les moules ne se touchent pas. Le silicone y laisse un film de cette épaisseur, à découper. Le liner exporté en CAO est, lui, percé de part en part.

*The shell plug goes down towards the skin and stops this far from the core, so the molds never touch. The silicone leaves a film of this thickness there, to be cut. The exported CAD liner is cut right through.*

### Casings : écart minimal / Casings: minimum gap

`casingMinGap` — défaut / default : `5`

![Casings : écart minimal](schemas/casingMinGap.svg)

Écart minimal entre les contours de deux casings (mesuré dans le plan de la peau). 0 = ils peuvent presque se toucher.

*Minimum gap between the outlines of two casings (measured in the skin plane). 0 = they may almost touch.*

### Casings : angle minimal / Casings: minimum angle

`casingMinAngle` — défaut / default : `0`

![Casings : angle minimal](schemas/casingMinAngle.svg)

Angle minimal entre deux casings d'un même anneau. 0 = pas de contrainte d'angle.

*Minimum angle between two casings of the same ring. 0 = no angle constraint.*

### Casings : agrandissement de l'esquisse / Casings: sketch growth

`casingGrow` — défaut / default : `0`

![Casings : agrandissement de l'esquisse](schemas/casingGrow.svg)

Agrandit (ou réduit, si négatif) le contour de l'esquisse avant l'extrusion : jeu autour du casing.

*Enlarges (or shrinks, if negative) the sketch outline before extrusion: clearance around the casing.*

## Congés / Fillets

### Congés des angles rentrants / Inner fillets

`filletIn` — défaut / default : `3`

![Congés des angles rentrants](schemas/filletIn.svg)

Rayon des arrondis dans les angles rentrants, dont la jonction coque / plaque (moins de concentration de contraintes).

*Radius of the fillets in inner corners, including the shell / plate junction (less stress concentration).*

### Congés des arêtes externes / Outer fillets

`filletOut` — défaut / default : `1`

![Congés des arêtes externes](schemas/filletOut.svg)

Rayon des arrondis sur les arêtes extérieures (pièces plus agréables, meilleure impression).

*Radius of the rounds on outer edges (nicer parts, better printing).*

## Calcul / Computation

### Pas de grille / Grid step

`pas` — défaut / default : `—`

Finesse du calcul de l'épaississement (taille des cellules de la grille). Plus petit = plus précis mais plus lent et plus gourmand en mémoire.

*Resolution of the thickening computation (grid cell size). Smaller = more accurate but slower and more memory-hungry.*

### Surfaces organiques / Organic surfaces

`surfaces` — défaut / default : `—`

nurbs : peau et cavité en vraies surfaces lisses (B-spline), extérieur à facettes avec congés. facettes : tout en petites faces planes, sauf le noyau, construit en NURBS quand c'est possible (nécessaire au congé du pied des ergots). nurbs-integral : tout en NURBS (expérimental).

*nurbs: skin and cavity as true smooth surfaces (B-spline), faceted outside with fillets. facettes: everything as small flat faces, except the core, built as NURBS when possible (needed for the lug foot fillet). nurbs-integral: everything NURBS (experimental).*

### Faces des surfaces organiques / Organic surface faces

`nfaces` — défaut / default : `—`

Nombre de triangles des surfaces à facettes (coque extérieure). Plus = plus fidèle, fichiers plus lourds, calcul plus long. Option « triangles uniformes » (expérimentale) : triangles réguliers, plus simples à reprendre dans un logiciel de CAO.

*Number of triangles of the faceted surfaces (outer shell). More = more faithful, heavier files, longer computation. "Uniform triangles" option (experimental): regular triangles, easier to edit in CAD software.*
