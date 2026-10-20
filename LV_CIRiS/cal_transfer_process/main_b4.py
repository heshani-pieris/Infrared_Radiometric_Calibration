#%%
import numpy as np
import matplotlib.pyplot as plt
from open_FITS_cube import open_FITS
from read_filter_excel import read_filter_excel
from ubol_window import read_ubol_window
from calculate_radiance import calculate_radiance
from get_DN_difference import get_DN_difference
from find_true_radiance import find_true_radiance
from plot_rad_signal_difference import plot_rad_signal_difference
from plot_rad_vs_DN import plot_rad_vs_DN
from num2array import convert2array
from calibration_coefficients import find_coefficients


#%%
#germanium window transmission curve
window_interp = read_ubol_window('../filter_functions', 'ubol_window_transmission.xlsx', 'Sheet1')
#band 4 filter response curve
spec_interp = read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7)
#band 4 filter wavelength range
lambda1 = 9e-6 #m
lambda2 = 1.5e-5 #m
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
lab1_rad_HCS_hot = calculate_radiance(spec_interp, window_interp, 59.988, lambda1, lambda2, emissivity) 

#ex: onb1_rad_HCS_hota = apparent radiance of the HCS image before LEIF at T1
onb1_rad_HCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([60.00857971783982, 59.99649461468448]), lambda1, lambda2, emissivity) 
#ex: onb1_rad_HCS_hotb = apparent radiance of the HCS image after LEIF at T1
onb1_rad_HCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([59.997986348122865, 59.90735494880546]), lambda1, lambda2, emissivity) 
#ex: onb1_rad_HCS_hot = average apparent radiance of HCS images at T1
onb1_rad_HCS_hot = (onb1_rad_HCS_hota + onb1_rad_HCS_hotb) / 2 

#ex: lab2_rad_HCS_hot = radiance of the LEIF source for second pairing with HCS (at LEIF T2)
lab2_rad_HCS_hot = calculate_radiance(spec_interp, window_interp, 39.998, lambda1, lambda2, emissivity) 

#ex: onb2_rad_HCS_hota = apparent radiance of the HCS image before LEIF at T2
onb2_rad_HCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([60.02635121803141, 59.98201563330045]), lambda1, lambda2, emissivity) 
#ex: onb2_rad_HCS_hotb = apparent radiance of the HCS image after LEIF at T2
onb2_rad_HCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([59.998508798543696, 59.982395327669906]), lambda1, lambda2, emissivity) 
#ex: onb2_rad_HCS_hot = average apparent radiance of HCS images at T2
onb2_rad_HCS_hot = (onb2_rad_HCS_hota + onb2_rad_HCS_hotb) / 2 

#same convention continues for UCS images in TVAC hot conditions
lab1_rad_UCS_hot = calculate_radiance(spec_interp, window_interp, 50.810, lambda1, lambda2, emissivity) #blackbody radiance of LEIF at temp T1 for UCS pairing

