from astropy.io import fits
from sort_cal_science_imgs import sort_images
from slice_bands import slice_bands
from get_true_rad import get_true_calrad
from calculate_gain import calculate_gain
from find_closest_offsets import find_closest_offsets
from convert2radiance import radiance_calibration

hdul = fits.open('../fits_products/IMG_CIRIS_20251120_190142_521.fits')

calibration_images, science_images = sort_images(hdul)
print(calibration_images[0][0].shape)  # Print shape of first calibration image

sliced_cal_imgs, sliced_sci_imgs = slice_bands(calibration_images, science_images)
print(sliced_cal_imgs[0][0][0].shape)  # Print shape of first sliced calibration image in Band 4

cal_radiance_imgs = get_true_calrad(sliced_cal_imgs)
print('cal_rad = {}'.format(cal_radiance_imgs[0][0][0].shape))  # Print shape of first radiance image in Band 4

gain = calculate_gain(cal_radiance_imgs, sliced_cal_imgs)
print('gain = {}'.format(gain[0].shape))  # Print shape of gain array for Band 4

closest_offsets = find_closest_offsets(sliced_cal_imgs, sliced_sci_imgs)
print('closest_offsets = {}'.format(closest_offsets[0][0][0].shape))  # Print shape of first offset DN array for Band 4

final_radiance = radiance_calibration(cal_radiance_imgs, sliced_sci_imgs, closest_offsets, gain)

print('final_radiance = {}'.format(final_radiance[0][0][0].shape))  # Print the shape of the first radiance image in Band 4

import matplotlib.pyplot as plt
import numpy as np

# 1. Define the IDs you want to see
target_ids = {77, 78, 80, 81, 82}

# 2. Filter Band 4 (index 0) to get the specific image data
# Each item in final_radiance[0] is (radiance_array, img_id)
to_plot = [item for item in final_radiance[0] if item[1] in target_ids]

# 3. Setup the figure
num_plots = len(to_plot)
fig, axes = plt.subplots(1, num_plots, figsize=(15, 8), sharey=True)

# Ensure axes is iterable even if only 1 plot
if num_plots == 1: axes = [axes]

for i, (rad_data, img_id) in enumerate(to_plot):
    ax = axes[i]
    
    # Create coordinates for pcolormesh
    # rad_data.shape is (640, 48)
    rows, cols = rad_data.shape
    X, Y = np.meshgrid(np.arange(cols + 1), np.arange(rows + 1))
    
    # pcolormesh takes (X, Y, Z)
    # cmap 'magma' or 'inferno' works well for radiance
    mesh = ax.pcolormesh(X, Y, rad_data, cmap='magma', shading='auto')
    
    ax.set_title(f"ID: {img_id}")
    ax.set_aspect('equal') # Keeps the thin, tall sensor shape
    
    # Optional: clean up labels for subplots that aren't the first one
    if i > 0:
        ax.tick_params(labelleft=False)

# Add one colorbar for the whole row
plt.colorbar(mesh, ax=axes, orientation='vertical', label='Radiance', fraction=0.02, pad=0.04)

plt.tight_layout()
plt.show()