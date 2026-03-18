from astropy.io import fits
from sort_cal_science_imgs import sort_images
from slice_bands import slice_bands
from get_true_rad import get_true_calrad
from calculate_gain import calculate_gain
from find_closest_offsets import find_closest_offsets
from convert2radiance import radiance_calibration
from convert2btemp import btemp_calibration
from radiance_plot import plot_radiance
from btemp_plot import plot_btemp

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

final_btemp = btemp_calibration(final_radiance)

plot_radiance([77, 78, 80, 81, 82], final_radiance, band_idx=0)

plot_btemp([77, 78, 80, 81, 82], final_btemp, band_idx=0)