onb1_rad_UCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([50.80577366504855, 50.85008570995146]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before LEIF (at T1)
onb1_rad_UCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([50.854114077669905, 50.803934395146]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after LEIF (at T1)
onb1_rad_UCS_hot = (onb1_rad_UCS_hota + onb1_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_hot = calculate_radiance(spec_interp, window_interp, 31.999, lambda1, lambda2, emissivity) #blackbody radiance of LEIF at temp T2 for UCS pairing

onb2_rad_UCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([50.58066446569519, 50.62097260170006]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before LEIF (at T2)
onb2_rad_UCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([50.54795813106796, 50.59227017597088]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after LEIF (at T2)
onb2_rad_UCS_hot = (onb2_rad_UCS_hota + onb2_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T2


# %%
diff1_DN_HCS_hot, diff2_DN_HCS_hot, diff1_DN_UCS_hot, diff2_DN_UCS_hot = get_DN_difference(image_array_hot, 403, 480, 'hot') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
onb_rad_HCS_hot_true, onb_rad_UCS_hot_true = find_true_radiance('hot', diff1_DN_HCS_hot, diff2_DN_HCS_hot, lab1_rad_HCS_hot, lab2_rad_HCS_hot, diff1_DN_UCS_hot, diff2_DN_UCS_hot, lab1_rad_UCS_hot, lab2_rad_UCS_hot) #true radiance of onboard sources for hot TVAC test


# %%
plot_rad_signal_difference(diff1_DN_HCS_hot, diff2_DN_HCS_hot, 
                               diff1_DN_UCS_hot, diff2_DN_UCS_hot, 
                               lab1_rad_HCS_hot, lab2_rad_HCS_hot, 
                               lab1_rad_UCS_hot, lab2_rad_UCS_hot, 
                               57, 77, 'Hot')



# %%
#print('True radiance of HCS hot source:', onb_rad_HCS_hot)

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_cold = open_FITS('../fits_products', 'Cold_CIRIS_Cal_Transfer480.fits')


#%%
#calculate the blackbody radiance of the LEIF source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_cold = calculate_radiance(spec_interp, window_interp, -9.921, lambda1, lambda2, emissivity) #blackbody radiance of LEIF source at LEIF temp T1 for HCS

onb1_rad_HCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-9.913432312953539, -9.895989323546587]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-9.90761798315122, -9.90761798315122]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_cold = (onb1_rad_HCS_colda + onb1_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_cold = calculate_radiance(spec_interp, window_interp, 10.07, lambda1, lambda2, emissivity) #blackbody radiance of LEIF source at LEIF temp T2 for HCS

onb2_rad_HCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-9.912605504587155, -9.89322602168474]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-9.899865543414798, -9.88629877387605]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_cold = (onb2_rad_HCS_colda + onb2_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_cold = calculate_radiance(spec_interp, window_interp, -19.246, lambda1, lambda2, emissivity) #blackbody radiance of LEIF source at LEIF temp T1 for UCS

onb1_rad_UCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-19.291946284093754, -19.212483776795395]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-19.278134666666666, -19.198744999999995]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_cold = (onb1_rad_UCS_colda + onb1_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_cold = calculate_radiance(spec_interp, window_interp, 0.716, lambda1, lambda2, emissivity) #blackbody radiance of LEIF source at LEIF temp T2 for UCS

onb2_rad_UCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-19.21088140116764, -19.12948757297748]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-19.210545666861286, -19.127206939694716]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_cold = (onb2_rad_UCS_colda + onb2_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T2


# %%
diff1_DN_UCS_cold, diff2_DN_UCS_cold, diff1_DN_HCS_cold, diff2_DN_HCS_cold = get_DN_difference(image_array_cold, 403, 480, 'cold') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
onb_rad_UCS_cold_true, onb_rad_HCS_cold_true = find_true_radiance('cold', diff1_DN_UCS_cold, diff2_DN_UCS_cold, lab1_rad_UCS_cold, lab2_rad_UCS_cold, diff1_DN_HCS_cold, diff2_DN_HCS_cold, lab1_rad_HCS_cold, lab2_rad_HCS_cold) #true radiance of onboard sources for cold TVAC test


# %%
plot_rad_signal_difference(diff1_DN_HCS_cold, diff2_DN_HCS_cold, 
                               diff1_DN_UCS_cold, diff2_DN_UCS_cold, 
                               lab1_rad_HCS_cold, lab2_rad_HCS_cold, 
                               lab1_rad_UCS_cold, lab2_rad_UCS_cold, 
                               57, 77, 'Cold')


# %%
#print('True radiance of UCS cold source:', onb_rad_UCS_cold)

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_amb = open_FITS('../fits_products', 'Ambient_CIRIS_Cal_Transfer480.fits')


# %%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_amb = calculate_radiance(spec_interp, window_interp, 15.000, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([34.98509479751252, 34.9589143788867]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([35.0139306029579, 35.0106339576856]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_amb = (onb1_rad_HCS_amba + onb1_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_amb = calculate_radiance(spec_interp, window_interp, 34.981, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([34.98308091915669, 34.97301152737754]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([34.97905316244503, 34.96898377066587]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_amb = (onb2_rad_HCS_amba + onb2_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_amb = calculate_radiance(spec_interp, window_interp, 15.002, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([26.504603355348067, 26.546936536855696]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([26.478472622478392, 26.522775502464924]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_amb = (onb1_rad_UCS_amba + onb1_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_amb = calculate_radiance(spec_interp, window_interp, 26.487, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([26.528819581374194, 26.57312490520249]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([26.526807841055586, 26.571109805111107]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_amb = (onb2_rad_UCS_amba + onb2_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T2


#%%
diff1_DN_UCS_amb, diff2_DN_UCS_amb, diff1_DN_HCS_amb, diff2_DN_HCS_amb = get_DN_difference(image_array_amb, 403, 480, 'ambient') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
onb_rad_UCS_amb_true, onb_rad_HCS_amb_true = find_true_radiance('ambient',diff1_DN_UCS_amb, diff2_DN_UCS_amb, lab1_rad_UCS_amb, lab2_rad_UCS_amb, diff1_DN_HCS_amb, diff2_DN_HCS_amb, lab1_rad_HCS_amb, lab2_rad_HCS_amb) #true radiance of onboard sources for cold TVAC test


# %%
plot_rad_signal_difference(diff1_DN_HCS_amb, diff2_DN_HCS_amb, 
                               diff1_DN_UCS_amb, diff2_DN_UCS_amb, 
                               lab1_rad_HCS_amb, lab2_rad_HCS_amb, 
                               lab1_rad_UCS_amb, lab2_rad_UCS_amb, 
                               57, 77, 'Ambient')


# %%
#print('True radiance of UCS ambient source:', onb_rad_UCS_amb)

#========================================================================================================================================================================================================================================================================================================================================

# %%
image_array_ramp = open_FITS('../fits_products', 'RampToAmbient_CIRIS_Cal_Transfer480.fits')


# %%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_ramp = calculate_radiance(spec_interp, window_interp, 15.06, lambda1, lambda2, emissivity)

onb1_rad_HCS_rampa = calculate_radiance(spec_interp, window_interp, np.mean([15.047672656419131, 15.065169950205679]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_rampb = calculate_radiance(spec_interp, window_interp, np.mean([15.078778956484093, 15.072946525221916]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_ramp = (onb1_rad_HCS_rampa + onb1_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_ramp = calculate_radiance(spec_interp, window_interp, 35.07, lambda1, lambda2, emissivity)

onb2_rad_HCS_rampa = calculate_radiance(spec_interp, window_interp, np.mean([15.091766998700741, 15.08982243395409]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_rampb = calculate_radiance(spec_interp, window_interp, np.mean([15.128723011825969, 15.124825865248994]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_ramp = (onb2_rad_HCS_rampa + onb2_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T2


#%%
diff1_DN_HCS_ramp, diff2_DN_HCS_ramp, = get_DN_difference(image_array_ramp, 403, 480, 'ramp') #DN differences for HCS at temps T1 and T2 for ramp TVAC test


# %%
onb_rad_HCS_ramp_true = find_true_radiance('Ramp', diff1_DN_HCS_ramp, diff2_DN_HCS_ramp, lab1_rad_HCS_ramp, lab2_rad_HCS_ramp, np.nan, np.nan, np.nan, np.nan) #true radiance of HCS for ramp TVAC test


#%%
slope_HCS_ramp = (lab2_rad_HCS_ramp - lab1_rad_HCS_ramp) / (np.mean(diff2_DN_HCS_ramp[300:340, 57:77]) - np.mean(diff1_DN_HCS_ramp[300:340, 57:77]))
intercept_HCS_ramp = lab2_rad_HCS_ramp - (slope_HCS_ramp * np.mean(diff2_DN_HCS_ramp[300:340, 57:77]))

plt.figure(figsize=(8,6))

plt.plot([np.mean(diff1_DN_HCS_ramp[300:340, 57:77]), np.mean(diff2_DN_HCS_ramp[300:340, 57:77])], [lab1_rad_HCS_ramp, lab2_rad_HCS_ramp], color='red', linestyle='--', marker='o', label='HCS Calibration Transfer')
plt.scatter(0, intercept_HCS_ramp, color='red', marker='^', s=100, label='Transferred HCS')
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.xlabel('Signal Difference (DN)', fontsize=13)

plt.title('HCS Transfer from Rampt-to-Ambient TVAC Test')
plt.legend()
plt.show()


#%%
lab1_DN_HCS_ramp = image_array_ramp[2][:, 403:480] #science image DN for HCS at temp T1
lab2_DN_HCS_ramp = image_array_ramp[7][:, 403:480] #science image DN for HCS at temp T2

onb1_DN_HCS_ramp = (image_array_ramp[1][:, 403:480] + image_array_ramp[4][:, 403:480]) / 2 #average of HCS image DN at temp T1 taken immediately before and after the science image
onb2_DN_HCS_ramp = (image_array_ramp[6][:, 403:480] + image_array_ramp[9][:, 403:480]) / 2 #average of HCS image DN at temp T2 taken immediately before and after the science image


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
true_rad_UCS_array = np.array((onb_rad_UCS_amb_true, onb_rad_UCS_amb_true, onb_rad_UCS_cold_true, onb_rad_UCS_cold_true, onb_rad_UCS_hot_true, onb_rad_UCS_hot_true))


#%%
a_UCS, b_UCS, c_UCS = find_coefficients(app_rad_UCS_array, true_rad_UCS_array) #coefficients of master calibration transfer curve for UCS
#print(slope_UCS)


#%%
#save the pixel-wise slope and intercept values for UCS as .npy files
np.save('../npy_products/UCS_amap_lv_band4_480.npy', a_UCS)
np.save('../npy_products/UCS_bmap_lv_band4_480.npy', b_UCS)
np.save('../npy_products/UCS_cmap_lv_band4_480.npy', c_UCS)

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
true_rad_HCS_array = np.array((onb_rad_HCS_amb_true, onb_rad_HCS_amb_true, onb_rad_HCS_cold_true, onb_rad_HCS_cold_true, onb_rad_HCS_hot_true, onb_rad_HCS_hot_true, onb_rad_HCS_ramp_true, onb_rad_HCS_ramp_true))


#%%
a_HCS, b_HCS, c_HCS = find_coefficients(app_rad_HCS_array, true_rad_HCS_array) #coefficients of master calibration transfer curve for HCS


#%%
plt.pcolormesh(a_HCS, cmap='rainbow')
plt.colorbar()


#%%
plt.pcolormesh(c_HCS, cmap='rainbow')
plt.colorbar()



#%%
#save the pixel-wise slope and intercept values for HCS as .npy files
np.save('../npy_products/HCS_amap_lv_band4_480.npy', a_HCS)
np.save('../npy_products/HCS_bmap_lv_band4_480.npy', b_HCS)
np.save('../npy_products/HCS_cmap_lv_band4_480.npy', c_HCS)

#print(np.shape(app_rad_HCS_array)) #should be (6, 640, 48)


# %%
def get_mean(array):
    
    slice_mean = np.mean(array[:, 57:77])
    
    return(slice_mean)


#%%
app_rad_HCS = app_rad_HCS_nums
true_rad_HCS = np.array((get_mean(onb_rad_HCS_amb_true), get_mean(onb_rad_HCS_amb_true), get_mean(onb_rad_HCS_cold_true), get_mean(onb_rad_HCS_cold_true), get_mean(onb_rad_HCS_hot_true), get_mean(onb_rad_HCS_hot_true), get_mean(onb_rad_HCS_ramp_true), get_mean(onb_rad_HCS_ramp_true)))

idx_HCS = np.argsort(app_rad_HCS)
app_rad_HCS = app_rad_HCS[idx_HCS]
true_rad_HCS = true_rad_HCS[idx_HCS]

app_rad_UCS = app_rad_UCS_nums
true_rad_UCS = np.array((get_mean(onb_rad_UCS_amb_true), get_mean(onb_rad_UCS_amb_true), get_mean(onb_rad_UCS_cold_true), get_mean(onb_rad_UCS_cold_true), get_mean(onb_rad_UCS_hot_true), get_mean(onb_rad_UCS_hot_true)))

idx_UCS = np.argsort(app_rad_UCS)
app_rad_UCS = app_rad_UCS[idx_UCS]
true_rad_UCS = true_rad_UCS[idx_UCS]

true_rad_HCS_fromfit = get_mean(a_HCS) * app_rad_HCS**2 + get_mean(b_HCS) * app_rad_HCS + get_mean(c_HCS)
true_rad_UCS_fromfit = get_mean(a_UCS) * app_rad_UCS**2 + get_mean(b_UCS) * app_rad_UCS + get_mean(c_UCS)


plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(app_rad_HCS, true_rad_HCS, color='red', marker='o', s=100, label='External Blackbody for HCS')
plt.plot(app_rad_HCS, true_rad_HCS_fromfit, 'b:')

# Plot UCS points
plt.scatter(app_rad_UCS, true_rad_UCS, color='blue', marker='o', s=100, label='HCS Transferred Radiance')
plt.plot(app_rad_UCS, true_rad_UCS_fromfit, 'g:')

plt.text(
    30,
    25,
    f"y$_{{HCS}}$ = {get_mean(a_HCS):.6f}x$_{{HCS}}$$^2$ + {get_mean(b_HCS):.6f}x$_{{HCS}}$ + {get_mean(c_HCS):.6f}",
    fontsize=12,
    color="red",
    bbox=dict(facecolor="white", alpha=0.5),
)

plt.text(
    25,
    30,
    f"y$_{{UCS}}$ = {get_mean(a_UCS):.6f}x$_{{UCS}}$$^2$ + {get_mean(b_UCS):.6f}x$_{{UCS}}$ + {get_mean(c_UCS):.6f}",
    fontsize=12,
    color="blue",
    bbox=dict(facecolor="white", alpha=0.5),
)

plt.xlabel('Apparent Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.ylabel('Transferred Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.title('Final Calibration Transfer Equations for HCS & UCS Band 1')

plt.show()
# %%
