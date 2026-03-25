import numpy as np
from astropy.io import fits
import os 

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


fits1 = open_FITS('../fits_products', 'Cold_CIRIS_Cal_Transfer.fits')
fits2 = open_FITS('../fits_products', 'Cold_CIRIS_Cal_Transfer480.fits')

arr1 = fits1[0][:, 0:77]
arr2 = fits2[0][:, 0:77]

if np.array_equal(arr1, arr2):
    print("The files are identical.")
else:
    print("The files differ in shape or content.")

print(f"File 1 Shape: {arr1.shape}")
print(f"File 2 Shape: {arr2.shape}")

if arr1.shape != arr2.shape:
    print("❌ Shape Mismatch! You cannot compare these arrays directly.")

# This creates a boolean mask where True means the values are different
differences = (arr1 != arr2)

# Get the indices (coordinates) of those differences
rows, cols = np.where(differences)

print(f"Found {len(rows)} differing elements.")

# Print the first 5 differences as examples
for i in range(min(5, len(rows))):
    r, c = rows[i], cols[i]
    print(f"At Row {r}, Col {c}: File1={arr1[r, c]}, File2={arr2[r, c]}")