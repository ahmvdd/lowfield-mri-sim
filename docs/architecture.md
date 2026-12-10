# Architecture du projet

```
lowfield-mri-sim/
├── lowfield_mri.py          # Cœur : simulation + CLI (fonctions pures, testables)
├── app.py                   # Interface Streamlit, réutilise les fonctions du cœur
├── tests/                   # Tests pytest des propriétés physiques et numériques
├── docs/                    # Notions physiques et choix d'architecture
├── .devcontainer/           # Environnement de dev reproductible (VS Code / Codespaces)
├── .github/workflows/ci.yml # CI : lint, tests, smoke test, build Docker
├── Dockerfile               # Image de l'app web
├── Makefile                 # Raccourcis : make test, make app, make docker…
├── pyproject.toml           # Config pytest et ruff
├── requirements.txt         # Dépendances d'exécution
└── requirements-dev.txt     # Dépendances de dev (tests, lint)
```

## Pipeline

```
fantôme ──FFT──▶ k-space ──bruit + masque──▶ k-space mesuré ──FFT inverse──▶ image
                                                   │
                                     moyennage NEX ┘──▶ débruitage TV ──▶ métriques
```

## Choix techniques

- **Fonctions pures dans `lowfield_mri.py`** : chaque étape (k-space, bruit, masque, reconstruction) est une fonction sans effet de bord. C'est ce qui permet de les tester isolément et de les réutiliser dans l'app.
- **Générateur aléatoire injecté** (`rng`) : les résultats sont reproductibles avec une graine, ce qui est indispensable pour des tests fiables et pour comparer deux réglages.
- **Tests sur des propriétés physiques**, pas seulement sur « ça tourne » : aller-retour FFT sans perte, calibration du SNR, gain de moyennage conforme à la théorie, centre du k-space toujours acquis.
- **Streamlit** pour l'interface : une UI interactive en Python pur, sans front séparé, adaptée à un outil de démonstration ou un outil interne.
- **Dev container + CI + Docker** : n'importe qui peut lancer le projet dans le même environnement, et chaque push est vérifié automatiquement.

## Pistes d'évolution

- Reconstruction par compressed sensing ou par réseau de neurones sur données sous-échantillonnées.
- Plusieurs antennes avec cartes de sensibilité (imagerie parallèle).
- Bruit structuré : interférences électromagnétiques externes, inhomogénéités de B0.
- Lecture/écriture au format DICOM.
