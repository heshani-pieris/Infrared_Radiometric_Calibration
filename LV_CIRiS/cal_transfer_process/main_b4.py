#%%
import numpy as np
import matplotlib.pyplot as plt
from open_FITS import open_FITS
from read_filter_excel import read_filter_excel
from calculate_radiance import calculate_radiance
from get_DN_difference import get_DN_difference
from find_true_radiance import find_true_radiance
from convert2array import convert2array
from find_coefficients import find_coefficients


#%%
#band 4 filter response curve
filt, wl_um = read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7)

#LEIF and onboard calibration source emissivity
emissivity = 0.9981


#%%
#open the FITS files for the hot TVAC test
image_array_hot = open_FITS('../fits_products', 'Hot_CIRIS_Cal_Transfer480.fits')


#%%
#calculate the blackbody radiance of the LEIF source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances
#then take average of the onboard source images before and after the LEIF image to get final apparent radiance for one pairing
#naming convention: lab = LEIF source, onb = onboard source, HCS = hot calibration source, UCS = uncooled calibration source
#temperatures have been hard coded based on the temperature readings from the TVAC test data files


#ex: lab1_rad_HCS_hot = radiance of the LEIF source for first pairing with HCS (at LEIF T1)
lab1_rad_HCS_hot = calculate_radiance(wl_um, filt, 59.988, emissivity) 

#ex: onb1_rad_HCS_hota = apparent radiance of the HCS image before LEIF at T1
onb1_rad_HCS_hota = calculate_radiance(wl_um, filt, np.mean([60.00857971783982, 59.99649461468448]), emissivity) 
#ex: onb1_rad_HCS_hotb = apparent radiance of the HCS image after LEIF at T1
onb1_rad_HCS_hotb = calculate_radiance(wl_um, filt, np.mean([59.997986348122865, 59.90735494880546]), emissivity) 
#ex: onb1_rad_HCS_hot = average apparent radiance of HCS images at T1
onb1_rad_HCS_hot = (onb1_rad_HCS_hota + onb1_rad_HCS_hotb) / 2 

#ex: lab2_rad_HCS_hot = radiance of the LEIF source for second pairing with HCS (at LEIF T2)
lab2_rad_HCS_hot = calculate_radiance(wl_um, filt, 39.998, emissivity) 

#ex: onb2_rad_HCS_hota = apparent radiance of the HCS image before LEIF at T2
onb2_rad_HCS_hota = calculate_radiance(wl_um, filt, np.mean([60.02635121803141, 59.98201563330045]), emissivity) 
#ex: onb2_rad_HCS_hotb = apparent radiance of the HCS image after LEIF at T2
onb2_rad_HCS_hotb = calculate_radiance(wl_um, filt, np.mean([59.998508798543696, 59.982395327669906]), emissivity) 
#ex: onb2_rad_HCS_hot = average apparent radiance of HCS images at T2
onb2_rad_HCS_hot = (onb2_rad_HCS_hota + onb2_rad_HCS_hotb) / 2 

#same convention continues for UCS images in TVAC hot conditions
lab1_rad_UCS_hot = calculate_radiance(wl_um, filt, 50.810, emissivity) #blackbody radiance of LEIF at temp T1 for UCS pairing

