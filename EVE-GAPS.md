> # ⚠️ DO NOT FILL THIS IN YET — the slot positions are wrong
>
> Verified by hand 2026-08-24, after Wilson queried Run 1:
>
> * **French quatrains 1–8 all have English (EN 1–8).** Run 1's slot, which
>   claims FR 1 has no English, is an artefact. Your opening is intact.
> * There are **no gaps at all through FR 84.** The first real gap is at
>   **FR 85 or 86** (FR 84 ↔ EN 84, but FR 87 ↔ EN 86).
> * The second real gap is **FR 143** (FR 142 ↔ EN 141, FR 143 has no English).
>   Run 2 happened to be right.
> * Spot-verified offsets further in: FR 240 ↔ EN 235, FR 1200 ↔ EN 1177,
>   FR 1900 ↔ EN 1865 — i.e. all 35 gaps fall before FR 1900.
>
> **What is certain:** the count. 1,911 French quatrains − 1,876 English
> = **35 missing**. That is arithmetic, not alignment.
>
> **What is not:** where they are. Three automatic methods were tried
> (proper-noun alignment, cognate block-scan, litany-run sizes) and all
> three disagree with what reading the text shows. The translation is
> idiomatic rather than cognate-heavy, and the litany variants differ by a
> single word, so machine alignment has nothing solid to grip.
>
> The run/slot positions below are therefore **unverified guesses** and at
> least Run 1 is known wrong. Filling them in as they stand would put your
> stanzas in the wrong places. The fix is a verified sweep — see the report
> in the session, or ask for it.

# Ève — worksheet for the 35 untranslated quatrains

Generated 2026-08-24. **A fill-in form, not a report.**

The English — on the site and in the printed Wroot Press edition — carries
1,876 of the French's 1,911 quatrains. The 35 without English are grouped
below into the 21 litany runs they fall in.

## How to fill it in

Each run prints the French quatrains in order. Under each one is either the
first line of your existing English, or an empty slot. Write the missing
English inside the slot, four lines:

```
<<<EN AFTER: Some line of your English
Your first line,
Your second line,
Your third line,
Your fourth line.
>>>
```

The `AFTER:` line names the English stanza the new one follows — that is
what the splice anchors on, so it matters more than any number in this
file. It comes pre-filled with the machine's guess.

**Trust your eye over the machine.** The French-to-English pairing was
built from proper-noun and numeral cues, and inside a litany — where the
variants differ by one word — it can slip by one. If the English line shown
under a French quatrain is plainly the rendering of a neighbour, or if the
pre-filled `AFTER:` anchor is wrong, edit the anchor to the English line the
new stanza should actually follow. A slot you would rather place yourself
can just say `<<<EN AFTER: ???` with a note.

Filled slots splice into `src/content/pieces/s15-c04--eve.en.md`. The print
edition at `~/wroot-press/peguy/edited/eve.md` has the same 35 gaps and
needs the same insertions.

---

## Run 1 — 1 missing

**FR 1**  
Ô mère ensevelie hors du premier jardin,  
Vous n’avez plus connu ce climat de la grâce,  
Et la vasque et la source et la haute terrasse,  
Et le premier soleil sur le premier matin.  

```
<<<EN AFTER: ??? (start of run)




>>>
```

**FR 2**  
Et les bondissements de la biche et du daim  
Nouant et dénouant leur course fraternelle  
Et courant et sautant et s’arrêtant soudain  
Pour mieux commémorer leur vigueur éternelle,  

→ *O mother buried outside of the first garden,*

---

## Run 2 — 3 missing

**FR 142**  
Vous n’avez plus connu la race affirmative.  
Vous n’avez plus connu qu’un peuple qui dit non.  
Et des bourgs de Judée au bourg de Maintenon  
Vous n’avez plus perçu qu’une voix négative.  

→ *You have no longer known the affirmative race.*

**FR 143**  
Vous n’avez plus connu la race positive.  
Vous n’avez plus connu qu’un peuple qui dit non.  
Des châteaux de Judée au château de Chinon  
Vous n’avez plus perçu qu’une voix négative.  

```
<<<EN AFTER: You have no longer known the affirmative race.




>>>
```

**FR 144**  
Vous n’avez plus connu qu’une race inventive.  
Vous n’avez plus connu qu’un peuple qui dit non.  
De la voix de Judith à la voix de Manon  
Vous n’avez plus connu qu’une race fautive.  

→ *You have only known of an inventive people.*

