"""Tests des propriétés physiques et numériques de la simulation."""

import numpy as np
import pytest

from lowfield_mri import (
    acquire,
    image_to_kspace,
    kspace_to_image,
    make_phantom,
    metrics,
    undersampling_mask,
)

SIZE = 128


@pytest.fixture
def phantom():
    return make_phantom(SIZE)


@pytest.fixture
def rng():
    return np.random.default_rng(42)


def test_phantom_normalise(phantom):
    assert phantom.shape == (SIZE, SIZE)
    assert phantom.min() >= 0
    assert phantom.max() == pytest.approx(1.0)


def test_aller_retour_kspace_sans_perte(phantom):
    """FFT puis FFT inverse doit redonner l'image d'origine."""
    reco = kspace_to_image(image_to_kspace(phantom))
    np.testing.assert_allclose(reco, phantom, atol=1e-10)


def test_energie_concentree_au_centre_du_kspace(phantom):
    """Les basses fréquences (centre) portent l'essentiel de l'énergie."""
    k = np.abs(image_to_kspace(phantom)) ** 2
    c, r = SIZE // 2, SIZE // 4  # carré central = 1/4 de la surface du k-space
    centre = k[c - r:c + r, c - r:c + r].sum()
    assert centre / k.sum() > 0.9


def test_masque_complet_sans_acceleration(rng):
    mask = undersampling_mask(SIZE, accel=1, rng=rng)
    assert mask.all()


@pytest.mark.parametrize("accel", [2, 3, 4])
def test_masque_sous_echantillonne_garde_le_centre(rng, accel):
    mask = undersampling_mask(SIZE, accel=accel, rng=rng).ravel()
    assert mask.sum() == SIZE // accel
    assert mask[SIZE // 2 - 2:SIZE // 2 + 2].all()


def test_snr_calibre(phantom, rng):
    """Le bruit ajouté dans l'image correspond au SNR demandé (à 10 % près)."""
    snr = 4.0
    img_mean = phantom[phantom > 0.05].mean()
    k = image_to_kspace(phantom)
    full = np.ones((SIZE, 1), dtype=bool)
    noisy = acquire(k, snr, full, img_mean, rng)
    bruit = np.fft.ifft2(np.fft.ifftshift(noisy)) - phantom
    snr_mesure = img_mean / np.real(bruit).std() / np.sqrt(2)
    assert snr_mesure == pytest.approx(snr, rel=0.1)


def test_moyennage_gain_theorique(phantom, rng):
    """Moyenner NEX acquisitions fait gagner ~10*log10(NEX) dB de PSNR."""
    nex, snr = 8, 3.0
    img_mean = phantom[phantom > 0.05].mean()
    k = image_to_kspace(phantom)
    full = np.ones((SIZE, 1), dtype=bool)
    single = kspace_to_image(acquire(k, snr, full, img_mean, rng))
    avg = kspace_to_image(np.mean([acquire(k, snr, full, img_mean, rng) for _ in range(nex)], axis=0))
    gain = metrics(phantom, avg)[0] - metrics(phantom, single)[0]
    assert gain == pytest.approx(10 * np.log10(nex), abs=1.5)
