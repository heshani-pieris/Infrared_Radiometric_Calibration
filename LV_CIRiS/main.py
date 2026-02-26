#%%
import numpy as np
from open_FITS_cube import open_FITS
from read_filter_excel import read_filter_excel
from calculate_radiance import calculate_radiance

#%%
image_array_hot = open_FITS('../..', 'Hot_CIRIS_Cal_Transfer.fits')


#%%
spec_interp = read_filter_excel('../..', 'Band4_LV-CIRIS.xlsx', '1', 7)
lambda1 = 9e-6 #m
lambda2 = 1.5e-5 #m
emissivity = 0.9981

#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_hot = calculate_radiance(59.988) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_hota = calculate_radiance(np.mean([60.00857971783982, 59.99649461468448])) #apparent radiance of HCS image before science (at T1) 
onb1_rad_HCS_hotb = calculate_radiance(np.mean([59.997986348122865, 59.90735494880546])) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_hot = (onb1_rad_HCS_hota + onb1_rad_HCS_hotb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_hot = calculate_radiance(39.998) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_hota = calculate_radiance(np.mean([60.02635121803141, 59.98201563330045])) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_hotb = calculate_radiance(np.mean([59.998508798543696, 59.982395327669906])) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_hot = (onb2_rad_HCS_hota + onb2_rad_HCS_hotb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_hot = calculate_radiance(50.810) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_hota = calculate_radiance(np.mean([50.80577366504855, 50.85008570995146])) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_hotb = calculate_radiance(np.mean([50.854114077669905, 50.803934395146])) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_hot = (onb1_rad_UCS_hota + onb1_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_hot = calculate_radiance(31.999) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_hota = calculate_radiance(np.mean([50.58066446569519, 50.62097260170006])) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_hotb = calculate_radiance(np.mean([50.54795813106796, 50.59227017597088])) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_hot = (onb2_rad_UCS_hota + onb2_rad_UCS_hotb) / 2 #average apparent radiance of UCS images at T2
