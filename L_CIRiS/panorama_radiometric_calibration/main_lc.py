#%%
#point to the two directories required for this script to run
import sys
from pathlib import Path

ciris = Path(r"C:\Users\mipi0799\OneDrive - UCB-O365\Documents\Research\GitHub\L-CIRiS-Calibration-Jupyter-Notebooks")
sys.path.insert(0, str(ciris))

l_ciris = ciris / "L_CIRiS"        
sys.path.insert(0, str(l_ciris))

cal_transfer = l_ciris / "cal_transfer_process"
sys.path.insert(0, str(cal_transfer))

pan_cal = l_ciris / "panorama_radiometric_calibration"
sys.path.insert(0, str(pan_cal))

from get_true_calrad_lc import get_true_calrad_lc
from offset_interpolation_noHCS import offset_interpolation_noHCS
from stitch_radiance_panoramas_lc import stitch_radiance_panoramas_lc

lv_ciris = ciris / "LV_CIRiS"        
sys.path.insert(0, str(lv_ciris))

cal_transfer_lv = lv_ciris / "cal_transfer_process"
sys.path.insert(0, str(cal_transfer_lv))

from LV_CIRiS.cal_transfer_process.read_filter_excel import read_filter_excel

pan_cal_lv = lv_ciris / "panorama_radiometric_calibration"
sys.path.insert(0, str(pan_cal_lv))

from LV_CIRiS.panorama_radiometric_calibration.read_airtrans_csv import read_airtrans_csv
from LV_CIRiS.panorama_radiometric_calibration.get_file_info import get_image_info
from LV_CIRiS.panorama_radiometric_calibration.sort_images import sort_images
from LV_CIRiS.panorama_radiometric_calibration.slice_bands import slice_bands
from LV_CIRiS.panorama_radiometric_calibration.average_sci_imgs import average_sci_imgs
from LV_CIRiS.panorama_radiometric_calibration.offset_interpolation import offset_interpolation
from LV_CIRiS.panorama_radiometric_calibration.calculate_gain import calculate_gain
from LV_CIRiS.panorama_radiometric_calibration.calibrated_radiance import calibrated_radiance
from LV_CIRiS.panorama_radiometric_calibration.emitted_air_radiance import emitted_air_radiance
from LV_CIRiS.panorama_radiometric_calibration.corrected_radiance import corrected_radiance
from LV_CIRiS.panorama_radiometric_calibration.btemp_lt import btemp_lt
from LV_CIRiS.panorama_radiometric_calibration.btemp_calibration import btemp_calibration
from LV_CIRiS.panorama_radiometric_calibration.plot_panorama import plot_panorama


#%%
from astropy.io import fits
import matplotlib.pyplot as plt
import numpy as np

#%%
#import cal_transfer_process, sys
#print(cal_transfer_process.__path__)   # which folder Python picked up
#import os; print(os.listdir(list(cal_transfer_process.__path__)[0]))
#print(sys.path[:5])

#%%

#from read_airtrans_csv import read_airtrans_csv


#from calibrated_radiance_v1 import calibrated_radiance 
#from emitted_air_radiance import emitted_air_radiance
#from corrected_radiance import corrected_radiance

#%%
#load UCS and HCS calibration transfer slopes and intercepts for each band
npy = ciris / "L_CIRiS" / "npy_products"   # adjust to the real location

slopemaps  = [np.load(npy / f"UCS_slope_l_band{b}_trapz_480.npy")     for b in range(1, 5)]
intcptmaps = [np.load(npy / f"UCS_intercept_l_band{b}_trapz_480.npy") for b in range(1, 5)]



#%%
#load filter functions of the four bands 
fdir = ciris / "L_CIRiS" / "filter_functions"   # adjust to the real location

results = [read_filter_excel(str(fdir), f"Band{b}_LCIRIS.xlsx", "DATA", 0) for b in range(1, 5)]

filt, wl_um = map(list, zip(*results))

# Band 4: limit to the spec in-band window (cut-on ~9.0 um, spec'd to 14.37 um)
keep = wl_um[3] <= 14.37
wl_um[3], filt[3] = wl_um[3][keep], filt[3][keep]

#%%
air_tau, air_wl_um = read_airtrans_csv(lv_ciris/'csv_products/horizontal_transmission_3m_1655m.csv')


#%%
#air_tau, air_wl_um = read_airtrans_csv('../csv_products/horizontal_transmission_3m_1655m.csv')


#%%
#open fits file containing image and housekeeping data
fits_dir = ciris / "L_CIRiS" / "fits_products"   # adjust to the real location

hdul = fits.open(fits_dir / "oct2026_panorama.fits")
#run this to get an idea of the structure of the panorama sequence and the number of images per scene
full_imgs = get_image_info(hdul)


#%%
#sort images into calibration and science images according to their band ID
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
#all_offsets = offset_interpolation(sliced_cal_imgs, avg_sci_imgs)
all_offsets = offset_interpolation_noHCS(sliced_cal_imgs, avg_sci_imgs)


#%%
#convert all calibration images to true radiance
cal_radiance_img = get_true_calrad_lc(all_offsets, wl_um, filt, slopemaps, intcptmaps)


#%%
#for ambient/lab panoramas, the gain is imported from TVAC data 
#BANDS = [(0, 77), (77, 240), (240, 403), (403, 480)]

#gain_full = np.load('../npy_products/gain_allpos_UCSLeif_0intcpt_NO_v1.npy')
#gain = [gain_full[..., c0:c1] for c0, c1 in BANDS]

#for TVAC or lunar panoramas, calculate the gain using the first two calibration images of the sequence
#gain = calculate_gain(sliced_cal_imgs, wl_um, filt,
 #               slopemaps, intcptmaps, slopemaps, intcptmaps,
  #              emissivity=0.9981)

gain = [np.load(npy / f"TVAC_gain_l_band{b}_trapz_480.npy") for b in range(1, 5)]   


#%%
#calculate the final calibrated radiance
final_radiance = calibrated_radiance(all_offsets, cal_radiance_img, avg_sci_imgs, gain)


#%%
emitted_radiance = emitted_air_radiance(final_radiance, wl_um, filt, air_wl_um, air_tau, 21)

#%%
#final_radiance = corrected_radiance(emitted_radiance)


#%%
#stitch denoised slices to create panorama and de-stripe and denoise full panorama
band_pans_radiance, band_pans_radiance_clean = stitch_radiance_panoramas_lc(emitted_radiance)


#%%
#convert the original and denoised radiance panorama to brightness temperature 
band_pans_btemp = btemp_calibration(band_pans_radiance, wl_um, filt)
band_pans_btemp_clean = btemp_calibration(band_pans_radiance_clean, wl_um, filt)


#%%
#input band_idx to specify which band panorama is to be plotted
plot_panorama(band_pans_radiance, band_pans_radiance_clean, band_idx=0, measurement='radiance', x0=1950, y0=400)


#%%
plot_panorama(band_pans_btemp, band_pans_btemp_clean, band_idx=0, measurement='btemp', x0=1950, y0=400)



# %%
