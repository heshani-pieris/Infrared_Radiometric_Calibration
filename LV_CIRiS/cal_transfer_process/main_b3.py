#%%
import numpy as np
import matplotlib.pyplot as plt
from open_FITS_cube import open_FITS
from read_filter_excel import read_filter_excel
from ubol_window import read_ubol_window
from calculate_radiance import calculate_radiance
from get_DN_difference import get_DN_difference
from find_true_radiance import find_true_radiance
from num2array import convert2array
from calibration_coefficients import find_coefficients


#%%
window_interp = read_ubol_window('../filter_functions', 'ubol_window_transmission.xlsx', 'Sheet1')
spec_interp = read_filter_excel('../filter_functions', 'Band3_LV-CIRIS.xlsx', '26', 9)
lambda1 = 7e-6 #m
lambda2 = 8.6e-6 #m
emissivity = 0.9981


#%%
image_array_hot = open_FITS('../fits_products', 'Hot_CIRIS_Cal_Transfer480.fits')


#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_hot = calculate_radiance(spec_interp, lambda x: 1, 59.988, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([60.00857971783982, 59.99649461468448]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1) 
onb1_rad_HCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([59.997986348122865, 59.90735494880546]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_hot = (onb1_rad_HCS_hota + onb1_rad_HCS_hotb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_hot = calculate_radiance(spec_interp, lambda x: 1, 39.998, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([60.02635121803141, 59.98201563330045]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([59.998508798543696, 59.982395327669906]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_hot = (onb2_rad_HCS_hota + onb2_rad_HCS_hotb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_hot = calculate_radiance(spec_interp, lambda x: 1, 50.810, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([50.80577366504855, 50.85008570995146]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([50.854114077669905, 50.803934395146]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_hot = (onb1_rad_UCS_hota + onb1_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_hot = calculate_radiance(spec_interp, lambda x: 1, 31.999, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_hota = calculate_radiance(spec_interp, window_interp, np.mean([50.58066446569519, 50.62097260170006]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_hotb = calculate_radiance(spec_interp, window_interp, np.mean([50.54795813106796, 50.59227017597088]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_hot = (onb2_rad_UCS_hota + onb2_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T2


# %%
diff1_DN_HCS_hot, diff2_DN_HCS_hot, diff1_DN_UCS_hot, diff2_DN_UCS_hot = get_DN_difference(image_array_hot, 240, 403, 'hot') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
onb_rad_HCS_hot, onb_rad_UCS_hot = find_true_radiance('hot',diff1_DN_HCS_hot, diff2_DN_HCS_hot, lab1_rad_HCS_hot, lab2_rad_HCS_hot, diff1_DN_UCS_hot, diff2_DN_UCS_hot, lab1_rad_UCS_hot, lab2_rad_UCS_hot) #true radiance of onboard sources for hot TVAC test

# %%
#print('True radiance of HCS hot source:', onb_rad_HCS_hot)

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_cold = open_FITS('../fits_products', 'Cold_CIRIS_Cal_Transfer480.fits')


#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_cold = calculate_radiance(spec_interp, lambda x: 1, -9.921, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-9.913432312953539, -9.895989323546587]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-9.90761798315122, -9.90761798315122]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_cold = (onb1_rad_HCS_colda + onb1_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_cold = calculate_radiance(spec_interp, lambda x: 1, 10.07, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-9.912605504587155, -9.89322602168474]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-9.899865543414798, -9.88629877387605]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_cold = (onb2_rad_HCS_colda + onb2_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_cold = calculate_radiance(spec_interp, lambda x: 1, -19.246, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-19.291946284093754, -19.212483776795395]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-19.278134666666666, -19.198744999999995]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_cold = (onb1_rad_UCS_colda + onb1_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_cold = calculate_radiance(spec_interp, lambda x: 1, 0.716, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_colda = calculate_radiance(spec_interp, window_interp, np.mean([-19.21088140116764, -19.12948757297748]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_coldb = calculate_radiance(spec_interp, window_interp, np.mean([-19.210545666861286, -19.127206939694716]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_cold = (onb2_rad_UCS_colda + onb2_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T2



# %%
diff1_DN_UCS_cold, diff2_DN_UCS_cold, diff1_DN_HCS_cold, diff2_DN_HCS_cold = get_DN_difference(image_array_cold, 240, 403, 'cold') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
onb_rad_UCS_cold, onb_rad_HCS_cold = find_true_radiance('cold', diff1_DN_UCS_cold, diff2_DN_UCS_cold, lab1_rad_UCS_cold, lab2_rad_UCS_cold, diff1_DN_HCS_cold, diff2_DN_HCS_cold, lab1_rad_HCS_cold, lab2_rad_HCS_cold) #true radiance of onboard sources for cold TVAC test

# %%
#print('True radiance of UCS cold source:', onb_rad_UCS_cold)

#========================================================================================================================================================================================================================================================================================================================================

#%%
image_array_amb = open_FITS('../fits_products', 'Ambient_CIRIS_Cal_Transfer480.fits')


# %%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_amb = calculate_radiance(spec_interp, lambda x: 1, 15.000, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([34.98509479751252, 34.9589143788867]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([35.0139306029579, 35.0106339576856]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_amb = (onb1_rad_HCS_amba + onb1_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_amb = calculate_radiance(spec_interp, lambda x: 1, 34.981, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for HCS 

onb2_rad_HCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([34.98308091915669, 34.97301152737754]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([34.97905316244503, 34.96898377066587]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_amb = (onb2_rad_HCS_amba + onb2_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_amb = calculate_radiance(spec_interp, lambda x: 1, 15.002, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([26.504603355348067, 26.546936536855696]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([26.478472622478392, 26.522775502464924]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_amb = (onb1_rad_UCS_amba + onb1_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_amb = calculate_radiance(spec_interp, lambda x: 1, 26.487, lambda1, lambda2, emissivity) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_amba = calculate_radiance(spec_interp, window_interp, np.mean([26.528819581374194, 26.57312490520249]), lambda1, lambda2, emissivity) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_ambb = calculate_radiance(spec_interp, window_interp, np.mean([26.526807841055586, 26.571109805111107]), lambda1, lambda2, emissivity) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_amb = (onb2_rad_UCS_amba + onb2_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T2


#%%
diff1_DN_UCS_amb, diff2_DN_UCS_amb, diff1_DN_HCS_amb, diff2_DN_HCS_amb = get_DN_difference(image_array_amb, 240, 403, 'ambient') #DN differences for HCS and UCS at temps T1 and T2 for hot TVAC test


# %%
onb_rad_UCS_amb, onb_rad_HCS_amb = find_true_radiance('ambient',diff1_DN_UCS_amb, diff2_DN_UCS_amb, lab1_rad_UCS_amb, lab2_rad_UCS_amb, diff1_DN_HCS_amb, diff2_DN_HCS_amb, lab1_rad_HCS_amb, lab2_rad_HCS_amb) #true radiance of onboard sources for cold TVAC test


# %%
#print('True radiance of UCS ambient source:', onb_rad_UCS_amb)

#========================================================================================================================================================================================================================================================================================================================================

# %%
image_array_ramp = open_FITS('../fits_products', 'RampToAmbient_CIRIS_Cal_Transfer480.fits')


# %%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_ramp = calculate_radiance(spec_interp, lambda x: 1, 15.06, lambda1, lambda2, emissivity)

onb1_rad_HCS_rampa = calculate_radiance(spec_interp, window_interp, np.mean([15.047672656419131, 15.065169950205679]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_rampb = calculate_radiance(spec_interp, window_interp, np.mean([15.078778956484093, 15.072946525221916]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_ramp = (onb1_rad_HCS_rampa + onb1_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_ramp = calculate_radiance(spec_interp, lambda x: 1, 35.07, lambda1, lambda2, emissivity)

onb2_rad_HCS_rampa = calculate_radiance(spec_interp, window_interp, np.mean([15.091766998700741, 15.08982243395409]), lambda1, lambda2, emissivity) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_rampb = calculate_radiance(spec_interp, window_interp, np.mean([15.128723011825969, 15.124825865248994]), lambda1, lambda2, emissivity) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_ramp = (onb2_rad_HCS_rampa + onb2_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T2


#%%
diff1_DN_HCS_ramp, diff2_DN_HCS_ramp, = get_DN_difference(image_array_ramp, 240, 403, 'ramp') #DN differences for HCS at temps T1 and T2 for ramp TVAC test


# %%
onb_rad_HCS_ramp = find_true_radiance('Ramp', diff1_DN_HCS_ramp, diff2_DN_HCS_ramp, lab1_rad_HCS_ramp, lab2_rad_HCS_ramp, np.nan, np.nan, np.nan, np.nan) #true radiance of HCS for ramp TVAC test

#print(np.shape(onb_rad_HCS_ramp))
# %%
#print('True radiance of HCS ramp source:', onb_rad_HCS_ramp)

#========================================================================================================================================================================================================================================================================================================================================

#%%

band3_shape = (640, 163)

#collect the apparent radiance values for UCS (x-axis) into one array
app_rad_UCS_nums = np.array((onb1_rad_UCS_amb, onb2_rad_UCS_amb, onb1_rad_UCS_cold, onb2_rad_UCS_cold, onb1_rad_UCS_hot, onb2_rad_UCS_hot))

#convert the singular values to 2D arrays of the repeated value

app_rad_UCS_arrays = []

for num in app_rad_UCS_nums:

    array = convert2array(num, band3_shape)

    app_rad_UCS_arrays.append(array)

app_rad_UCS_array = np.array(app_rad_UCS_arrays)
#print(np.shape(app_rad_UCS_array)) #should be (6, 640, 48)


#%%
#collect the true radiance arrays for UCS (y-axis) into one array
true_rad_UCS_array = np.array((onb_rad_UCS_amb, onb_rad_UCS_amb, onb_rad_UCS_cold, onb_rad_UCS_cold, onb_rad_UCS_hot, onb_rad_UCS_hot))


#%%
slope_UCS, intercept_UCS = find_coefficients(app_rad_UCS_array, true_rad_UCS_array) #slope of master calibration transfer curve for UCS
#print(slope_UCS)


#%%
#save the pixel-wise slope and intercept values for UCS as .npy files
np.save('../npy_products/UCS_slope_lv_band3_480.npy', slope_UCS)
np.save('../npy_products/UCS_intercept_lv_band3_480.npy', intercept_UCS)

#=========================================================================================================================================================================================================================================================================================================================================

#%%
#collect the apparent radiance values for UCS (x-axis) into one array
app_rad_HCS_nums = np.array((onb1_rad_HCS_amb, onb2_rad_HCS_amb, onb1_rad_HCS_cold, onb2_rad_HCS_cold, onb1_rad_HCS_hot, onb2_rad_HCS_hot, onb1_rad_HCS_ramp, onb2_rad_HCS_ramp))


#%%
#convert the singular values to 2D arrays of the repeated value

app_rad_HCS_arrays = []

for num1 in app_rad_HCS_nums:

    array1 = convert2array(num1, band3_shape)

    app_rad_HCS_arrays.append(array1)

app_rad_HCS_array = np.array(app_rad_HCS_arrays)


#%%
#collect the true radiance arrays for HCS (y-axis) into one array
true_rad_HCS_array = np.array((onb_rad_HCS_amb, onb_rad_HCS_amb, onb_rad_HCS_cold, onb_rad_HCS_cold, onb_rad_HCS_hot, onb_rad_HCS_hot, onb_rad_HCS_ramp, onb_rad_HCS_ramp))


#%%
slope_HCS, intercept_HCS = find_coefficients(app_rad_HCS_array, true_rad_HCS_array) #slope of master calibration transfer curve for HCS


#%%
plt.pcolormesh(slope_HCS, cmap='rainbow')
plt.colorbar()


#%%
plt.pcolormesh(intercept_HCS, cmap='rainbow')
plt.colorbar()



#%%
#save the pixel-wise slope and intercept values for HCS as .npy files
np.save('../npy_products/HCS_slope_lv_band3_480.npy', slope_HCS)
np.save('../npy_products/HCS_intercept_lv_band3_480.npy', intercept_HCS)

#print(np.shape(app_rad_HCS_array)) #should be (6, 640, 48)


# %%
