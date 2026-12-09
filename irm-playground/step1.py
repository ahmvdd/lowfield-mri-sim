import numpy as np
import matplotlib.pyplot as plt
from skimage.data import shepp_logan_phantom
from skimage.transform import resize

image = resize(shepp_logan_phantom(), (256, 256))
kspace = np.fft.fftshift(np.fft.fft2(image))

# On garde SEULEMENT le centre : on part d'un k-space vide, on recopie le carré central
k3 = np.zeros_like(kspace)
cx, cy = 128, 128
k3[cx-15:cx+15, cy-15:cy+15] = kspace[cx-15:cx+15, cy-15:cy+15]

reco = np.abs(np.fft.ifft2(np.fft.ifftshift(k3)))

fig, ax = plt.subplots(1, 2, figsize=(9, 4))
ax[0].imshow(image, cmap='gray'); ax[0].set_title("Original")
ax[1].imshow(reco, cmap='gray');  ax[1].set_title("Seulement le centre")
for a in ax: a.axis('off')
plt.tight_layout(); plt.show()