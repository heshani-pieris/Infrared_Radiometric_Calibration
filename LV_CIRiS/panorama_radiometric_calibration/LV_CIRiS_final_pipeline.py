#calibration pipeline for LV-CIRiS that takes in a fits file of DN images and produces band-specific panoramas in radiance and brightness temperature 


#%%
#point to the two directories required for this script to run
import sys
from pathlib import Path

try:
    HERE = Path(__file__).resolve().parent   # folder this script lives in
except NameError:                            # running in an interactive window
    HERE = Path.cwd()

#main script lives in LV_CIRiS/panorama_radiometric_calibration
lv_ciris = HERE.parent   
sys.path.insert(0, str(lv_ciris))

panorama = lv_ciris / "panorama_radiometric_calibration"        
sys.path.insert(0, str(panorama))


#%%
from astropy.io import fits
import numpy as np


#%%
from cal_transfer_process.read_filter_excel import read_filter_excel
from read_airtrans_csv import read_airtrans_csv
from get_file_info import get_image_info
from sort_images import sort_images
from slice_bands import slice_bands
from average_sci_imgs import average_sci_imgs
from offset_interpolation import offset_interpolation
from get_true_calrad import get_true_calrad
from calculate_gain import calculate_gain
from calibrated_radiance import calibrated_radiance 
from emitted_air_radiance import emitted_air_radiance
from corrected_radiance import corrected_radiance
from stitch_radiance_panoramas import stitch_radiance_panoramas
from btemp_calibration import btemp_calibration
from plot_panorama import plot_panorama


#%%
#load UCS and HCS calibration transfer slopes and intercepts for each band
ucs_slopemaps = [np.load(lv_ciris / 'npy_products' / 'UCS_slope_lv_band1_480_trapz.npy'),
                 np.load(lv_ciris / 'npy_products' / 'UCS_slope_lv_band2_480_trapz.npy'), 
                 np.load(lv_ciris / 'npy_products' / 'UCS_slope_lv_band3_480_trapz.npy'),
                 np.load(lv_ciris / 'npy_products' / 'UCS_slope_lv_band4_480_trapz.npy')]

hcs_slopemaps = [np.load(lv_ciris / 'npy_products' / 'HCS_slope_lv_band1_480_trapz.npy'), 
                 np.load(lv_ciris / 'npy_products' / 'HCS_slope_lv_band2_480_trapz.npy'), 
                 np.load(lv_ciris / 'npy_products' / 'HCS_slope_lv_band3_480_trapz.npy'), 
                 np.load(lv_ciris / 'npy_products' / 'HCS_slope_lv_band4_480_trapz.npy')]

ucs_intcptmaps = [np.load(lv_ciris / 'npy_products' / 'UCS_intercept_lv_band1_480_trapz.npy'), 
                  np.load(lv_ciris / 'npy_products' / 'UCS_intercept_lv_band2_480_trapz.npy'), 
                  np.load(lv_ciris / 'npy_products' / 'UCS_intercept_lv_band3_480_trapz.npy'), 
                  np.load(lv_ciris / 'npy_products' / 'UCS_intercept_lv_band4_480_trapz.npy')]

hcs_intcptmaps = [np.load(lv_ciris / 'npy_products' / 'HCS_intercept_lv_band1_480_trapz.npy'), 
                  np.load(lv_ciris / 'npy_products' / 'HCS_intercept_lv_band2_480_trapz.npy'), 
                  np.load(lv_ciris / 'npy_products' / 'HCS_intercept_lv_band3_480_trapz.npy'), 
                  np.load(lv_ciris / 'npy_products' / 'HCS_intercept_lv_band4_480_trapz.npy')]


#%%
#load filter functions of the four bands 
fdir = lv_ciris / 'filter_functions'

results = [
    read_filter_excel(fdir, 'Band1_LV-CIRIS.xlsx', '14', 9),
    read_filter_excel(fdir, 'Band2_LV-CIRIS.xlsx', '24', 9),
    read_filter_excel(fdir, 'Band3_LV-CIRIS.xlsx', '26', 9),
    read_filter_excel(fdir, 'Band4_LV-CIRIS.xlsx', '1', 7),
]

filt, wl_um = map(list, zip(*results))

# Band 4: limit to the spec in-band window (cut-on ~9.0 um, spec'd to 14.37 um)
keep = wl_um[3] <= 14.37
wl_um[3], filt[3] = wl_um[3][keep], filt[3][keep]


