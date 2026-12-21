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

import numpy as np
import matplotlib.pyplot as plt
from open_FITS_lc import open_FITS_lc
from LV_CIRiS.cal_transfer_process.read_filter_excel import read_filter_excel
from LV_CIRiS.cal_transfer_process.calculate_radiance import calculate_radiance
from get_DN_difference_lc import get_DN_difference_lc
from LV_CIRiS.cal_transfer_process.convert2array import convert2array
from LV_CIRiS.cal_transfer_process.find_coefficients import find_coefficients


#%%
fdir = ciris / "L_CIRiS" / "filter_functions"   # adjust to the real location

filt, wl_um = read_filter_excel(str(fdir), 'Band3_LCIRIS.xlsx', 'DATA', 0)
emissivity = 0.9981


#%%
fits_path = ciris / "L_CIRiS" / "fits_products"
image_array_hot, names_hot = open_FITS_lc(str(fits_path), 'TVAC2023_HCS_UCS_Hot.fits')
image_array_hot_UCS = image_array_hot[28:34]   # frames 28–33
names_hot_UCS       = names_hot[28:34]
print(names_hot_UCS)

#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_UCS_hot = calculate_radiance(wl_um, filt, np.mean([21.561, 21.558]), emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_hota = calculate_radiance(wl_um, filt, np.mean([39.48234004205467, 39.53736019242333]), emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_hotb = calculate_radiance(wl_um, filt, np.mean([39.50071729323309, 39.54202900728941]), emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_hot = (onb1_rad_UCS_hota + onb1_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_hot = calculate_radiance(wl_um, filt, np.mean([40.964, 40.974]), emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_hota = calculate_radiance(wl_um, filt, np.mean([39.39825956489123, 39.48177547651208]), emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_hotb = calculate_radiance(wl_um, filt, np.mean([39.54925112781955, 39.59778496240602]), emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_hot = (onb2_rad_UCS_hota + onb2_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T2


# %%
diff1_DN_UCS_hot, diff2_DN_UCS_hot = get_DN_difference_lc(image_array_hot_UCS, 240, 403, 'hot') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


#%%

hot_UCS_transferred_diff1 = lab1_rad_UCS_hot - ((lab2_rad_UCS_hot - lab1_rad_UCS_hot) / (diff2_DN_UCS_hot - diff1_DN_UCS_hot)) * diff1_DN_UCS_hot
hot_UCS_transferred_diff2 = lab2_rad_UCS_hot - ((lab2_rad_UCS_hot - lab1_rad_UCS_hot) / (diff2_DN_UCS_hot - diff1_DN_UCS_hot)) * diff2_DN_UCS_hot

UCS_hot_num = lab2_rad_UCS_hot - lab1_rad_UCS_hot
UCS_hot_den = image_array_hot_UCS[4][:, 240:403] - image_array_hot_UCS[1][:, 240:403]
UCS_hot_gain = UCS_hot_num / UCS_hot_den

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_cold, names_cold = open_FITS_lc(str(fits_path), 'TVAC2023_UCS_Cold.fits')
image_array_cold_UCS = image_array_cold[12:20]
names_cold_UCS = names_cold[12:20]
print(names_cold_UCS)

#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_UCS_cold = calculate_radiance(wl_um, filt, np.mean([21.192, 21.149]), emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_colda = calculate_radiance(wl_um, filt, np.mean([19.006874154262512, 19.055909193415026]), emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_coldb = calculate_radiance(wl_um, filt, np.mean([19.002588500563704, 19.10023180552419]), emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_cold = (onb1_rad_UCS_colda + onb1_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_cold = calculate_radiance(wl_um, filt, np.mean([10.714, 10.673]), emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_colda = calculate_radiance(wl_um, filt, np.mean([19.19117045283587, 19.205359693302256]), emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_coldb = calculate_radiance(wl_um, filt, np.mean([19.142313416009017, 19.264572717023682]), emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_cold = (onb2_rad_UCS_colda + onb2_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T2



# %%
diff1_DN_UCS_cold, diff2_DN_UCS_cold = get_DN_difference_lc(image_array_cold_UCS, 240, 403, 'cold') #DN differences for HCS and UCS at temps T1 and T2 for cold TVAC test


#%%
cold_UCS_transferred_diff1 = lab1_rad_UCS_cold - ((lab2_rad_UCS_cold - lab1_rad_UCS_cold) / (diff2_DN_UCS_cold - diff1_DN_UCS_cold)) * diff1_DN_UCS_cold
cold_UCS_transferred_diff2 = lab2_rad_UCS_cold - ((lab2_rad_UCS_cold - lab1_rad_UCS_cold) / (diff2_DN_UCS_cold - diff1_DN_UCS_cold)) * diff2_DN_UCS_cold

