# Comprendre l'IRM, du proton à l'image

Ce document explique le fonctionnement d'une IRM pour un lecteur qui n'est pas physicien : un développeur, un étudiant, un curieux. Il part des protons et arrive jusqu'au code de ce projet. Chaque partie indique où la notion apparaît dans la simulation.

---

## 1. La matière première : les protons d'hydrogène

Le corps humain est composé d'environ 60 % d'eau, et chaque molécule d'eau (H₂O) contient deux atomes d'hydrogène. Le noyau d'un atome d'hydrogène est un simple **proton**.

Un proton se comporte comme une toute petite boussole : il possède un **moment magnétique** (on parle de *spin*). Sans champ magnétique extérieur, ces milliards de boussoles pointent dans toutes les directions, et leurs effets s'annulent.

> **Pourquoi l'hydrogène ?** Parce qu'il est partout dans le corps et qu'il donne le signal le plus fort de tous les noyaux utilisables. L'IRM est en pratique une carte de l'eau et des graisses.

---

## 2. Le champ B0 : aligner les protons

L'IRM place le patient dans un champ magnétique intense et uniforme, noté **B0**.

| Contexte | Champ magnétique |
|---|---|
| Champ terrestre | ~0,00005 T (50 µT) |
| Aimant de frigo | ~0,005 T |
| IRM bas champ | ~0,01 à 0,1 T |
| IRM hospitalière | 1,5 T ou 3 T |
| IRM de recherche | 7 T et plus |

Dans ce champ, une petite majorité de protons s'aligne dans le sens de B0. L'écart est minuscule (quelques protons par million à 1,5 T), mais comme il y en a des milliards de milliards, il en résulte une **aimantation globale** mesurable. Plus B0 est fort, plus cet excédent de protons alignés est grand, et plus le signal sera fort.

---

## 3. La précession et la fréquence de Larmor

Les protons ne s'alignent pas sagement : ils **tournoient** autour de l'axe de B0, comme une toupie qui penche autour de la verticale. C'est la **précession**.

La vitesse de ce tournoiement, la **fréquence de Larmor**, est proportionnelle au champ :

```
f = γ × B0        avec γ ≈ 42,58 MHz par tesla pour l'hydrogène
```

| Champ B0 | Fréquence de Larmor |
|---|---|
| 3 T | ~128 MHz |
| 1,5 T | ~64 MHz |
| 50 mT | ~2,1 MHz |
| 10 mT | ~0,43 MHz |

C'est la clé de tout : **la fréquence dépend du champ**. Si on fait varier le champ d'un endroit à l'autre, chaque endroit "chante" à sa propre fréquence.

---

## 4. L'impulsion radio et le signal

1. **Excitation.** On envoie une brève impulsion radio (RF) exactement à la fréquence de Larmor. C'est la **résonance** : seuls les protons qui tournent à cette fréquence absorbent l'énergie. L'aimantation bascule, par exemple de 90° dans le plan perpendiculaire à B0.
2. **Signal.** L'aimantation basculée tourne à la fréquence de Larmor. Un aimant qui tourne près d'une bobine y crée un courant : c'est le principe d'une dynamo. Une **antenne de réception** capte ce faible signal radio.
3. **Retour à l'équilibre (relaxation).** Le signal ne dure pas. L'aimantation revient vers B0 selon deux mécanismes :
   - **T1** : la repousse de l'aimantation le long de B0 (quelques centaines de ms à quelques secondes) ;
   - **T2** : la perte de synchronisation entre protons, qui éteint le signal (quelques dizaines à centaines de ms).

**Chaque tissu a ses propres T1 et T2.** La graisse, le muscle, le liquide céphalo-rachidien ou une tumeur ne reviennent pas à l'équilibre au même rythme. En choisissant le moment où l'on écoute, on obtient des images "pondérées T1" ou "pondérées T2", qui font ressortir des tissus différents. C'est ce qui rend l'IRM si riche pour les tissus mous.