**FR 145**  
Vous n’avez enfanté qu’une race plaintive,  
Tantôt rivée au sol, tantôt victorieuse,  
Tantôt martyre et sainte, et sage ou furieuse,  
Ô mère et c’est ma race et la race captive  

```
<<<EN AFTER: You have only known of an inventive people.




>>>
```

**FR 146**  
Constamment accotée aux murs de sa prison  
Et vous seule vivace et seule industrieuse,  
Vous vous dépensez toute, ô seule besogneuse,  
À laver la vaisselle et ranger la maison.  

```
<<<EN AFTER: You have only known of an inventive people.




>>>
```

**FR 147**  
Ô vous qui pourchassez jusqu’au fin fond des coins  
La poussière et l’ordure et toute impureté,  
Toute disconvenance et toute improbité.  
Maîtresse des labeurs, des veilles et des soins,  

→ *You have only given birth to a plaintive race,*

---

## Run 3 — 1 missing

**FR 170**  
Que n’avez-vous aussi balayé les soldats,  
Et l’injustice assise au cœur du tribunal.  
Et le treizième apôtre et le baiser vénal,  
Et le consentement aux lèvres de Judas.  

→ *What have you also swept away of the soldiers,*

**FR 171**  
Que n’avez-vous alors, ô femme de ménage,  
Essuyé le péché devant qu’il fût commis.  
Que n’avez-vous enfin dans votre voisinage  
Accueilli le sauveur avant qu’il fût promis.  

```
<<<EN AFTER: What have you also swept away of the soldiers,




>>>
```

**FR 172**  
Que n’avez-vous alors, ô mon âme, ô ma mère,  
Essuyé les deux pleurs jaillis des mêmes yeux.  
Que n’avez-vous alors, ô cent fois centenaire,  
Recueilli le seul cri poussé vers d’autres cieux.  

→ *What do you have then, O woman of the cleaning,*

---

## Run 4 — 1 missing

**FR 190**  
Vous savez aujourd’hui ce que chacun détourne,  
Le roi, le gouverneur, le Christ et le larron,  
Le bourgeois, le vilain, le clerc et le baron,  
Et par là vous savez ce que l’homme contourne :  

→ *You know today what everyone of them diverts,*

**FR 191**  
C’est le cap de la mort et c’est l’oubli de Dieu.  
Et de la haute mer et du dernier naufrage.  
Et du phare et du port et du dernier barrage.  
Et de prendre la foi juste par le milieu.  

```
<<<EN AFTER: You know today what everyone of them diverts,




>>>
```

**FR 192**  
Vous savez aujourd’hui ce que chacun détourne,  
L’intendant, le notaire et le même gardien.  
Et par là vous savez comment tout homme tourne :  
Mais quand on avait tout, on ne détournait rien.  

→ *It is the cape of death and forgetting of God.*

---

## Run 5 — 1 missing

**FR 268**  
Vous avez pu ranger et la sainte colline,  
Autrement dit Sion, après qu’elle eut péri.  
Vous avez pu ranger et la creuse ravine  
Où coulait le Cédron, après qu’il fut tari.  

→ *You have been able to arrange the holy hill,*

**FR 269**  
Vous avez pu ranger la chaise du préteur  
Et le préteur lui-même : après qu’il eut servi.  
Et les bancs du public et le blasphémateur  
Et la tourbe et la foule : après qu’elle eut suivi.  

```
<<<EN AFTER: You have been able to arrange the holy hill,




>>>
```

**FR 270**  
Vous avez pu ranger l’auguste tribunal.  
Vous écoutez parler les interlocuteurs.  
Vous écoutez marcher tout le code pénal.  
Vous écoutez chanter tous les persécuteurs.  

→ *You have been able to arrange the praetor’s chair*

---

## Run 6 — 1 missing

**FR 354**  
Quand ils traverseront la place du Martroi,  
Quand ils s’amasseront sur le pavé des villes,  
Quand ils resalueront les batailles civiles,  
Et le royaume assis dans le giron du roi ;  

→ *When they will traverse Saint Joan’s place du Martroi,*

**FR 355**  
Quand l’homme relevé du plus ancien tombeau  
Écartera la pierre et le vase d’oubli,  
Quand le plus vieil aveugle et l’homme enseveli  
Rallumera l’éclair du plus ancien flambeau ;  

```
<<<EN AFTER: When they will traverse Saint Joan’s place du Martroi,




>>>
```

