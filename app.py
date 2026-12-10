"""
Interface web interactive : IRM bas champ simulée.

Lancer :  streamlit run app.py
"""

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from skimage.restoration import denoise_tv_chambolle

from lowfield_mri import (
    acquire,
    image_to_kspace,
    kspace_to_image,
    make_phantom,
    metrics,
    undersampling_mask,
)

st.set_page_config(page_title="IRM bas champ simulée", layout="wide")
st.title("IRM bas champ simulée : du k-space à l'image")
st.caption(
    "En bas champ, le signal des protons est faible alors que le bruit électronique reste le même : "
    "le SNR chute. Joue avec les curseurs pour voir l'effet sur l'image et les deux façons de récupérer de la qualité."
)

# Paramètres --------------------------------------------------------------
with st.sidebar:
    st.header("Acquisition")
    snr = st.slider("SNR d'une acquisition", 0.5, 20.0, 3.0, 0.5,
                    help="Plus il est bas, plus le champ est faible et l'image bruitée.")
    accel = st.select_slider("Sous-échantillonnage", options=[1, 2, 3, 4], value=1,
                             help="1 = k-space complet. 2 = deux fois moins de lignes acquises, donc un examen 2x plus rapide.")
    st.header("Récupération")
    nex = st.slider("Nombre d'acquisitions moyennées (NEX)", 1, 32, 8,
                    help="Le bruit baisse en 1/√NEX, mais l'examen dure NEX fois plus longtemps.")
    tv = st.slider("Poids du débruitage TV", 0.0, 0.5, 0.1, 0.02,
                   help="Plus il est fort, plus l'image est lissée, et les petits détails avec.")
    size = st.select_slider("Taille de l'image", options=[128, 256], value=256)
    seed = st.number_input("Graine aléatoire", 0, 9999, 0)


@st.cache_data
def simulate(snr, accel, nex, tv, size, seed):
    rng = np.random.default_rng(seed)
    truth = make_phantom(size)
    k_true = image_to_kspace(truth)
    img_mean = truth[truth > 0.05].mean()
    mask = undersampling_mask(size, accel, rng)

    k_single = acquire(k_true, snr, mask, img_mean, rng)
    img_single = kspace_to_image(k_single)
    k_avg = np.mean([acquire(k_true, snr, mask, img_mean, rng) for _ in range(nex)], axis=0)
    img_avg = kspace_to_image(k_avg)
    img_tv = denoise_tv_chambolle(img_avg, weight=tv) if tv > 0 else img_avg
    return truth, k_single, img_single, img_avg, img_tv, int(mask.sum())


truth, k_single, img_single, img_avg, img_tv, n_lines = simulate(snr, accel, nex, tv, size, seed)


def show(ax, img, title):
    ax.imshow(np.clip(img, 0, 1), cmap="gray")
    ax.set_title(title, fontsize=10)
    ax.axis("off")


# Ligne 1 : ce que mesure la machine ---------------------------------------
c1, c2 = st.columns(2)
with c1:
    st.subheader("k-space mesuré")
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.imshow(np.log1p(np.abs(k_single)), cmap="gray")
    ax.axis("off")
    st.pyplot(fig)
    st.caption(f"{n_lines}/{size} lignes acquises. Centre = contraste, bords = détails fins.")
with c2:
    st.subheader("Vérité terrain")
    fig, ax = plt.subplots(figsize=(4, 4))
    show(ax, truth, "Fantôme Shepp-Logan")
    st.pyplot(fig)
    st.caption("L'image qu'on cherche à retrouver.")

# Ligne 2 : reconstructions -----------------------------------------------
st.subheader("Reconstructions")
cols = st.columns(3)
recos = [
    ("Bas champ, 1 acquisition", img_single),
    (f"Moyenne de {nex} acquisitions", img_avg),
    (f"NEX = {nex} + débruitage TV", img_tv),
]
for col, (name, img) in zip(cols, recos, strict=True):
    psnr, ssim = metrics(truth, img)
    with col:
        fig, ax = plt.subplots(figsize=(4, 4))
        show(ax, img, name)
        st.pyplot(fig)
        m1, m2 = st.columns(2)
        m1.metric("PSNR", f"{psnr:.1f} dB")
        m2.metric("SSIM", f"{ssim:.2f}")

st.info(
    f"Temps d'examen relatif : **{nex / accel:.1f}×** une acquisition complète. "
    "Moyenner améliore l'image mais allonge l'examen ; sous-échantillonner l'accélère mais crée des artefacts "
    "que le moyennage ne corrige pas (l'information jamais mesurée ne se récupère pas)."
)
