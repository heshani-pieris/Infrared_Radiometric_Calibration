#open a FITS cube and return the primary hdu as an array of 2D image arrays 
#the primary hdu is transposed to convert the filters to a vertical orientation
#arguments: dirname (string), filename (string)
#dirname: path to directory containing FITS file
#filename: name of FITS file (including .fits extension)
#returns: 3D array of 2D image arrays (shape: [num_images, height, width])

#%%
import os
from astropy.io import fits
import numpy as np

#%%
def open_FITS(dirname, filename):
    
    fits_path = os.path.join(dirname, filename)

    hdul = fits.open(fits_path)

    #print(hdul.info())
    
    #contains primary image data and metadata
    #this set of new files has no hsk (only index is 0)
    primary_hdu = hdul[0].data.transpose(0, 2, 1)
    print(primary_hdu.shape)
    
    # Convert to int32 to prevent unsigned underflow issues
    primary_hdu = primary_hdu.astype(np.int32)

    return(primary_hdu)

# %%
