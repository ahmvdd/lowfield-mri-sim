# lowfield-mri-sim

<img width="1376" height="1000" alt="image" src="https://github.com/user-attachments/assets/08f34a2c-30e1-4959-9b27-919fca9f2832" />

# lowfield-mri-sim

[![CI](https://github.com/ahmvdd/lowfield-mri-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmvdd/lowfield-mri-sim/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Simulation simple d'une acquisition IRM **bas champ** : du k-space à l'image.

En bas champ, le signal RMN est beaucoup plus faible alors que le bruit électronique reste le même, donc l'image est noyée dans le bruit. Ce projet reproduit ce problème sur une image de test, puis compare deux façons de récupérer de la qualité d'image.

![Résultat](result.png)

## Ce que fait le script

1. **Fantôme Shepp-Logan** : image de référence standard en imagerie médicale.
2. **Passage dans le k-space** (FFT 2D) : une IRM ne mesure pas directement une image, elle mesure ses fréquences spatiales. Le centre du k-space porte le contraste global, les bords portent les contours fins.
3. **Simulation du bas champ** : ajout d'un bruit gaussien complexe dans le k-space, calibré pour obtenir un SNR donné dans l'image.
4. **Option sous-échantillonnage** (`--accel`) : on n'acquiert qu'une partie des lignes de phase (centre complet + lignes aléatoires) pour accélérer l'examen.
5. **Reconstruction** par FFT inverse (zero-filling).
6. **Récupération de la qualité** :
   - **Moyennage de NEX acquisitions** : le bruit baisse en 1/√NEX, au prix d'un examen plus long.
   - **Débruitage par variation totale (TV)** : post-traitement qui lisse le bruit en gardant les contours.
7. **Métriques** : PSNR et SSIM par rapport à la vérité terrain.

## Résultats (SNR = 3, k-space complet)

| Reconstruction | PSNR (dB) | SSIM |
|---|---|---|
| Bas champ, 1 acquisition | 21.4 | 0.21 |
| Moyenne NEX = 8 | 30.4 | 0.41 |
| NEX = 8 + débruitage TV | 30.5 | 0.53 |

Le moyennage fait gagner environ 9 dB, ce qui colle à la théorie (10·log10(8) ≈ 9 dB). Le débruitage TV améliore surtout la structure de l'image (SSIM +0.12).

Avec `--accel 2` (deux fois moins de lignes acquises), des artefacts de repliement apparaissent et le PSNR plafonne autour de 22 dB, même avec le moyennage : le moyennage réduit le bruit, mais il ne récupère pas l'information qui n'a jamais été mesurée. C'est le compromis vitesse/qualité.

![Sous-échantillonnage x2](result_accel2.png)

## Interface web interactive

Une app Streamlit permet de régler le SNR, le sous-échantillonnage, le nombre d'acquisitions et le débruitage avec des curseurs, et de voir en direct l'image, le k-space, le PSNR/SSIM et le temps d'examen relatif.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Ou avec Docker :

```bash
docker build -t lowfield-mri-sim .
docker run -p 8501:8501 lowfield-mri-sim
```

Puis ouvrir http://localhost:8501.

## Lancer en ligne de commande

```bash
pip install -r requirements.txt
python lowfield_mri.py                                  # paramètres par défaut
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

## Développement

**Option 1 : dev container (recommandé).** Ouvre le repo dans VS Code, puis « Reopen in Container » (ou lance un GitHub Codespace). Python 3.12, les dépendances et les extensions sont installés automatiquement.

**Option 2 : en local.**

```bash
python3 -m venv .venv && source .venv/bin/activate
make install   # dépendances + outils de dev
make test      # tests pytest
make lint      # ruff
make app       # interface web
make docker    # build + run de l'image
```

Chaque push sur la branche principale lance la CI GitHub Actions : lint, tests, smoke test du script et build Docker.

Les tests vérifient des propriétés physiques, pas seulement que le code tourne : aller-retour FFT sans perte, énergie concentrée au centre du k-space, calibration du SNR, gain de moyennage conforme à la théorie (≈ 10·log10(NEX) dB).

## Documentation

- [Les notions physiques](docs/physique.md) : k-space, SNR, leviers de qualité, métriques.
- [L'architecture](docs/architecture.md) : structure du code, pipeline, choix techniques, pistes d'évolution.

## Limites (volontairement simplifiées)

- Une seule antenne, pas de carte de sensibilité ni d'imagerie parallèle.
- Bruit gaussien blanc uniquement : pas d'interférences électromagnétiques externes, pourtant un vrai sujet en bas champ sans cage de Faraday.
- Pas d'inhomogénéité du champ B0 ni de relaxation T1/T2.
- Reconstruction par zero-filling : une reconstruction de type compressed sensing ou deep learning ferait mieux sur les données sous-échantillonnées.

Ce sont les prochaines étapes naturelles du projet.
