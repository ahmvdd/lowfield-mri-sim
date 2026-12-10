"""
Simulation d'une acquisition IRM bas champ : k-space -> image.

Pipeline :
  1. Fantôme Shepp-Logan (image "vérité terrain")
  2. Passage dans le k-space (FFT 2D) = ce que l'IRM mesure réellement
  3. Simulation du bas champ : bruit complexe fort (SNR faible)
     + sous-échantillonnage optionnel des lignes de phase
  4. Reconstruction par FFT inverse (zero-filling)
  5. Deux leviers pour récupérer la qualité :
       - moyennage de NEX acquisitions (le bruit baisse en 1/sqrt(NEX))
       - débruitage par variation totale (TV) en post-traitement
  6. Comparaison visuelle + métriques (PSNR, SSIM)

Usage :
  python lowfield_mri.py
  python lowfield_mri.py --snr 2 --nex 16
  python lowfield_mri.py --accel 2 --out result_accel2.png
"""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from skimage.data import shepp_logan_phantom
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
from skimage.restoration import denoise_tv_chambolle
from skimage.transform import resize

# 1. Image et k-space --------------------------------------------------------

def make_phantom(size: int) -> np.ndarray:
    """Fantôme Shepp-Logan normalisé entre 0 et 1."""
    img = resize(shepp_logan_phantom(), (size, size), anti_aliasing=True)
    return img / img.max()


def image_to_kspace(img: np.ndarray) -> np.ndarray:
    """FFT 2D centrée : basses fréquences (contraste) au centre,
    hautes fréquences (contours, détails) sur les bords."""
    return np.fft.fftshift(np.fft.fft2(img))


def kspace_to_image(kspace: np.ndarray) -> np.ndarray:
    """FFT inverse 2D -> image de magnitude (ce que voit le radiologue)."""
    return np.abs(np.fft.ifft2(np.fft.ifftshift(kspace)))


# 2. Simulation du bas champ -------------------------------------------------

def add_lowfield_noise(kspace: np.ndarray, snr: float, img_mean: float, rng) -> np.ndarray:
    """Ajoute un bruit gaussien complexe dans le k-space.

    En bas champ, le signal RMN est beaucoup plus faible alors que le bruit
    électronique reste le même : le SNR chute. On calibre sigma pour que,
    dans l'image reconstruite, moyenne(signal) / écart-type(bruit) ~= snr.
    Une FFT non normalisée multiplie l'écart-type du bruit par sqrt(N).
    """
    n = kspace.size
    sigma_img = img_mean / snr
    sigma_k = sigma_img * np.sqrt(n) / np.sqrt(2)  # réparti sur réel + imaginaire
    noise = rng.normal(0, sigma_k, kspace.shape) + 1j * rng.normal(0, sigma_k, kspace.shape)
    return kspace + noise


def undersampling_mask(size: int, accel: int, rng, center_fraction: float = 0.08) -> np.ndarray:
    """Masque de lignes de phase : centre complet + lignes aléatoires.
    accel = 2 -> on n'acquiert qu'environ la moitié des lignes."""
    mask = np.zeros(size, dtype=bool)
    if accel <= 1:
        mask[:] = True
        return mask[:, None]
    n_center = int(size * center_fraction)
    c0 = size // 2 - n_center // 2
    mask[c0:c0 + n_center] = True
    n_target = size // accel
    remaining = np.flatnonzero(~mask)
    n_extra = max(0, n_target - n_center)
    mask[rng.choice(remaining, n_extra, replace=False)] = True
    return mask[:, None]


def acquire(kspace_true, snr, mask, img_mean, rng):
    """Une acquisition bas champ : bruit + sous-échantillonnage."""
    return add_lowfield_noise(kspace_true, snr, img_mean, rng) * mask


# 3. Métriques ---------------------------------------------------------------

def metrics(ref, img):
    img = np.clip(img, 0, 1)
    return (peak_signal_noise_ratio(ref, img, data_range=1.0),
            structural_similarity(ref, img, data_range=1.0))


# 4. Main --------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Simulation IRM bas champ")
    p.add_argument("--snr", type=float, default=3.0, help="SNR d'une acquisition unique")
    p.add_argument("--nex", type=int, default=8, help="nombre d'acquisitions moyennées")
    p.add_argument("--accel", type=int, default=1, help="facteur de sous-échantillonnage")
    p.add_argument("--tv", type=float, default=0.1, help="poids du débruitage TV")
    p.add_argument("--size", type=int, default=256, help="taille de l'image")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="result.png")
    a = p.parse_args()

    rng = np.random.default_rng(a.seed)
    truth = make_phantom(a.size)
    k_true = image_to_kspace(truth)
    img_mean = truth[truth > 0.05].mean()
    mask = undersampling_mask(a.size, a.accel, rng)

    # Une seule acquisition bas champ
    k_single = acquire(k_true, a.snr, mask, img_mean, rng)
    img_single = kspace_to_image(k_single)

    # Moyenne de NEX acquisitions (le bruit baisse en 1/sqrt(NEX))
    k_avg = np.mean([acquire(k_true, a.snr, mask, img_mean, rng) for _ in range(a.nex)], axis=0)
    img_avg = kspace_to_image(k_avg)

    # Débruitage TV en post-traitement
    img_tv = denoise_tv_chambolle(img_avg, weight=a.tv)

    results = {
        "Vérité terrain": truth,
        "Bas champ, 1 acquisition": img_single,
        f"Moyenne NEX = {a.nex}": img_avg,
        f"NEX = {a.nex} + débruitage TV": img_tv,
    }

    print(f"SNR={a.snr}  NEX={a.nex}  accel={a.accel}  lignes acquises={mask.sum()}/{a.size}")
    print(f"{'Reconstruction':<32}{'PSNR (dB)':>10}{'SSIM':>8}")
    for name, img in list(results.items())[1:]:
        ps, ss = metrics(truth, img)
        print(f"{name:<32}{ps:>10.1f}{ss:>8.2f}")

    fig, axes = plt.subplots(1, 5, figsize=(20, 4.5))
    axes[0].imshow(np.log1p(np.abs(k_single)), cmap="gray")
    axes[0].set_title("k-space mesuré (log)")
    for ax, (name, img) in zip(axes[1:], results.items(), strict=True):
        ax.imshow(np.clip(img, 0, 1), cmap="gray")
        title = name
        if name != "Vérité terrain":
            ps, ss = metrics(truth, img)
            title += f"\nPSNR {ps:.1f} dB | SSIM {ss:.2f}"
        ax.set_title(title)
    for ax in axes:
        ax.axis("off")
    fig.suptitle(f"IRM bas champ simulée (SNR={a.snr}, NEX={a.nex}, accel={a.accel})")
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    fig.savefig(a.out, dpi=120)
    print(f"Figure enregistrée : {a.out}")


if __name__ == "__main__":
    main()