**FR 356**  
Quand l’homme relevé de la plus vieille tombe  
Écartera la ronce et les fleurs du hallier,  
Quand il remontera le vétuste escalier  
Où le pied du silence à chaque pas retombe ;  

→ *When man rose again from that most ancient tomb*

---

## Run 7 — 2 missing

**FR 445**  
Et vous savez aussi ce que tout homme tente :  
C’est de se réchapper des mains de l’Éternel.  
C’est de cuver sa peine et de planter sa tente  
Dans le recordement de son rêve charnel.  

→ *And you also know what it is that tempts all men:*

**FR 446**  
Et vous savez aussi ce que tout homme tente :  
C’est de se réchapper des mains de son Sauveur.  
C’est de se libérer de la vieille épouvante  
Afin de retomber dans la turpide peur.  

```
<<<EN AFTER: And you also know what it is that tempts all men:




>>>
```

**FR 447**  
Et vous savez aussi ce que tout homme tente :  
C’est de se réchapper des mains de son bonheur.  
Et c’est de s’évader des jours de son honneur.  
Et de le mettre en gage et de le mettre en vente.  

```
<<<EN AFTER: And you also know what it is that tempts all men:




>>>
```

**FR 448**  
Et vous savez aussi ce que tout homme tente :  
C’est de se réchapper des chemins du salut.  
Et c’est de s’évader d’un bonheur absolu.  
Et de se consumer dans une vaine attente.  

→ *And you also know what it is that tempts all men:*

---

## Run 8 — 2 missing

**FR 530**  
Des révolutions plus mortes que des trônes.  
Des progrès plus cassés que la vieille habitude.  
Des secrets plus connus que Louis XI et Latude.  
Des évolutions plus sages que des prônes.  

→ *The revolutions deadlier than any thrones.*

**FR 531**  
Et moi je vous salue ô pleine de disgrâce.  
Vous avez tant mené la charrue et les bœufs.  
Vous avez tant versé sur votre pauvre race  
Le vain déversement de vos stériles vœux.  

```
<<<EN AFTER: The revolutions deadlier than any thrones.




>>>
```

**FR 532**  
Et moi je vous salue ô reine de disgrâce.  
Vous avez tant lié ces périssables nœuds.  
Vous avez tant versé sur votre auguste race  
Le long désarmement de vos paisibles vœux.  

```
<<<EN AFTER: The revolutions deadlier than any thrones.




>>>
```

**FR 533**  
Et moi je vous salue ô temple de disgrâce.  
Vous avez tant lavé vos périssables yeux.  
Vous avez tant versé sur votre noble race  
Le long démembrement de vos fragiles vœux.  

→ *And me I greet you O Lady full of disgrace.*

---

## Run 9 — 4 missing

**FR 606**  
Les autres n’ont connu que le miel dans des ruches.  
Les autres n’ont connu qu’un miel hexagonal.  
Et les autres n’ont vu le ciel que dans des cruches.  
Et l’énorme Océan dans un pauvre canal.  

→ *The others have just known honey in honeycombs.*

**FR 607**  
Les autres n’ont connu que l’étable et la grange.  
Vous avez innové la charrue et la houe.  
Les autres n’ont connu que la commune fange.  
Vous avez inventé d’entrer dans cette boue.  

```
<<<EN AFTER: The others have just known honey in honeycombs.




>>>
```

**FR 608**  
Les autres n’ont connu qu’une plane misère.  
Mais vous avez connu cette descension.  
Et vous avez connu cette dissension.  
Vous avez vu semer les roses du rosaire.  

```
<<<EN AFTER: The others have just known honey in honeycombs.




>>>
```

**FR 609**  
Les autres n’ont connu que d’être malheureux.  
Vous avez innové d’entrer dans ces dégoûts.  
Vous avez inventé d’entrer au chemin creux.  
Dans la honte et l’ordure et la ronce et le houx.  

```
<<<EN AFTER: The others have just known honey in honeycombs.




>>>
```

**FR 610**  
Les autres n’ont connu que d’être dispersés.  
Mais vous avez connu cette dispersion.  
Les autres n’ont connu que d’être déversés.  
Mais vous avez connu cette déversion.  

```
<<<EN AFTER: The others have just known honey in honeycombs.




>>>
```

**FR 611**  
Les autres n’ont connu que d’être divisé.  
Mais vous avez connu cette division.  
Les autres n’ont connu que la dérision.  
Mais vous avez connu d’être débaptisé.  

→ *The others have only known the stable and barn.*

---

## Run 10 — 3 missing