onb1_rad_UCS_hota = calculate_radiance(wl_um, filt, np.mean([50.80577366504855, 50.85008570995146]), emissivity) #apparent radiance of UCS image before LEIF (at T1)
onb1_rad_UCS_hotb = calculate_radiance(wl_um, filt, np.mean([50.854114077669905, 50.803934395146]), emissivity) #apparent radiance of UCS image after LEIF (at T1)
onb1_rad_UCS_hot = (onb1_rad_UCS_hota + onb1_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_hot = calculate_radiance(wl_um, filt, 31.999, emissivity) #blackbody radiance of LEIF at temp T2 for UCS pairing

onb2_rad_UCS_hota = calculate_radiance(wl_um, filt, np.mean([50.58066446569519, 50.62097260170006]), emissivity) #apparent radiance of UCS image before LEIF (at T2)
onb2_rad_UCS_hotb = calculate_radiance(wl_um, filt, np.mean([50.54795813106796, 50.59227017597088]), emissivity) #apparent radiance of UCS image after LEIF (at T2)
onb2_rad_UCS_hot = (onb2_rad_UCS_hota + onb2_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T2


# %%
diff1_DN_HCS_hot, diff2_DN_HCS_hot, diff1_DN_UCS_hot, diff2_DN_UCS_hot = get_DN_difference(image_array_hot, 403, 480, 'hot') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
hot_HCS_transferred_diff1 = lab1_rad_HCS_hot - ((lab2_rad_HCS_hot - lab1_rad_HCS_hot) / (diff2_DN_HCS_hot - diff1_DN_HCS_hot)) * diff1_DN_HCS_hot
hot_HCS_transferred_diff2 = lab2_rad_HCS_hot - ((lab2_rad_HCS_hot - lab1_rad_HCS_hot) / (diff2_DN_HCS_hot - diff1_DN_HCS_hot)) * diff2_DN_HCS_hot

hot_UCS_transferred_diff1 = lab1_rad_UCS_hot - ((lab2_rad_UCS_hot - lab1_rad_UCS_hot) / (diff2_DN_UCS_hot - diff1_DN_UCS_hot)) * diff1_DN_UCS_hot
hot_UCS_transferred_diff2 = lab2_rad_UCS_hot - ((lab2_rad_UCS_hot - lab1_rad_UCS_hot) / (diff2_DN_UCS_hot - diff1_DN_UCS_hot)) * diff2_DN_UCS_hot


# %%
#print('True radiance of HCS hot source:', onb_rad_HCS_hot)

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_cold = open_FITS('../fits_products', 'Cold_CIRIS_Cal_Transfer480.fits')


#%%
#calculate the blackbody radiance of the LEIF source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_cold = calculate_radiance(wl_um, filt, -9.921, emissivity) #blackbody radiance of LEIF source at LEIF temp T1 for HCS

onb1_rad_HCS_colda = calculate_radiance(wl_um, filt, np.mean([-9.913432312953539, -9.895989323546587]), emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_coldb = calculate_radiance(wl_um, filt, np.mean([-9.90761798315122, -9.90761798315122]), emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_cold = (onb1_rad_HCS_colda + onb1_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_cold = calculate_radiance(wl_um, filt, 10.07, emissivity) #blackbody radiance of LEIF source at LEIF temp T2 for HCS

onb2_rad_HCS_colda = calculate_radiance(wl_um, filt, np.mean([-9.912605504587155, -9.89322602168474]), emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_coldb = calculate_radiance(wl_um, filt, np.mean([-9.899865543414798, -9.88629877387605]), emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_cold = (onb2_rad_HCS_colda + onb2_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_cold = calculate_radiance(wl_um, filt, -19.246, emissivity) #blackbody radiance of LEIF source at LEIF temp T1 for UCS

onb1_rad_UCS_colda = calculate_radiance(wl_um, filt, np.mean([-19.291946284093754, -19.212483776795395]), emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_coldb = calculate_radiance(wl_um, filt, np.mean([-19.278134666666666, -19.198744999999995]), emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_cold = (onb1_rad_UCS_colda + onb1_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_cold = calculate_radiance(wl_um, filt, 0.716, emissivity) #blackbody radiance of LEIF source at LEIF temp T2 for UCS

onb2_rad_UCS_colda = calculate_radiance(wl_um, filt, np.mean([-19.21088140116764, -19.12948757297748]), emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_coldb = calculate_radiance(wl_um, filt, np.mean([-19.210545666861286, -19.127206939694716]), emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_cold = (onb2_rad_UCS_colda + onb2_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T2


# %%
diff1_DN_UCS_cold, diff2_DN_UCS_cold, diff1_DN_HCS_cold, diff2_DN_HCS_cold = get_DN_difference(image_array_cold, 403, 480, 'cold') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
cold_HCS_transferred_diff1 = lab1_rad_HCS_cold - ((lab2_rad_HCS_cold - lab1_rad_HCS_cold) / (diff2_DN_HCS_cold - diff1_DN_HCS_cold)) * diff1_DN_HCS_cold
cold_HCS_transferred_diff2 = lab2_rad_HCS_cold - ((lab2_rad_HCS_cold - lab1_rad_HCS_cold) / (diff2_DN_HCS_cold - diff1_DN_HCS_cold)) * diff2_DN_HCS_cold

cold_UCS_transferred_diff1 = lab1_rad_UCS_cold - ((lab2_rad_UCS_cold - lab1_rad_UCS_cold) / (diff2_DN_UCS_cold - diff1_DN_UCS_cold)) * diff1_DN_UCS_cold
cold_UCS_transferred_diff2 = lab2_rad_UCS_cold - ((lab2_rad_UCS_cold - lab1_rad_UCS_cold) / (diff2_DN_UCS_cold - diff1_DN_UCS_cold)) * diff2_DN_UCS_cold


# %%
#print('True radiance of UCS cold source:', onb_rad_UCS_cold)

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_amb = open_FITS('../fits_products', 'Ambient_CIRIS_Cal_Transfer480.fits')


# %%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_amb = calculate_radiance(wl_um, filt, 15.000, emissivity) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_amba = calculate_radiance(wl_um, filt, np.mean([34.98509479751252, 34.9589143788867]), emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_ambb = calculate_radiance(wl_um, filt, np.mean([35.0139306029579, 35.0106339576856]), emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_amb = (onb1_rad_HCS_amba + onb1_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_amb = calculate_radiance(wl_um, filt, 34.981, emissivity) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_amba = calculate_radiance(wl_um, filt, np.mean([34.98308091915669, 34.97301152737754]), emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_ambb = calculate_radiance(wl_um, filt, np.mean([34.97905316244503, 34.96898377066587]), emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_amb = (onb2_rad_HCS_amba + onb2_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_amb = calculate_radiance(wl_um, filt, 15.002, emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_amba = calculate_radiance(wl_um, filt, np.mean([26.504603355348067, 26.546936536855696]), emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_ambb = calculate_radiance(wl_um, filt, np.mean([26.478472622478392, 26.522775502464924]), emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_amb = (onb1_rad_UCS_amba + onb1_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_amb = calculate_radiance(wl_um, filt, 26.487, emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_amba = calculate_radiance(wl_um, filt, np.mean([26.528819581374194, 26.57312490520249]), emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_ambb = calculate_radiance(wl_um, filt, np.mean([26.526807841055586, 26.571109805111107]), emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_amb = (onb2_rad_UCS_amba + onb2_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T2


#%%
diff1_DN_UCS_amb, diff2_DN_UCS_amb, diff1_DN_HCS_amb, diff2_DN_HCS_amb = get_DN_difference(image_array_amb, 403, 480, 'ambient') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
amb_HCS_transferred_diff1 = lab1_rad_HCS_amb - ((lab2_rad_HCS_amb - lab1_rad_HCS_amb) / (diff2_DN_HCS_amb - diff1_DN_HCS_amb)) * diff1_DN_HCS_amb
amb_HCS_transferred_diff2 = lab2_rad_HCS_amb - ((lab2_rad_HCS_amb - lab1_rad_HCS_amb) / (diff2_DN_HCS_amb - diff1_DN_HCS_amb)) * diff2_DN_HCS_amb

amb_UCS_transferred_diff1 = lab1_rad_UCS_amb - ((lab2_rad_UCS_amb - lab1_rad_UCS_amb) / (diff2_DN_UCS_amb - diff1_DN_UCS_amb)) * diff1_DN_UCS_amb
amb_UCS_transferred_diff2 = lab2_rad_UCS_amb - ((lab2_rad_UCS_amb - lab1_rad_UCS_amb) / (diff2_DN_UCS_amb - diff1_DN_UCS_amb)) * diff2_DN_UCS_amb


# %%
#print('True radiance of UCS ambient source:', onb_rad_UCS_amb)

#========================================================================================================================================================================================================================================================================================================================================

# %%
image_array_ramp = open_FITS('../fits_products', 'RampToAmbient_CIRIS_Cal_Transfer480.fits')


# %%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_ramp = calculate_radiance(wl_um, filt, 15.06, emissivity)

onb1_rad_HCS_rampa = calculate_radiance(wl_um, filt, np.mean([15.047672656419131, 15.065169950205679]), emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_rampb = calculate_radiance(wl_um, filt, np.mean([15.078778956484093, 15.072946525221916]), emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_ramp = (onb1_rad_HCS_rampa + onb1_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_ramp = calculate_radiance(wl_um, filt, 35.07, emissivity)

onb2_rad_HCS_rampa = calculate_radiance(wl_um, filt, np.mean([15.091766998700741, 15.08982243395409]), emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_rampb = calculate_radiance(wl_um, filt, np.mean([15.128723011825969, 15.124825865248994]), emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_ramp = (onb2_rad_HCS_rampa + onb2_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T2


#%%
diff1_DN_HCS_ramp, diff2_DN_HCS_ramp, = get_DN_difference(image_array_ramp, 403, 480, 'ramp') #DN differences for HCS at temps T1 and T2 for ramp TVAC test


# %%
ramp_HCS_transferred_diff1 = lab1_rad_HCS_ramp - ((lab2_rad_HCS_ramp - lab1_rad_HCS_ramp) / (diff2_DN_HCS_ramp - diff1_DN_HCS_ramp)) * diff1_DN_HCS_ramp
ramp_HCS_transferred_diff2 = lab2_rad_HCS_ramp - ((lab2_rad_HCS_ramp - lab1_rad_HCS_ramp) / (diff2_DN_HCS_ramp - diff1_DN_HCS_ramp)) * diff2_DN_HCS_ramp


#========================================================================================================================================================================================================================================================================================================================================

#%%

band4_shape = (640, 77)

#collect the apparent radiance values for UCS (x-axis) into one array
app_rad_UCS_nums = np.array((onb1_rad_UCS_amb, onb2_rad_UCS_amb, onb1_rad_UCS_cold, onb2_rad_UCS_cold, onb1_rad_UCS_hot, onb2_rad_UCS_hot))

#convert the singular values to 2D arrays of the repeated value
app_rad_UCS_arrays = []

for num in app_rad_UCS_nums:

    array = convert2array(num, band4_shape)

    app_rad_UCS_arrays.append(array)

app_rad_UCS_array = np.array(app_rad_UCS_arrays)
#print(np.shape(app_rad_UCS_array)) #should be (6, 640, 48)


#%%
#collect the true radiance arrays for UCS (y-axis) into one array
true_rad_UCS_array = np.array((amb_UCS_transferred_diff1, amb_UCS_transferred_diff2, cold_UCS_transferred_diff1, cold_UCS_transferred_diff2, hot_UCS_transferred_diff1, hot_UCS_transferred_diff2))


#%%
slope_map_UCS, intcpt_map_UCS = find_coefficients(app_rad_UCS_array, true_rad_UCS_array) #slope of master calibration transfer curve for UCS
#print(slope_UCS)


#%%
#save the pixel-wise slope and intercept values for UCS as .npy files
#np.save('../npy_products/UCS_slope_lv_band4_480_trapz.npy', slope_map_UCS)
#np.save('../npy_products/UCS_intercept_lv_band4_480_trapz.npy', intcpt_map_UCS)
#np.save('../npy_products/UCS_cmap_lv_band4_480.npy', c_UCS)

#=========================================================================================================================================================================================================================================================================================================================================

#%%
#collect the apparent radiance values for UCS (x-axis) into one array
app_rad_HCS_nums = np.array((onb1_rad_HCS_amb, onb2_rad_HCS_amb, onb1_rad_HCS_cold, onb2_rad_HCS_cold, onb1_rad_HCS_hot, onb2_rad_HCS_hot, onb1_rad_HCS_ramp, onb2_rad_HCS_ramp))


#%%
#convert the singular values to 2D arrays of the repeated value
app_rad_HCS_arrays = []

for num1 in app_rad_HCS_nums:

    array1 = convert2array(num1, band4_shape)

    app_rad_HCS_arrays.append(array1)

app_rad_HCS_array = np.array(app_rad_HCS_arrays)


#%%
#collect the true radiance arrays for HCS (y-axis) into one array
true_rad_HCS_array = np.array((amb_HCS_transferred_diff1, amb_HCS_transferred_diff2, cold_HCS_transferred_diff1, cold_HCS_transferred_diff2, hot_HCS_transferred_diff1, hot_HCS_transferred_diff2, ramp_HCS_transferred_diff1, ramp_HCS_transferred_diff2))


#%%
slope_map_HCS, intcpt_map_HCS = find_coefficients(app_rad_HCS_array, true_rad_HCS_array) #slope of master calibration transfer curve for HCS


#%%
#save the pixel-wise slope and intercept values for HCS as .npy files
#np.save('../npy_products/HCS_slope_lv_band4_480_trapz.npy', slope_map_HCS)
#np.save('../npy_products/HCS_intercept_lv_band4_480_trapz.npy', intcpt_map_HCS)
#np.save('../npy_products/HCS_cmap_lv_band4_480.npy', c_HCS)

#print(np.shape(app_rad_HCS_array)) #should be (6, 640, 48)


#%%
def get_mean(array):
    
    slice_mean = np.mean(array[:, 57:77])
    
    return(slice_mean)


#%%
# 1. Aligning/sorting data (Assuming length matches 8 for HCS and 6 for UCS)
app_rad_HCS = app_rad_HCS_nums
true_rad_HCS = np.array((get_mean(amb_HCS_transferred_diff1), get_mean(amb_HCS_transferred_diff2), get_mean(cold_HCS_transferred_diff1), get_mean(cold_HCS_transferred_diff2), get_mean(hot_HCS_transferred_diff1), get_mean(hot_HCS_transferred_diff2), get_mean(ramp_HCS_transferred_diff1), get_mean(ramp_HCS_transferred_diff2)))

idx_HCS = np.argsort(app_rad_HCS)
app_rad_HCS = app_rad_HCS[idx_HCS]
true_rad_HCS = true_rad_HCS[idx_HCS]

app_rad_UCS = app_rad_UCS_nums
true_rad_UCS = np.array((get_mean(amb_UCS_transferred_diff1), get_mean(amb_UCS_transferred_diff2), get_mean(cold_UCS_transferred_diff1), get_mean(cold_UCS_transferred_diff2), get_mean(hot_UCS_transferred_diff1), get_mean(hot_UCS_transferred_diff2)))

idx_UCS = np.argsort(app_rad_UCS)
app_rad_UCS = app_rad_UCS[idx_UCS]
true_rad_UCS = true_rad_UCS[idx_UCS]


#%%
plt.figure(figsize=(8, 6))

coeffs_HCS = np.polyfit(app_rad_HCS, true_rad_HCS, 1) 
coeffs_UCS = np.polyfit(app_rad_UCS, true_rad_UCS, 1) 

y_fit_HCS = np.polyval(coeffs_HCS, app_rad_HCS)
y_fit_UCS = np.polyval(coeffs_UCS, app_rad_UCS)

# Plot HCS points & fit
plt.scatter(app_rad_HCS, true_rad_HCS, color='blue', marker='o', s=100, label='External Blackbody for HCS')
plt.plot(app_rad_HCS, y_fit_HCS, 'b:')

# Plot UCS points & fit
plt.scatter(app_rad_UCS, true_rad_UCS, color='green', marker='o', s=100, label='HCS Transferred Radiance')
plt.plot(app_rad_UCS, y_fit_UCS, 'g:')

# Dynamic text placement using axis-relative coordinates (top-left corner)
ax = plt.gca()
plt.text(0.05, 0.90, f'y$_{{HCS}}$ = {coeffs_HCS[0]:.6f}x$_{{HCS}}$ + {coeffs_HCS[1]:.6f}', 
         fontsize=11, color='blue', bbox=dict(facecolor='white', alpha=0.5), transform=ax.transAxes)

plt.text(0.05, 0.82, f'y$_{{UCS}}$ = {coeffs_UCS[0]:.6f}x$_{{UCS}}$ + {coeffs_UCS[1]:.6f}', 
         fontsize=11, color='green', bbox=dict(facecolor='white', alpha=0.5), transform=ax.transAxes)

plt.xlabel('Apparent Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.ylabel('Transferred Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.title('Final Calibration Transfer Equations for HCS & UCS Band 4')
plt.legend(loc='lower right') # added legend to display scatter/plot labels

plt.show()
# %%