> Dans ce projet, la relaxation n'est pas simulée (voir les limites) : l'image du fantôme joue directement le rôle de la carte de contraste.

---

## 5. Les gradients : savoir d'où vient le signal

À ce stade, l'antenne capte le signal de tout le corps mélangé. Pour faire une **image**, il faut savoir d'où vient chaque morceau de signal.

On ajoute des **gradients** : des bobines qui font varier légèrement le champ magnétique selon la position (en x, y, z). Puisque la fréquence dépend du champ, **la position est encodée dans le signal** :

- **Sélection de coupe** : un gradient appliqué pendant l'impulsion RF fait que seule une tranche du corps est à la bonne fréquence et s'excite ;
- **Encodage en fréquence** : pendant la lecture du signal, chaque colonne de l'image émet à une fréquence différente ;
- **Encodage en phase** : avant la lecture, un gradient bref décale la phase de chaque ligne différemment. On répète l'acquisition avec des gradients de phase différents, **une ligne du k-space par répétition**.

> **Analogie dev :** c'est comme attribuer un identifiant unique à chaque pixel, encodé dans la fréquence et la phase du signal qu'il émet.

Le bruit de "marteau-piqueur" d'une IRM, c'est le bruit des gradients qu'on allume et éteint très vite.

---

## 6. Le k-space : l'image vue en fréquences

Chaque mesure remplit une ligne d'une matrice appelée **k-space**. Ce n'est pas une image : c'est la **transformée de Fourier** de l'image, c'est-à-dire sa décomposition en motifs ondulatoires de différentes finesses.

| Zone du k-space | Ce qu'elle contient | Si on la perd… |
|---|---|---|
| **Centre** (basses fréquences) | Contraste global, grandes formes | L'image ne garde que les contours, sans contraste |
| **Bords** (hautes fréquences) | Contours nets, petits détails | L'image devient floue, avec des oscillations autour des contours (artefact de Gibbs) |

Une **transformée de Fourier inverse 2D** (FFT inverse) convertit le k-space en image. C'est le cœur logiciel d'une IRM.

> **Dans le code :** `image_to_kspace()` et `kspace_to_image()` dans [`lowfield_mri.py`](../lowfield_mri.py). Le test `test_aller_retour_kspace_sans_perte` vérifie que l'aller-retour ne perd rien, et `test_energie_concentree_au_centre_du_kspace` que l'essentiel de l'énergie est bien au centre.

**Pourquoi un examen est-il long ?** Parce qu'il faut une répétition par ligne de phase, avec à chaque fois une attente pour que les protons se relaxent. 256 lignes × quelques secondes, et on arrive à plusieurs minutes par séquence.

---

## 7. Le problème du bas champ : le rapport signal/bruit

Le **SNR** (*signal-to-noise ratio*, rapport signal/bruit) mesure la force du signal utile par rapport au bruit de fond.

En bas champ, le signal est attaqué deux fois :
1. **moins de protons alignés en excès**, car l'aimantation est proportionnelle à B0 ;
2. **une fréquence de Larmor plus basse**, donc une tension induite plus faible dans l'antenne.

Pendant ce temps, le **bruit électronique** de l'antenne et du patient ne diminue pas autant. Résultat : le SNR chute fortement quand le champ baisse, et l'image devient granuleuse. **Les petites structures disparaissent en premier**, or ce sont souvent celles qui comptent pour un diagnostic précoce.

> **Dans le code :** `add_lowfield_noise()` ajoute un bruit gaussien complexe dans le k-space, calibré pour obtenir le SNR voulu dans l'image. Le test `test_snr_calibre` vérifie cette calibration.

### Alors pourquoi faire du bas champ ?

