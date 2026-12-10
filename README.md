# Lowfield MRI Simulator

\<p align="center">   \<img src="docs/images/irm-overview\.png" alt="Fonctionnement général d'une IRM" width="900"/> \</p>

\<p align="center">   \<strong>From Magnetic Resonance Physics to Image Reconstruction\</strong> \</p>

\<p align="center">   Simulation d'une acquisition IRM bas champ : du signal magnétique au k-space, jusqu'à la reconstruction de l'image. \</p>

\<p align="center">
&#x20; ![Python]\([https://img.shields.io/badge/Python-3.12-blue](https://img.shields.io/badge/Python-3.12-blue))
&#x20; ![License]\([https://img.shields.io/badge/License-MIT-green](https://img.shields.io/badge/License-MIT-green))
\</p>

---

## 1. Introduction : qu'est-ce que l'IRM ?

L'**Imagerie par Résonance Magnétique (IRM)** est une technique d'imagerie médicale qui permet d'observer l'intérieur du corps humain sans utiliser de rayonnements ionisants.

Contrairement à la radiographie et au scanner, l'IRM repose sur les propriétés magnétiques des noyaux atomiques, principalement ceux de l'hydrogène, très présents dans les tissus biologiques en raison de leur teneur en eau et en graisse.

Son fonctionnement repose sur quatre éléments principaux :

- Un champ magnétique statique puissant (B0).
- Des impulsions radiofréquences (RF).
- Des gradients de champ magnétique pour localiser le signal.
- Des antennes permettant de réceptionner le signal électromagnétique.

L'ensemble de ces mécanismes permet de transformer un signal physique extrêmement faible en une image médicale exploitable.

## 2. Comment fonctionne une IRM ?

### 2.1. Le champ magnétique (B0)

\<p align="center">
&#x20; \<img src="docs/images/magnetic-field.png" width="650" alt="Alignement des spins dans un champ magnétique"/>
\</p>

Le patient est placé dans un champ magnétique statique appelé B0.

Les noyaux d'hydrogène possèdent une propriété quantique appelée *spin*, associée à un moment magnétique.

En présence du champ magnétique, les spins présentent des états énergétiques différents. Un léger excédent de population dans l'état de plus basse énergie produit une aimantation macroscopique longitudinale.

### 2.2. L'excitation par radiofréquence (RF)

\<p align="center">
&#x20; \<img src="docs/images/rf-excitation.png" width="650" alt="Excitation radiofréquence des spins"/>
\</p>

Une impulsion radiofréquence est envoyée à la fréquence de résonance des protons, appelée fréquence de Larmor.

Cette excitation modifie l'orientation de l'aimantation macroscopique et crée une composante transversale mesurable.

La fréquence de Larmor dépend directement du champ magnétique :

**ω0 = γ × B0**

Avec :

- ω0 : fréquence angulaire de Larmor.
- γ : rapport gyromagnétique.
- B0 : intensité du champ magnétique.

### 2.3. La relaxation T1 et T2

\<p align="center">
&#x20; \<img src="docs/images/relaxation-t1-t2.png" width="650" alt="Relaxations longitudinale T1 et transversale T2"/>
\</p>

Après l'excitation RF, l'aimantation évolue selon deux phénomènes physiques fondamentaux :

- **T1 – Relaxation longitudinale :** récupération progressive de l'aimantation dans la direction du champ magnétique principal.
- **T2 – Relaxation transversale :** perte progressive de cohérence de phase entre les spins.

Ces propriétés varient selon les tissus biologiques et contribuent au contraste des images IRM.

### 2.4. L'acquisition du signal et le k-space

\<p align="center">
&#x20; \<img src="docs/images/k-space.png" width="750" alt="Représentation du k-space et reconstruction IRM"/>
\</p>

Les gradients magnétiques modifient légèrement le champ magnétique selon la position des protons.

Ils permettent de coder spatialement le signal selon différentes directions :

- Gradient de sélection de coupe.
- Gradient de codage de phase.
- Gradient de codage de fréquence.

Les données acquises sont organisées dans une représentation mathématique appelée **k-space**.

Le k-space contient les fréquences spatiales nécessaires à la reconstruction de l'image.

- Son centre contient principalement les basses fréquences, qui contribuent au contraste global.
- Sa périphérie contient les hautes fréquences, qui contribuent aux détails fins et aux contours.

Une transformée de Fourier inverse (IFFT) permet ensuite de reconstruire l'image dans le domaine spatial.

---

## 3. Pourquoi étudier l'IRM bas champ ?

Les systèmes IRM ne fonctionnent pas tous avec la même intensité de champ magnétique.

On distingue notamment :

