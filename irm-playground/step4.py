import numpy as np
import matplotlib.pyplot as plt
from skimage.data import shepp_logan_phantom
from skimage.transform import resize

image = resize(shepp_logan_phantom(), (256, 256))
kspace = np.fft.fftshift(np.fft.fft2(image))

def reconstruire_avec_bruit(kspace, niveau):
    # niveau = force du bruit. 0 = champ fort (parfait). Grand = bas champ (dégradé).
    bruit = niveau * (np.random.randn(*kspace.shape) + 1j*np.random.randn(*kspace.shape))
    k_bruite = kspace + bruit * np.abs(kspace).mean()
    return np.abs(np.fft.ifft2(np.fft.ifftshift(k_bruite)))

niveaux = [0, 0.5, 2, 5]   # du champ fort au champ très faible
fig, ax = plt.subplots(1, 4, figsize=(15, 4))
for i, n in enumerate(niveaux):
    ax[i].imshow(reconstruire_avec_bruit(kspace, n), cmap='gray')
    ax[i].set_title(f"bruit = {n}")
    ax[i].axis('off')
plt.tight_layout(); plt.show()