**FR 686**  
Tant que le crime est là, tant que le meurtre est maître,  
Nous couchons à ses pieds nos résignations.  
Tant que Satan est dieu, tant que Satan est prêtre,  
Nous plions à ses pieds nos génuflexions.  

→ *As long as crime is there, while murder is master,*

**FR 687**  
Aussi vous le savez, nos réprobations  
Ne se lèvent jamais que quand il est trop tard.  
Quand le char est passé qui voiturait César,  
Alors nous soulevons nos conspirations.  

```
<<<EN AFTER: As long as crime is there, while murder is master,




>>>
```

**FR 688**  
Seule vous le savez, nos résignations  
Ne se couchent jamais qu’aux autels des faux dieux.  
Nous n’apportons jamais sur les derniers hauts lieux  
Que des cœurs délavés de consolations.  

```
<<<EN AFTER: As long as crime is there, while murder is master,




>>>
```

**FR 689**  
Seule vous le savez, nos imprécations  
N’assaillent que le pauvre et le plus malheureux.  
Nous n’apportons jamais à des cœurs douloureux  
Que des cœurs contractés de tribulations.  

```
<<<EN AFTER: As long as crime is there, while murder is master,




>>>
```

**FR 690**  
Seule vous le savez, nos supplications  
Ne se courbent jamais qu’aux autels des faux dieux.  
Nous n’apportons jamais sur les derniers hauts lieux  
Que des cœurs écrasés de consternations.  

→ *Also you know it, all of our reprobations*

---

## Run 11 — 1 missing

**FR 804**  
Le sang que j’ai versé sous la lance de Rome,  
Le sang artériel que j’ai versé pour vous  
Le jour que je tombai sur mes maigres genoux,  
C’était le sang d’un juste et c’était du sang d’homme.  

→ *The blood that I poured out under the lance of Rome,*

**FR 805**  
Le sang que j’ai versé sous la feinte couronne,  
Les pleurs que j’ai versés sous cette multitude ;  
Les mots que j’ai versés dans ma similitude,  
Les coups que j’ai reçus sous la double colonne ;  

```
<<<EN AFTER: The blood that I poured out under the lance of Rome,




>>>
```

**FR 806**  
Le verbe que j’ai mis en forme de parole  
Et l’amour que j’ai mis en forme de bonté,  
La gerbe que j’ai mise en forme d’unité,  
Le grain que j’ai semé dans toute parabole ;  

→ *The blood that I poured out under the pretend crown,*

---

## Run 12 — 1 missing

**FR 907**  
Et ce sang qui devait un jour sur le Calvaire  
Tomber comme une pluie aux sables de la grève  
N’était dans cette auberge et dans ce jeune rêve  
Que l’irrigation d’une rose paupière.  

→ *And this blood which was to someday on Calvary*

**FR 908**  
L’impérial débat du jour et de la nuit  
Marquait dans ce silence une invisible trêve.  
Et le temps suspendu, dans cet humble réduit  
Découpait les contours d’une heure chaste et brève.  

```
<<<EN AFTER: And this blood which was to someday on Calvary




>>>
```

**FR 909**  
Le départagement de la nuit et du jour  
Sur le tracé commun marquait une heure brève.  
Le déharnachement de tendresse et d’amour  
Sur le parvis commun posait une humble trêve.  

→ *The imperial one debates all day and night*

---

## Run 13 — 1 missing

**FR 950**  
Et ces gouvernements et ces deux majordomes  
Du haut de leur museau pesaient le Grand Dauphin.  
Et ces deux renchéris et ces deux museau fin  
Contemplaient l’héritier des rois et des royaumes.  

→ *And these two governments and these two majordomos.*

**FR 951**  
Et ces deux prébendés et ces deux gros chanoines  
Contemplaient le seigneur du siècle et de la règle.  
Et ces deux débridés et ces deux premiers moines  
Contemplaient le seigneur de l’avoine et du seigle.  

```
<<<EN AFTER: And these two governments and these two majordomos.




>>>
```

**FR 952**  
Et ces hommes du peuple et ces représentants  
Du haut de leur grandeur pesaient ce petit frère.  
Et ces hommes de tête et ces deux compétents  
Du haut de leur grosseur narguaient ce petit père.  

→ *And these two presold ones and these two large canons*

---

## Run 14 — 1 missing

**FR 962**  
Et ces maîtres de l’homme et ces gouvernateurs  
Gouvernaient cet enfant que nous n’avons pas su.  
Et ces préfets de Rome et ces procurateurs  
Gardaient ce fils de Dieu que nous n’avons pas pu.  