| | IRM 1,5–3 T | IRM bas champ |
|---|---|---|
| Aimant | Supraconducteur, refroidi à l'hélium liquide | Permanent ou résistif, sans cryogénie |
| Poids | Plusieurs tonnes | Beaucoup plus léger, parfois mobile |
| Coût | Plusieurs millions d'euros, plus une salle dédiée | Une fraction de ce coût |
| Accès | Limité, longues listes d'attente | Possible au lit du patient, dans des pays sous-équipés |
| Image | Excellente | Bruitée : tout l'enjeu est là |

L'IRM bas champ échange de la qualité de signal contre de l'accessibilité. La recherche actuelle consiste à **récupérer cette qualité par d'autres moyens** : capteurs plus sensibles, réduction active du bruit, reconstruction par algorithmes et par IA.

---

## 8. Les leviers pour récupérer une image exploitable

| Levier | Principe | Gain | Coût |
|---|---|---|---|
| **Moyennage (NEX)** | Répéter l'acquisition et faire la moyenne : le signal s'additionne, le bruit aléatoire se compense | Le bruit baisse en 1/√NEX, soit environ 10·log10(NEX) dB | Examen NEX fois plus long |
| **Débruitage** | Post-traitement de l'image (ici, variation totale) qui lisse le bruit en préservant les contours | Gratuit en temps d'examen | Peut effacer les plus petits détails |
| **Sous-échantillonnage** | N'acquérir qu'une partie des lignes du k-space | Examen plus rapide | Artefacts de repliement |
| **Reconstruction avancée** | Compressed sensing, deep learning : exploiter ce qu'on sait d'une image "réaliste" pour combler les trous | Images nettes à partir de peu de données | Complexité, validation médicale indispensable |

**Le point clé que montre la simulation :** le moyennage réduit le bruit, mais il **ne récupère pas l'information jamais mesurée**. En sous-échantillonnage x2, moyenner 8 acquisitions ne rapporte plus que ~2 dB, contre ~9 dB avec un k-space complet.

> **Dans le code :** `undersampling_mask()` garde toujours le centre du k-space (le contraste) et tire des lignes au hasard ailleurs. Le test `test_moyennage_gain_theorique` vérifie le gain de ~9 dB pour NEX = 8.

---

## 9. Mesurer la qualité d'une image

- **PSNR** (*peak signal-to-noise ratio*, en dB) : compare pixel par pixel avec l'image de référence. Plus il est élevé, mieux c'est. +3 dB correspond à une erreur quadratique divisée par 2 environ.
- **SSIM** (*structural similarity*, de 0 à 1) : compare la structure (contours, textures, contraste local). Plus proche de la perception humaine que le PSNR.

Les deux sont complémentaires : un débruitage peut peu changer le PSNR mais beaucoup améliorer le SSIM, comme on le voit dans les résultats du projet (SSIM de 0,41 à 0,53).

---

## 10. Glossaire

| Terme | Définition courte |
|---|---|
| **B0** | Le champ magnétique principal de l'IRM |
| **Spin** | Propriété magnétique du proton, qui le fait se comporter comme une petite boussole |
| **Fréquence de Larmor** | Fréquence de précession des protons, proportionnelle à B0 |
| **RF** | Radiofréquence : l'impulsion qui bascule les protons |
| **T1 / T2** | Temps de relaxation, propres à chaque tissu, à l'origine du contraste |
| **Gradient** | Variation du champ selon la position, qui sert à localiser le signal |
| **k-space** | Matrice des fréquences spatiales mesurées ; sa FFT inverse donne l'image |
| **FFT** | Transformée de Fourier rapide, l'algorithme qui passe du k-space à l'image |
| **SNR** | Rapport signal/bruit |
| **NEX** | Nombre d'acquisitions moyennées |
| **Zero-filling** | Remplacer les lignes non mesurées du k-space par des zéros avant la FFT |
| **Artefact de Gibbs** | Oscillations autour des contours quand on coupe les hautes fréquences |
| **Repliement (aliasing)** | Artefact dû à un k-space sous-échantillonné : des copies fantômes de l'image se superposent |
| **Fantôme Shepp-Logan** | Image de test standard qui imite une coupe de cerveau avec des ellipses |
