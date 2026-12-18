from astropy.io import fits
import matplotlib.pyplot as plt
import numpy as np
from sort_cal_science_imgs import sort_images
from slice_bands import slice_bands
from get_true_rad import get_true_calrad
from calculate_gain import calculate_gain
from LV_CIRiS.testing_scripts.find_closest_offsets import find_closest_offsets
from convert2radiance import radiance_calibration
from convert2btemp import btemp_calibration
from radiance_plot import plot_radiance
from LV_CIRiS.testing_scripts.btemp_plot import plot_btemp
from basic_stitching import stitch_radiance_panoramas
from plot_panorama import plot_panorama

hdul = fits.open('../../../IMG_CIRIS_20251120_190142_521.fits')

calibration_images, science_images = sort_images(hdul)

sliced_cal_imgs, sliced_sci_imgs = slice_bands(calibration_images, science_images)

cal_radiance_imgs = get_true_calrad(sliced_cal_imgs)

gain = np.load('../npy_products/gain_UCS_amb.npy', allow_pickle=True)
#np.load('../npy_products/gain_UCS_amb.npy', allow_pickle=True)
#calculate_gain(cal_radiance_imgs, sliced_cal_imgs)

plt.figure()
plt.pcolormesh(gain[0], cmap='viridis')
plt.title(f'Closest Offset: {np.average(gain[0][:, 57:77]):.3f}')
plt.colorbar()
plt.show()


"""
plt.figure()
plt.pcolormesh(gain[0], cmap='viridis')
plt.title('Gain for Band 4')
plt.colorbar()
plt.show()


for i in range(len(sliced_cal_imgs[0])):
    print(sliced_cal_imgs[0][i][2])

for i in range(len(sliced_sci_imgs[0])):
    print(sliced_sci_imgs[0][i][1])

selected_band = sliced_cal_imgs[0]
img_ids = [item[2] for item in selected_band]
temp1_vals = [item[3] for item in selected_band]
temp2_vals = [item[4] for item in selected_band]

import matplotlib.pyplot as plt

plt.figure()
plt.scatter(img_ids, temp1_vals, label='TEMPSENSE_2')
plt.scatter(img_ids, temp2_vals, label='TEMPSENSE_10')
plt.xlabel('Image ID')
plt.ylabel('UCS Temperature (C)')
plt.title('UCS Temperature vs Image ID')
plt.legend()

plt.show()
"""

closest_offsets, closest_offsets_rad = find_closest_offsets(sliced_cal_imgs, sliced_sci_imgs, cal_radiance_imgs)

final_radiance = radiance_calibration(sliced_sci_imgs, closest_offsets, closest_offsets_rad, gain)

final_btemp = btemp_calibration(final_radiance)

#plot_radiance([77, 78, 80, 81, 82], final_radiance, band_idx=3)

#plot_btemp([77, 78, 80, 81, 82], final_btemp, band_idx=3)

band_pans_radiance = stitch_radiance_panoramas(final_radiance)

plot_panorama(band_pans_radiance, band_idx=0, measurement='radiance')

band_pans_btemp = stitch_radiance_panoramas(final_btemp)

plot_panorama(band_pans_btemp, band_idx=0, measurement='btemp') 

#print(band_pans_btemp[0].shape)
