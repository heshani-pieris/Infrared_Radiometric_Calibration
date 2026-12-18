from astropy.io import fits
import matplotlib.pyplot as plt
import numpy as np

from sort_cal_science_imgs import sort_images
from slice_bands import slice_bands
from plot_DN import plot_DN
from offset_interpolation import offset_interpolation
from get_true_rad import get_true_calrad
from calculate_gain import calculate_gain
from convert2radiance import radiance_calibration
from convert2btemp import btemp_calibration
from radiance_plot import plot_radiance
from btemp_plot import plot_btemp
from basic_stitching import stitch_radiance_panoramas
from plot_panorama import plot_panorama

hdul = fits.open('../../../IMG_CIRIS_20251120_190142_521.fits')

calibration_images, science_images = sort_images(hdul)

sliced_cal_imgs, sliced_sci_imgs = slice_bands(calibration_images, science_images)

all_offsets = offset_interpolation(sliced_cal_imgs)

cal_radiance_imgs = get_true_calrad(all_offsets)

cal_radiance_og_imgs = get_true_calrad(sliced_cal_imgs)

gain = calculate_gain(cal_radiance_og_imgs, sliced_cal_imgs)


plt.figure()
plt.pcolormesh(gain[0], cmap='viridis')
plt.colorbar()
plt.show()

final_radiance = radiance_calibration(cal_radiance_imgs, sliced_sci_imgs, all_offsets, gain)

final_btemp = btemp_calibration(final_radiance)

band_pans_radiance = stitch_radiance_panoramas(final_radiance)

plot_panorama(band_pans_radiance, band_idx=0, measurement='radiance')

band_pans_btemp = stitch_radiance_panoramas(final_btemp)

plot_panorama(band_pans_btemp, band_idx=0, measurement='btemp') 

"""
#this section plots out how DN of UCS and temperature of UCS changes with IMG ID for BAND 4
selected_band = sliced_cal_imgs[0]
DNs = [np.mean(item[0][315:320, 70:77]) for item in selected_band if item[1] == 1]
img_ids = [item[2] for item in selected_band if item[1] == 1] # Filter for UCS calibration images
temp1_vals = [item[3] for item in selected_band if item[1] == 1] # Filter for UCS calibration images
temp2_vals = [item[4] for item in selected_band if item[1] == 1] # Filter for UCS calibration images

plt.figure()
plt.scatter(img_ids, DNs)
#plt.scatter(img_ids, temp2_vals, label='TEMPSENSE_10')
plt.xlabel('Image ID')
plt.ylabel('Average DN')
plt.title('UCS DN vs Image ID')
plt.legend()

plt.show()


#plot_DN(target_ids=[107, 108, 110, 111], sci_imgs=sliced_sci_imgs, band_idx=0)


selected_band = all_offsets[0]
DNs = [np.mean(item[0][315:320, 70:77]) for item in selected_band if item[1] == 1]
img_ids = [item[2] for item in selected_band if item[1] == 1] # Filter for UCS calibration images
temp1_vals = [item[3] for item in selected_band if item[1] == 1] # Filter for UCS calibration images
temp2_vals = [item[4] for item in selected_band if item[1] == 1] # Filter for UCS calibration images

plt.figure()
plt.scatter(img_ids, DNs)
#plt.scatter(img_ids, temp2_vals, label='TEMPSENSE_10')
plt.xlabel('Image ID')
plt.ylabel('Average DN')
plt.title('Interpolated DN vs Image ID')
plt.legend()

plt.show()

"""

#calculate_gain(cal_radiance_imgs, all_offsets)
#np.load('../npy_products/gain_UCS_amb.npy', allow_pickle=True)
#calculate_gain(cal_radiance_og_imgs, sliced_cal_imgs)


#nan_indices = np.where(np.isnan(gain[0]))
# Returns (row_indices, col_indices)
#print(nan_indices) 
#plt.figure()
#plt.pcolormesh(gain[1], cmap='viridis')
#plt.title('Gain for Band 1')
#plt.colorbar()
#plt.show()



#plot_radiance(target_ids=[107, 108, 110, 111], final_units=final_radiance, band_idx=0, measurement='radiance')

#plot_radiance(target_ids=[107, 108, 110, 111], final_units=final_btemp, band_idx=0, measurement='btemp')