| Type d'IRM          |  Champ magnétique |
| ------------------- | ----------------: |
| Très bas champ      | Inférieur à 0,1 T |
| Bas champ           |       0,1 à 0,5 T |
| Champ intermédiaire |         0,5 à 1 T |
| Haut champ clinique |         1,5 à 3 T |
| Très haut champ     |       7 T et plus |

Ces catégories sont indicatives.

L'un des principaux défis de l'IRM bas champ est la diminution du signal disponible.

Lorsque le signal devient faible par rapport au bruit électronique et aux autres sources de bruit, le rapport signal/bruit (SNR) diminue.

Cela peut entraîner :

- Une dégradation de la qualité d'image.
- Une perte de détails anatomiques.
- Une difficulté à distinguer certaines structures.
- Un besoin d'augmenter le nombre d'acquisitions ou d'améliorer les méthodes de reconstruction.

**La problématique du projet : comment améliorer la qualité d'une image IRM bas champ malgré un signal faible et un bruit important ?**

## 4. Présentation du projet

`lowfield-mri-sim` est un simulateur pédagogique d'acquisition IRM bas champ développé en Python.

Il reproduit une partie du processus d'acquisition et de reconstruction afin d'étudier l'influence du bruit, du sous-échantillonnage et des méthodes de traitement sur la qualité de l'image.

Le projet utilise un fantôme de Shepp-Logan comme image de référence.

### Pipeline de simulation

\<p align="center">
&#x20; \<img src="docs/images/pipeline.png" width="850" alt="Pipeline de simulation IRM"/>
\</p>

Le pipeline comprend les étapes suivantes :

1. Génération du fantôme de Shepp-Logan.
2. Transformation de Fourier 2D pour obtenir le k-space.
3. Ajout d'un bruit gaussien complexe dans le domaine fréquentiel.
4. Sous-échantillonnage optionnel des lignes du k-space.
5. Reconstruction par transformée de Fourier inverse.
6. Moyennage de plusieurs acquisitions.
7. Débruitage par variation totale (Total Variation).
8. Évaluation de la qualité de reconstruction.

### 4.1. Simulation du bruit

Un bruit gaussien complexe est ajouté directement dans le k-space.

Cette approche permet de simuler une acquisition dégradée par un bruit de mesure.

Le paramètre SNR contrôle le niveau de bruit appliqué à une acquisition individuelle.

### 4.2. Moyennage des acquisitions (NEX)

Le NEX (*Number of Excitations*) correspond au nombre d'acquisitions répétées et moyennées.

En supposant un bruit indépendant et de même variance entre les acquisitions, le rapport signal/bruit augmente proportionnellement à la racine carrée du nombre d'acquisitions :

**SNR final = SNR initial × √NEX**

Le gain théorique en décibels est :

**Gain = 10 × log10(NEX)**

Pour NEX = 8, le gain théorique est d'environ 9 dB.

Cette amélioration a cependant un coût : le temps d'acquisition augmente.

### 4.3. Débruitage par variation totale (TV)

La variation totale est une méthode de régularisation utilisée en traitement d'image.

Elle vise à réduire les fluctuations liées au bruit tout en préservant les transitions importantes et les contours.

Cette méthode permet notamment d'améliorer la structure visuelle de l'image reconstruite.

### 4.4. Sous-échantillonnage du k-space

Le sous-échantillonnage consiste à acquérir seulement une partie des données du k-space.

Cela permet de réduire le nombre de mesures nécessaires et potentiellement le temps d'acquisition.

Cependant, une acquisition incomplète entraîne une perte d'information et peut provoquer des artefacts de repliement (*aliasing*).

Le moyennage réduit le bruit aléatoire, mais ne permet pas de retrouver les informations qui n'ont jamais été acquises.

---

## 5. Résultats expérimentaux

Les expériences suivantes utilisent un SNR initial de 3 et un k-space complet, sauf indication contraire.

### Comparaison des reconstructions

| Méthode                   | PSNR (dB) | SSIM |
| ------------------------- | --------: | ---: |
| Bas champ – 1 acquisition |      21,4 | 0,21 |
| Moyennage NEX = 8         |      30,4 | 0,41 |
| NEX = 8 + débruitage TV   |      30,5 | 0,53 |

### Interprétation

Le moyennage de huit acquisitions apporte un gain d'environ 9 dB, conformément à la relation théorique du SNR.

Le débruitage par variation totale améliore principalement la similarité structurelle de l'image, avec une progression du SSIM de 0,41 à 0,53.

### Impact du sous-échantillonnage

Avec un facteur d'accélération de 2, seules certaines lignes du k-space sont acquises.

Des artefacts de repliement apparaissent et limitent la qualité de reconstruction.

Même avec le moyennage, les informations manquantes ne peuvent pas être récupérées par une simple réduction du bruit.