#%%
#load the air transmission data for attenuation between source and detector **ONLY for ambient datasets**
air_tau, air_wl_um = read_airtrans_csv(lv_ciris / 'csv_products' / 'horizontal_transmission_3m_1655m.csv')


#%%
#open fits file containing image and housekeeping data
#this specific fits file contains four panoramas together, the range selects the 70C blackbody one
hdul = fits.open(lv_ciris / 'fits_products' / '50_80pans_datacampaign.fits')[118:272]

#run this to get an idea of the structure of the panorama sequence and the number of images per scene
full_imgs = get_image_info(hdul)


#%%
#sort images into calibration and science images according to their band ID
#0 - science, 1,2,3 - calibration images
full_cal_imgs, full_sci_imgs = sort_images(hdul)


#%%
#separate calibration and science images into their respective bands
sliced_cal_imgs, sliced_sci_imgs = slice_bands(full_cal_imgs, full_sci_imgs)


#%%
#if no averaging is needed, you can skip this step and just use sliced_sci_imgs in the next step
#input the number of images per scene that need to be averaged together to reduce noise
avg_sci_imgs = average_sci_imgs(sliced_sci_imgs, 2)


#%%
#interpolate between UCS images to find corresponding offset images for each science image
all_offsets = offset_interpolation(sliced_cal_imgs, avg_sci_imgs)


#%%
#convert all calibration images to true radiance
cal_radiance_img = get_true_calrad(all_offsets, wl_um, filt, ucs_slopemaps, hcs_slopemaps, ucs_intcptmaps, hcs_intcptmaps)


#%%
#**for ambient/lab panoramas, the gain is imported from TVAC data** 
#column ranges for detector filters 1-4
BANDS = [(0, 77), (77, 240), (240, 403), (403, 480)]

#import the file that uses 2025 TVAC data to calculate the gain using LEIF images in the UCS blocks
gain_full = np.load(lv_ciris / 'npy_products' / 'gain_allpos_UCSLeif_0intcpt_NO_v1.npy')
gain = [gain_full[..., c0:c1] for c0, c1 in BANDS]

#**for TVAC or lunar panoramas, calculate the gain using the first two calibration images of the sequence**
#gain = calculate_gain(sliced_cal_imgs, wl_um, filt,
#                ucs_slopemaps, ucs_intcptmaps, hcs_slopemaps, hcs_intcptmaps,
#               emissivity=0.9981)


#%%
#calculate the final calibrated radiance - this is the FINAL radiance for tvac/moon data
final_radiance = calibrated_radiance(all_offsets, cal_radiance_img, avg_sci_imgs, gain)


#%%
#correct for the atmospheric attenuation of ambient data (21C is the estimated lab temperature)
#skip this for moon/tvac data
emitted_radiance = emitted_air_radiance(final_radiance, wl_um, filt, air_wl_um, air_tau, 21)


#%%
#correct the emitted radiance using the linear correction function -  this is the FINAL radiance for ambient data
#skip this for moon/tvac data
final_radiance = corrected_radiance(emitted_radiance)


#%%
#destripe each image slice and stitch slices into one panorama per band (original and destriped)
band_pans_radiance, band_pans_radiance_clean = stitch_radiance_panoramas(final_radiance)


#%%
#convert the original and denoised radiance panorama to brightness temperature 
band_pans_btemp = btemp_calibration(band_pans_radiance, wl_um, filt)
band_pans_btemp_clean = btemp_calibration(band_pans_radiance_clean, wl_um, filt)


#%%
#input band_idx to specify which band panorama is to be plotted
#x0,y0 are the bottom left coords of a 10x10 region to get average of
plot_panorama(band_pans_radiance, band_pans_radiance_clean, band_idx=3, measurement='radiance', x0=605, y0=300)


#%%
plot_panorama(band_pans_btemp, band_pans_btemp_clean, band_idx=3, measurement='btemp', x0=605, y0=300)



# %%
# compare against the reference saved before the cleanup (see .gitignore)
ref = np.load(HERE / "reference_outputs.npz")
new = [*band_pans_radiance, *band_pans_radiance_clean,
       *band_pans_btemp, *band_pans_btemp_clean]
print(all(np.allclose(ref[f"arr_{k}"], a, equal_nan=True) for k, a in enumerate(new)))
# %%