UCS_cold_num = lab2_rad_UCS_cold - lab1_rad_UCS_cold
UCS_cold_den = image_array_cold_UCS[5][:, 240:403] - image_array_cold_UCS[1][:, 240:403]
UCS_cold_gain = UCS_cold_num / UCS_cold_den

#========================================================================================================================================================================================================================================================================================================================================

image_array_hot_HCS, names_hot_HCS = image_array_hot[34:40], names_hot[34:40]
print(names_hot_HCS)

lab1_rad_HCS_hot = calculate_radiance(wl_um, filt, np.mean([41.51, 41.507]), emissivity) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_hota = calculate_radiance(wl_um, filt, np.mean([50.1343022469377, 50.206094536710005]), emissivity) #apparent radiance of HCS image before science (at T1) 
onb1_rad_HCS_hotb = calculate_radiance(wl_um, filt, np.mean([50.101547824780226, 50.22496617050067]), emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_hot = (onb1_rad_HCS_hota + onb1_rad_HCS_hotb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_hot = calculate_radiance(wl_um, filt, np.mean([50.671, 50.664]), emissivity) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_hota = calculate_radiance(wl_um, filt, np.mean([50.12996767646395, 50.16490415695708]), emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_hotb = calculate_radiance(wl_um, filt, np.mean([50.03424006001501, 50.117530382595646]), emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_hot = (onb2_rad_HCS_hota + onb2_rad_HCS_hotb) / 2 #average apparent radiance of HCS images at T2


HCS_hot_num = lab2_rad_HCS_hot - lab1_rad_HCS_hot
HCS_hot_den = image_array_hot_HCS[4][:, 240:403] - image_array_hot_HCS[1][:, 240:403]
HCS_hot_gain = HCS_hot_num / HCS_hot_den

#========================================================================================================================================================================================================================================================================================================================================

#========================================================================================================================================================================================================================================================================================================================================

#%%

band3_shape = (640, 163)

#collect the apparent radiance values for UCS (x-axis) into one array
app_rad_UCS_nums = np.array((onb1_rad_UCS_cold, onb2_rad_UCS_cold, onb1_rad_UCS_hot, onb2_rad_UCS_hot))

#convert the singular values to 2D arrays of the repeated value

app_rad_UCS_arrays = []

for num in app_rad_UCS_nums:

    array = convert2array(num, band3_shape)

    app_rad_UCS_arrays.append(array)

app_rad_UCS_array = np.array(app_rad_UCS_arrays)
#print(np.shape(app_rad_UCS_array)) #should be (6, 640, 48)


#%%
#collect the true radiance arrays for UCS (y-axis) into one array
true_rad_UCS_array = np.array((cold_UCS_transferred_diff1, cold_UCS_transferred_diff2, hot_UCS_transferred_diff1, hot_UCS_transferred_diff2))


#%%
slope_UCS, intercept_UCS = find_coefficients(app_rad_UCS_array, true_rad_UCS_array) #slope of master calibration transfer curve for UCS
#print(slope_UCS)


#%%
#save the pixel-wise slope and intercept values for UCS as .npy files
npy = ciris / "L_CIRiS" / "npy_products"   # adjust to the real location

#np.save(npy / "UCS_slope_l_band3_trapz_480.npy", slope_UCS)
#np.save(npy / "UCS_intercept_l_band3_trapz_480.npy", intercept_UCS)
#=========================================================================================================================================================================================================================================================================================================================================

#%%
#collect the apparent radiance values for UCS (x-axis) into one array
#app_rad_HCS_nums = np.array((onb1_rad_HCS_amb, onb2_rad_HCS_amb, onb1_rad_HCS_cold, onb2_rad_HCS_cold, onb1_rad_HCS_hot, onb2_rad_HCS_hot, onb1_rad_HCS_ramp, onb2_rad_HCS_ramp))


#%%
#convert the singular values to 2D arrays of the repeated value

#app_rad_HCS_arrays = []

#for num1 in app_rad_HCS_nums:

    #array1 = convert2array(num1, band1_shape)

    #app_rad_HCS_arrays.append(array1)

#app_rad_HCS_array = np.array(app_rad_HCS_arrays)


#%%
#collect the true radiance arrays for HCS (y-axis) into one array
#true_rad_HCS_array = np.array((amb_HCS_transferred_diff1, amb_HCS_transferred_diff2, cold_HCS_transferred_diff1, cold_HCS_transferred_diff2, hot_HCS_transferred_diff1, hot_HCS_transferred_diff2, ramp_HCS_transferred_diff1, ramp_HCS_transferred_diff2))


#%%
#slope_HCS, intercept_HCS = find_coefficients(app_rad_HCS_array, true_rad_HCS_array) #slope of master calibration transfer curve for HCS

#%%
#save the pixel-wise slope and intercept values for HCS as .npy files
#np.save('../npy_products/HCS_slope_lv_band1_480_trapz.npy', slope_HCS)
#np.save('../npy_products/HCS_intercept_lv_band1_480_trapz.npy', intercept_HCS)


# %%
def get_mean(array):
    
    slice_mean = np.mean(array[:, 69:89])
    
    return(slice_mean)


#%%
# 1. Aligning/sorting data (Assuming length matches 8 for HCS and 6 for UCS)
#app_rad_HCS = app_rad_HCS_nums
#true_rad_HCS = np.array((get_mean(amb_HCS_transferred_diff1), get_mean(amb_HCS_transferred_diff2), get_mean(cold_HCS_transferred_diff1), get_mean(cold_HCS_transferred_diff2), get_mean(hot_HCS_transferred_diff1), get_mean(hot_HCS_transferred_diff2), get_mean(ramp_HCS_transferred_diff1), get_mean(ramp_HCS_transferred_diff2)))

#idx_HCS = np.argsort(app_rad_HCS)
#app_rad_HCS = app_rad_HCS[idx_HCS]
#true_rad_HCS = true_rad_HCS[idx_HCS]

app_rad_UCS = app_rad_UCS_nums
true_rad_UCS = np.array((get_mean(cold_UCS_transferred_diff1), get_mean(cold_UCS_transferred_diff2), get_mean(hot_UCS_transferred_diff1), get_mean(hot_UCS_transferred_diff2)))

idx_UCS = np.argsort(app_rad_UCS)
app_rad_UCS = app_rad_UCS[idx_UCS]
true_rad_UCS = true_rad_UCS[idx_UCS]


#%%
plt.figure(figsize=(8, 6))

#coeffs_HCS = np.polyfit(app_rad_HCS, true_rad_HCS, 1) 
coeffs_UCS = np.polyfit(app_rad_UCS, true_rad_UCS, 1) 

#y_fit_HCS = np.polyval(coeffs_HCS, app_rad_HCS)
y_fit_UCS = np.polyval(coeffs_UCS, app_rad_UCS)

# Plot HCS points & fit
#plt.scatter(app_rad_HCS, true_rad_HCS, color='blue', marker='o', s=100, label='External Blackbody for HCS')
#plt.plot(app_rad_HCS, y_fit_HCS, 'b:')

# Plot UCS points & fit
plt.scatter(app_rad_UCS, true_rad_UCS, color='green', marker='o', s=100, label='HCS Transferred Radiance')
plt.plot(app_rad_UCS, y_fit_UCS, 'g:')

# Dynamic text placement using axis-relative coordinates (top-left corner)
ax = plt.gca()
#plt.text(0.05, 0.90, f'y$_{{HCS}}$ = {coeffs_HCS[0]:.6f}x$_{{HCS}}$ + {coeffs_HCS[1]:.6f}', 
 #        fontsize=11, color='blue', bbox=dict(facecolor='white', alpha=0.5), transform=ax.transAxes)

plt.text(0.05, 0.82, f'y$_{{UCS}}$ = {coeffs_UCS[0]:.6f}x$_{{UCS}}$ + {coeffs_UCS[1]:.6f}', 
         fontsize=11, color='green', bbox=dict(facecolor='white', alpha=0.5), transform=ax.transAxes)

plt.xlabel('Apparent Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.ylabel('Transferred Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.title('Final Calibration Transfer Equations for UCS Band 3')
#plt.legend(loc='lower right') # added legend to display scatter/plot labels

plt.show()
# %%
# %%
plt.figure(figsize=(8,6))

plt.scatter(get_mean(UCS_cold_den), UCS_cold_num, label='UCS Cold')
plt.scatter(get_mean(UCS_hot_den), UCS_hot_num, label='UCS Hot')
plt.scatter(get_mean(HCS_hot_den), HCS_hot_num, label='HCS Hot')
plt.legend()
plt.show()


#%%
#stack the three points along axis 0 -> shape (3, rows, cols)
x = np.stack([UCS_cold_den, UCS_hot_den, HCS_hot_den]).astype(np.float64)

#the numerators can be per-pixel arrays or single numbers; broadcast_to makes them match x either way
y = np.stack([np.broadcast_to(n, x.shape[1:]) for n in (UCS_cold_num, UCS_hot_num, HCS_hot_num)]).astype(np.float64)

#--- option 1: line through the origin (gain only) ---
gain = np.sum(x * y, axis=0) / np.sum(x**2, axis=0)

#--- option 2: ordinary line, y = slope*x + intercept ---
xm, ym = x.mean(axis=0), y.mean(axis=0)
slope = np.sum((x - xm) * (y - ym), axis=0) / np.sum((x - xm)**2, axis=0)
intercept = ym - slope * xm

print(f"through origin: median gain = {np.median(gain):.4e}")
print(f"free fit:       median slope = {np.median(slope):.4e}, median intercept = {np.median(intercept):.4e}")

np.save(npy / "TVAC_gainslope_l_band3_trapz_480.npy", slope)
# %%
