import os
from astropy.io import fits
import numpy as np

#%%
def open_FITS_lc(dirname, filename):

    fits_path = os.path.join(dirname, filename)

    with fits.open(fits_path) as hdul:
        names = [h.name for h in hdul[1:]]                     # 'IMG000' ... 'IMG039'
        cube = np.stack([h.data for h in hdul[1:]], axis=0)   # (40, 480, 640)

    primary_hdu = cube.transpose(0, 2, 1).astype(np.int32)    # (40, 640, 480)
    print(primary_hdu.shape)

    return primary_hdu, names

#