# lowfield-mri-sim

[![CI](https://github.com/ahmvdd/lowfield-mri-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmvdd/lowfield-mri-sim/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**Simulation d'une IRM bas champ en Python : du k-space à l'image, et comment récupérer une image exploitable quand le signal est faible.**

Une IRM bas champ est plus légère et beaucoup moins chère qu'une IRM classique, mais son signal est bien plus faible alors que le bruit électronique reste le même : l'image est noyée dans le bruit. Ce projet reproduit ce problème sur une image de test et mesure ce que rapportent deux leviers classiques, le moyennage et le débruitage.

<p align="center">
  <img width="800" alt="Interface web : curseurs SNR, NEX et sous-échantillonnage à gauche, k-space et reconstructions avec PSNR/SSIM à droite" src="https://github.com/user-attachments/assets/08f34a2c-30e1-4959-9b27-919fca9f2832" />
  <br/>
  <em>L'interface web : on règle le SNR, le moyennage et le sous-échantillonnage, et on voit l'effet en direct.</em>
</p>

## Comment fonctionne une IRM ?

Une IRM ne prend pas de photo : elle **écoute** les atomes d'hydrogène du corps (contenus dans l'eau et les graisses), puis reconstruit une image à partir de ce qu'elle a entendu.

```mermaid
flowchart LR
    A["🧲 Aimant B0<br/>aligne les protons"] --> B["📡 Impulsion radio<br/>bascule les protons"]
    B --> C["🔁 Retour à l'équilibre<br/>les protons émettent un signal"]
    C --> D["📍 Gradients<br/>chaque position a sa propre fréquence"]
    D --> E["🗂️ k-space<br/>le signal rangé par fréquence"]
    E --> F["🖼️ FFT inverse<br/>l'image"]
```

1. **L'aimant aligne.** Un champ magnétique puissant, noté B0, oriente les protons d'hydrogène. Ils se mettent à tourner sur eux-mêmes à une fréquence précise, la fréquence de Larmor, proportionnelle au champ : environ 64 MHz à 1,5 tesla.
2. **Une onde radio les bascule.** Une impulsion à cette fréquence exacte fait pencher les protons.
3. **Ils renvoient un signal.** En revenant à l'équilibre, ils émettent une faible onde radio, captée par une antenne. Chaque tissu revient à son rythme (temps de relaxation T1 et T2) : c'est ce qui crée le contraste entre graisse, muscle, liquide ou tumeur.
4. **Les gradients localisent.** De petits champs magnétiques supplémentaires font varier le champ selon la position. Chaque point du corps émet alors à une fréquence et une phase légèrement différentes : la position est encodée dans le signal.
5. **Le k-space range, la FFT reconstruit.** Le signal mesuré remplit une matrice de fréquences spatiales, le k-space. Une transformée de Fourier inverse le convertit en image.

### Pourquoi le bas champ ?

Les IRM hospitalières utilisent 1,5 ou 3 teslas, grâce à des aimants supraconducteurs refroidis à l'hélium liquide. Elles pèsent plusieurs tonnes, coûtent des millions et demandent une salle blindée. Une IRM **bas champ** (quelques dizaines de millitesla) peut être légère, mobile et bien moins chère, ce qui ouvre l'IRM à des hôpitaux et des pays qui n'y ont pas accès aujourd'hui.

Le prix à payer : **le signal chute fortement avec le champ, alors que le bruit électronique reste le même.** Le rapport signal/bruit (SNR) s'effondre et l'image devient granuleuse. Tout l'enjeu est de récupérer une image exploitable malgré ce bruit, et c'est exactement ce que ce projet simule.

👉 Pour aller plus loin (fréquence de Larmor, encodage spatial, k-space, artefacts, métriques) : **[docs/physique.md](docs/physique.md)**.

## Démarrage rapide

```bash
git clone https://github.com/ahmvdd/lowfield-mri-sim.git && cd lowfield-mri-sim
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py          # interface web sur http://localhost:8501
python lowfield_mri.py        # ou version ligne de commande, génère result.png
```

## Ce que fait la simulation

1. **Fantôme Shepp-Logan** : image de référence standard en imagerie médicale.
2. **Passage dans le k-space** (FFT 2D) : une IRM ne mesure pas directement une image, elle mesure ses fréquences spatiales. Le centre du k-space porte le contraste global, les bords portent les contours fins.
3. **Simulation du bas champ** : ajout d'un bruit gaussien complexe dans le k-space, calibré pour obtenir un SNR donné dans l'image.
4. **Sous-échantillonnage optionnel** (`--accel`) : on n'acquiert qu'une partie des lignes de phase (centre complet + lignes aléatoires) pour accélérer l'examen.
5. **Reconstruction** par FFT inverse (zero-filling).
6. **Récupération de la qualité** :
   - **Moyennage de NEX acquisitions** : le bruit baisse en 1/√NEX, au prix d'un examen plus long.
   - **Débruitage par variation totale (TV)** : post-traitement qui lisse le bruit en gardant les contours.
7. **Métriques** : PSNR et SSIM par rapport à la vérité terrain.

## Résultats

Paramètres par défaut (SNR = 3, NEX = 8, graine 0), reproductibles avec les commandes indiquées.

**k-space complet** (`python lowfield_mri.py`)

| Reconstruction | PSNR (dB) | SSIM |
|---|---|---|
| Bas champ, 1 acquisition | 21.4 | 0.21 |
| Moyenne NEX = 8 | 30.4 | 0.41 |
| NEX = 8 + débruitage TV | 30.5 | 0.53 |

Le moyennage fait gagner environ 9 dB, conforme à la théorie (10·log10(8) ≈ 9 dB). Le débruitage TV améliore surtout la structure de l'image (SSIM +0.12).

![Résultats, k-space complet](result.png)

**k-space sous-échantillonné x2** (`python lowfield_mri.py --accel 2`)

| Reconstruction | PSNR (dB) | SSIM |
|---|---|---|
| Bas champ, 1 acquisition | 20.3 | 0.19 |
| Moyenne NEX = 8 | 22.1 | 0.29 |
| NEX = 8 + débruitage TV | 22.0 | 0.41 |

Ici, le moyennage ne gagne plus que 2 dB au lieu de 9 : les artefacts de repliement viennent de l'information **jamais mesurée**, et moyenner ne la fait pas réapparaître. C'est tout le compromis vitesse/qualité, et la raison d'être des reconstructions avancées (compressed sensing, deep learning).

![Résultats, sous-échantillonnage x2](result_accel2.png)

## Utilisation

### Interface web

Curseurs pour le SNR, le sous-échantillonnage, le nombre d'acquisitions et le débruitage, avec affichage en direct du k-space, des reconstructions, du PSNR/SSIM et du temps d'examen relatif.

```bash
streamlit run app.py
```

Ou avec Docker :

```bash
docker build -t lowfield-mri-sim .
docker run -p 8501:8501 lowfield-mri-sim
```

### Ligne de commande

```bash
python lowfield_mri.py --snr 2 --nex 16                 # bruit plus fort, plus de moyennage
python lowfield_mri.py --accel 2 --out result_accel2.png
```

| Option | Rôle | Défaut |
|---|---|---|
| `--snr` | SNR d'une acquisition unique | 3 |
| `--nex` | nombre d'acquisitions moyennées | 8 |
| `--accel` | facteur de sous-échantillonnage (1 = complet) | 1 |
| `--tv` | poids du débruitage TV | 0.1 |
| `--size` | taille de l'image | 256 |
| `--seed` | graine aléatoire | 0 |
| `--out` | fichier de sortie | result.png |

## Développement

**Dev container (recommandé).** Ouvre le repo dans VS Code puis « Reopen in Container », ou lance un GitHub Codespace : Python 3.12, les dépendances et les extensions sont installés automatiquement.

**En local :**

```bash
make install   # dépendances + outils de dev
make test      # tests pytest
make lint      # ruff
make app       # interface web
make docker    # build + run de l'image
```

Chaque push lance la CI GitHub Actions : lint, tests, smoke test du script et build Docker.

Les tests vérifient des **propriétés physiques**, pas seulement que le code tourne : aller-retour FFT sans perte, énergie concentrée au centre du k-space, calibration du SNR, gain de moyennage conforme à la théorie.

## Structure

```
lowfield_mri.py   cœur de la simulation (fonctions pures) + CLI
app.py            interface Streamlit
tests/            tests pytest
docs/             notions physiques et architecture
```

Plus de détails : [les notions physiques](docs/physique.md) (k-space, SNR, leviers, métriques) et [l'architecture](docs/architecture.md) (pipeline, choix techniques, pistes d'évolution).

## Limites et prochaines étapes

Le modèle est volontairement simplifié :

- une seule antenne, sans carte de sensibilité ni imagerie parallèle ;
- bruit gaussien blanc uniquement, sans interférences électromagnétiques externes, pourtant un vrai sujet en bas champ sans cage de Faraday ;
- pas d'inhomogénéité du champ B0 ni de relaxation T1/T2 ;
- reconstruction par zero-filling : une approche compressed sensing ou deep learning ferait mieux sur les données sous-échantillonnées.

Ce sont les prochaines étapes naturelles du projet.

## Licence

MIT