---

## 6. Métriques d'évaluation

Deux métriques sont utilisées pour comparer les images reconstruites à l'image de référence.

**PSNR – Peak Signal-to-Noise Ratio**

Mesure la qualité de reconstruction à partir de l'erreur quadratique moyenne entre deux images.

Une valeur élevée indique généralement une meilleure reconstruction en termes d'erreur pixel à pixel.

**SSIM – Structural Similarity Index**

Mesure la similarité structurelle entre deux images en prenant notamment en compte la luminance, le contraste et la structure.

Une valeur proche de 1 indique une forte similarité structurelle.

---

## 7. Interface web interactive

Une interface développée avec Streamlit permet d'explorer les différents paramètres de simulation.

Elle permet notamment de :

- Modifier le SNR.
- Régler le facteur de sous-échantillonnage.
- Choisir le nombre d'acquisitions NEX.
- Activer et régler le débruitage TV.
- Visualiser le k-space.
- Comparer les images reconstruites.
- Observer les métriques PSNR et SSIM.
- Comparer le temps d'acquisition relatif.

### Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

Ou avec Docker :

```bash
docker build -t lowfield-mri-sim .
docker run -p 8501:8501 lowfield-mri-sim
```

Ouvrir ensuite :

`http://localhost:8501`

---

## 8. Installation et utilisation

### Installation

```bash
git clone https://github.com/ahmvdd/lowfield-mri-sim.git

cd lowfield-mri-sim

pip install -r requirements.txt
```

### Exécution

Simulation avec les paramètres par défaut :

```bash
python lowfield_mri.py
```

Augmenter le bruit et le nombre d'acquisitions :

```bash
python lowfield_mri.py --snr 2 --nex 16
```

Activer le sous-échantillonnage :

```bash
python lowfield_mri.py --accel 2 --out result_accel2.png
```

### Paramètres disponibles

| Paramètre | Description                        | Défaut |
| --------- | ---------------------------------- | -----: |
| `--snr`   | SNR d'une acquisition individuelle |      3 |
| `--nex`   | Nombre d'acquisitions moyennées    |      8 |
| `--accel` | Facteur de sous-échantillonnage    |      1 |
| `--tv`    | Intensité du débruitage TV         |    0.1 |
| `--size`  | Dimensions de l'image              |    256 |

---

## 9. Tests et validation

Le projet comprend des tests automatisés avec Pytest.

Ils vérifient notamment :

- La cohérence de l'aller-retour FFT / IFFT.
- La concentration de l'énergie dans le centre du k-space.
- La calibration du SNR.
- Le gain théorique apporté par le moyennage NEX.
- Le bon fonctionnement du pipeline de reconstruction.

Une intégration continue GitHub Actions permet de lancer automatiquement :

- Le linting avec Ruff.
- Les tests unitaires.
- Le smoke test du script.
- La construction de l'image Docker.

---

## 10. Limites et perspectives d'évolution

Cette simulation est volontairement simplifiée et ne représente pas l'intégralité de la physique d'une véritable machine IRM.

Les principales limites sont :

- Une seule antenne de réception.
- Absence de cartes de sensibilité des antennes.
- Bruit gaussien blanc complexe uniquement.
- Absence de simulation explicite des relaxations T1 et T2.
- Absence d'inhomogénéités du champ magnétique B0.
- Pas de simulation complète des gradients et des séquences RF.
- Reconstruction par zero-filling en cas de sous-échantillonnage.

### Évolutions envisagées

Plusieurs améliorations pourraient être explorées :

1. Implémenter une reconstruction par Compressed Sensing.
2. Introduire des modèles de reconstruction par Deep Learning.
3. Simuler plusieurs antennes et leurs cartes de sensibilité.
4. Ajouter des modèles de bruit plus réalistes.
5. Intégrer les effets de relaxation T1 et T2.
6. Étudier l'influence de différents champs magnétiques sur le SNR.
7. Comparer différentes stratégies d'acquisition et de reconstruction.

---

## 11. Technologies utilisées

- **Python 3.12** – Langage principal.
- **NumPy** – Calcul numérique et transformations de Fourier.
- **SciPy** – Traitement scientifique et débruitage.
- **scikit-image** – Fantômes et métriques d'image.
- **Streamlit** – Interface interactive.
- **Pytest** – Tests automatisés.
- **Ruff** – Qualité et analyse du code.
- **Docker** – Conteneurisation.
- **GitHub Actions** – Intégration continue.

---


## Licence

Ce projet est distribué sous licence MIT.

---

\<p align="center">
&#x20; \<strong>lowfield-mri-sim\</strong>
&#x20; \<br/>
&#x20; Exploring MRI physics, signal processing and image reconstruction.
\</p>