→ *And these masters of men and these two governors*

**FR 963**  
Et ces deux gros bedons, ces hommes d’importance  
Laissaient leur bel esprit courir la pretentaine.  
Et à notre défaut et par notre inconstance  
Ils veillaient cet enfant dans sa maigre futaine.  

```
<<<EN AFTER: And these masters of men and these two governors




>>>
```

**FR 964**  
Et notre incohérence et notre inconsistance  
Abandonnaient l’enfant à ces deux beaux danseurs.  
Et notre suffisance et notre inadvertance  
Abandonnaient l’enfant à ces deux grands penseurs.  

→ *And these two large bellies, these men of importance*

---

## Run 15 — 3 missing

**FR 1291**  
Il allait hériter de tout ce qui se lègue  
Et celui qui n’a rien, Jésus seul en hérite.  
Il allait hériter de tout ce qu’on relègue  
Et de ce qu’on méprise aux marchés du mérite.  

→ *He was going to inherit all that bequeaths*

**FR 1292**  
Il allait hériter de nos états-civils.  
De ceux qui nous font dire : Une vie est à nous.  
Seigneur nous n’avons rien que ces portiques vils  
Et le roidissement de nos roides genoux.  

```
<<<EN AFTER: He was going to inherit all that bequeaths




>>>
```

**FR 1293**  
Il allait hériter des titres cadastraux,  
De ceux qui nous font maître et seigneur de la terre  
Et qui nous font régner dans des cantons ruraux  
Au nom du droit civil par les mains du notaire.  

```
<<<EN AFTER: He was going to inherit all that bequeaths




>>>
```

**FR 1294**  
Il allait hériter de nos maîtres avides,  
De ceux qui nous font dire : Une science est à nous.  
Seigneur nous n’avons rien que nos cartables vides  
Et l’abdication de nos roides genoux.  

```
<<<EN AFTER: He was going to inherit all that bequeaths




>>>
```

**FR 1295**  
Il allait hériter des biens paraphernaux.  
Il en ferait sa dot et celle de sa mère.  
Il allait hériter des palais infernaux.  
Il en ferait son lot et celui de son père.  

→ *He was going to inherit our civil states.*

---

## Run 16 — 1 missing

**FR 1371**  
Et ce n’est pas du Code et de ses accessoires  
Que nous nous recouvrirons dans ce recueillement.  
Et non plus du Codex et de ses balançoires  
Que nous aurons couvert notre dépouillement.  

→ *And this is not the Code nor its accessories*

**FR 1372**  
Et nos yeux chercheront pour l’âme scélérate  
Une autre couverture, un autre couvrement.  
Et nos yeux chercheront pour ce recouvrement  
Le maternel manteau d’une illustre Avocate.  

```
<<<EN AFTER: And this is not the Code nor its accessories




>>>
```

**FR 1373**  
Et nos yeux chercheront pour l’âme candidate  
Une autre couverture, un autre couvrement.  
Et nos yeux chercheront pour ce recouvrement  
L’éblouissant manteau d’une jeune Avocate.  

→ *And our eyes will search for such a villainous soul*

---

## Run 17 — 1 missing

**FR 1414**  
Et nous ne fierons rien qu’aux verbes de prière  
Parce que Jésus-Christ les avait entendus.  
Et nous ne fierons rien qu’aux verbes de misère  
Parce que Jésus-Christ les avait dépendus.  

→ *And we will trust in nothing save the words of prayer*

**FR 1415**  
Et nous ne fierons rien qu’aux vergues de prière  
Parce que c’est Jésus qui nous les a clouées.  
Et nous ne fierons rien qu’aux vergues de misère  
Parce que c’est Jésus qui nous les a nouées.  

```
<<<EN AFTER: And we will trust in nothing save the words of prayer




>>>
```

**FR 1416**  
Et nous ne fierons rien qu’aux vergues de prière  
Parce que c’est Jésus qui nous les a croisées.  
Et nous ne fierons rien qu’aux vergues de misère  
Parce que c’est Jésus qui nous les a toisées.  

→ *And we will trust in nothing save the yards of prayer*

---

## Run 18 — 1 missing

**FR 1463**  
Ce n’est pas ces marmots et ces manche à balais  
Qui nous balayeront le devant de notre âme.  
Et ces diseurs de mots et ces parfaits valets  
Qui nous inclineront aux pieds de Notre Dame.  

→ *These are not the youthful brats and the broom handles*

**FR 1464**  
Et ce ne sera pas ces maîtres de relais  
Qui nous feront courir notre dernière poste.  
Et ce ne sera pas ces maîtres des délais  
Qui feront consumer le dernier holocauste.  

```
<<<EN AFTER: These are not the youthful brats and the broom handles




>>>
```

**FR 1465**  
Ce n’est pas ces faquins et ces nobles varlets  
Qui nous introduiront dans la vieille demeure.  
Ce n’est pas ces coquins et ces maîtres de l’heure  
Qui nous introduiront dans le dernier palais.  

→ *And these will not be the masters of the relay*

---

## Run 19 — 1 missing

**FR 1610**  
Et ce ne sera pas ces illustres blancs-becs  
Qui nous remplaceront le triple *Hosanna*.  
Et ce ne sera pas tous leurs salamalecs  
Qui nous remplaceront un *Salve, regina*.  

→ *And this will not be the illustrious white beaks*

**FR 1611**  
Et ce ne sera pas leurs illustres bons mots  
Qui nous remplaceront une auguste parole.  
Et ce ne sera pas ces beaux maîtres d’école  
Qui viendront nous chercher dans nos derniers hameaux.  

```
<<<EN AFTER: And this will not be the illustrious white beaks




>>>
```

**FR 1612**  
Et ce ne sera pas ces diseurs de bons mots  
Qui nous remplaceront une illustre parole.  
Et ce ne sera pas dans leurs maisons d’école  
Que nous apporterons l’oubli de tous les maux.  

→ *And this will not be their illustrious good words*

---

## Run 20 — 4 missing

**FR 1632**  
Et ce ne sera pas ces brumeux prétendants  
Qui feront le pourchas d’une autre Pénélope.  
Et ce ne sera pas ces fameux intendants  
Qui sauront se sortir de l’antre du Cyclope.  

→ *And this will not be the very misty suitors*

**FR 1633**  
Ce n’est pas ces préteurs et ces inaccessibles  
Qui nous introduiront dans un dernier État.  
Ce n’est pas ces questeurs et ces inamovibles  
Qui nous feront entrer dans le dernier sénat.  

```
<<<EN AFTER: And this will not be the very misty suitors




>>>
```

**FR 1634**  
Ce n’est pas ces galants et ces beaux ténébreux  
Qui viendront nous chercher dans notre turpitude.  
Ce n’est pas ces savants et ces maîtres d’étude  
Qui viendront nous chercher quand nous serons affreux.  

```
<<<EN AFTER: And this will not be the very misty suitors




>>>
```

**FR 1635**  
Ce n’est pas leur peau mate et leur face polie  
Qui viendra nous chercher dans notre enterrement.  
Ce n’est pas leur peau plate et leur effarement  
Qui viendra nous lever notre mélancolie.  

```
<<<EN AFTER: And this will not be the very misty suitors




>>>
```

**FR 1636**  
Ce n’est pas leur peau grasse et leur lèvre jolie  
Qui viendra nous chercher dans notre enterrement.  
Ce n’est pas leur peau basse et leur effleurement  
Qui viendra nous lever notre mélancolie.  

```
<<<EN AFTER: And this will not be the very misty suitors




>>>
```

**FR 1637**  
Ce n’est pas un poignard dans une panoplie  
Qui combattra pour nous un suprême combat.  
Et ce ne sera pas leur éternel débat  
Qui viendra nous lever notre mélancolie.  

→ *These are not the lenders and inaccessible ones*

---

## Run 21 — 1 missing

**FR 1799**  
Ces yeux qui tant avaient guetté les hirondelles  
Ne guettèrent plus rien que les dons de l’Esprit.  
Ces yeux qui tant avaient guetté les hirondelles  
Ne guettèrent plus rien que de voir Jésus-Christ.  

→ *These eyes which had watched so many of the swallows*

**FR 1800**  
Diligente bergère, inlassable gardienne,  
L’une est morte au milieu de toute chrétienté.  
Diligente bergère, inlassable gardienne,  
L’autre est morte au milieu de toute chrétienté.  

```
<<<EN AFTER: These eyes which had watched so many of the swallows




>>>
```

**FR 1801**  
Vigilante bergère, aïeule et paroissienne,  
L’une est morte au milieu de toute chrétienté.  
Vigilante bergère, enfant et paroissienne,  
L’autre est morte au milieu de toute chrétienté.  

→ *Diligent shepherd and tireless guardian,*

---
