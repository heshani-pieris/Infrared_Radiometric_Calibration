#%%
import numpy as np

import matplotlib.pyplot as plt
import matplotlib.patches as patches

import os

import pandas as pd

from astropy.io import fits
from scipy.interpolate import interp1d
from scipy.integrate import quad


#%%
def open_FITS(filename):
    
    #change location of FITS filepath as needed
    
    fits_path = os.path.join('../..', filename)

    hdul = fits.open(fits_path)

    print(hdul.info())
    
    #contains primary image data and metadata
    #this set of new files has no hsk (only index is 0)
    primary_hdu = hdul[0].data.transpose(0, 2, 1)

    # Convert to int32 to prevent unsigned underflow issues
    primary_hdu = primary_hdu.astype(np.int32)

    return(primary_hdu)


#%%
# This section is changed from previous version to read in the LV-CIRiS filter response function

excel_path = os.path.join('../..', 'Band4_LV-CIRIS.xlsx')
df = pd.read_excel(excel_path, sheet_name='1', skiprows=7)

#extract the wavelength and transmission data from the first two columns of the data sheet
wavelength_nm = df.iloc[:, 0].values  
response = df['Average'].values           

wavelength_um = wavelength_nm * 1e-3

# Create interpolator using μm
spec_interp = interp1d(
    wavelength_um,
    response,
    bounds_error=False,
    fill_value=0.0
)


#%%
#create function to calculate blackbody radiance of external source (and apparent radiance of non-blackbody sources)
#input wavelength should be in m and temp in K

def integral_func_band4(wl, T):
    
    h = 6.626e-34
    c = 2.998e8
    kb = 1.381e-23

    planck = ((2 * h * c**2) / wl**5) / (np.exp((h * c) / (wl * kb * T)) - 1)

    # Convert wl from meters → microns to match spec_interp
    wl_um = wl * 1e6
    
    return planck * spec_interp(wl_um)


# %%
#function to integrate planck x filter response over wavelength range of filter 
#temp input is in C 
#wavelength range limits are from manufacturer excel sheet 

def calculate_radiance(temp):
    
    T = temp + 273.15 #convert from c to K
    
    radiance, error = quad(integral_func_band4, 9e-6, 1.5e-5, args=(T,), limit=5000)
    #print(temp)
    #print(f"Integrated radiance: {radiance:.3e} W m^-2 sr^-1, error estimate: {error:.3e} ({error/radiance:.2%})")

    #multiply radiance by the emissivity of the external blackbody source
    return(radiance * 0.9981)


#===========================================================================================================================================================================================================================================================================
#%%
#open image arrays for HCS & UCS Calibration Hot TVAC test
image_array_hot = open_FITS('Hot_CIRIS_Cal_Transfer.fits')


#%%
#assign corresponding band 4 image array for the two onboard sources and external NIST-traceable source

lab1_DN_HCS_hot = image_array_hot[2][:, 422:471] #science image DN for HCS at temp T1

onb1_DN_HCS_hota = image_array_hot[1][:, 422:471] #HCS image DN at temp T1 taken immediately before the science image
onb1_DN_HCS_hotb = image_array_hot[4][:, 422:471] #HCS image DN at temp T1 taken immediately after the science image
onb1_DN_HCS_hot = (onb1_DN_HCS_hota + onb1_DN_HCS_hotb) / 2 #average of the two HCS images taken at temp T1

lab2_DN_HCS_hot = image_array_hot[12][:, 422:471] #science image DN for HCS after temp change to T2 

onb2_DN_HCS_hota = image_array_hot[11][:, 422:471] #HCS image DN at temp T2 taken immediately before the science image
onb2_DN_HCS_hotb = image_array_hot[14][:, 422:471] #HCS image DN at temp T2 taken immediately after the science image
onb2_DN_HCS_hot = (onb2_DN_HCS_hota + onb2_DN_HCS_hotb) / 2 #average of the two HCS images taken at temp T2

lab1_DN_UCS_hot = image_array_hot[7][:, 422:471] #science image DN for UCS at temp T1

onb1_DN_UCS_hota = image_array_hot[6][:, 422:471] #UCS image DN at temp T1 taken immediately before the science image
onb1_DN_UCS_hotb = image_array_hot[9][:, 422:471] #UCS image DN at temp T1 taken immediately after the science image
onb1_DN_UCS_hot = (onb1_DN_UCS_hota + onb1_DN_UCS_hotb) / 2 #average of the two UCS images taken at temp T1

lab2_DN_UCS_hot = image_array_hot[17][:, 422:471] #science image DN for UCS after temp change to T2

onb2_DN_UCS_hota = image_array_hot[16][:, 422:471] #UCS image DN at temp T2 taken immediately before the science image
onb2_DN_UCS_hotb = image_array_hot[19][:, 422:471] #UCS image DN at temp T2 taken immediately after the science image
onb2_DN_UCS_hot = (onb2_DN_UCS_hota + onb2_DN_UCS_hotb) / 2 #average of the two UCS images taken at temp T2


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


#%%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_hot = (onb1_DN_HCS_hot) - (lab1_DN_HCS_hot) #HCS DN - LEIF DN at temp T1
diff2_DN_HCS_hot = (onb2_DN_HCS_hot) - (lab2_DN_HCS_hot) #HCS DN - LEIF DN at temp T2

diff1_DN_UCS_hot = (onb1_DN_UCS_hot) - (lab1_DN_UCS_hot) #UCS DN - LEIF DN at temp T1
diff2_DN_UCS_hot = (onb2_DN_UCS_hot) - (lab2_DN_UCS_hot) #UCS DN - LEIF DN at temp T2


#%%
#calculate the true radiance of the onboard sources by transferring the radiance from the external source
#this occurs when the DN difference between the onboard and external sources is zero

#output np.nan for instances where the denominator is equal to zero 

#true radiance of HCS hot 
with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_hot = diff2_DN_HCS_hot - diff1_DN_HCS_hot
        onb_rad_HCS_hot = np.where(
            denom_HCS_hot != 0,
            (lab1_rad_HCS_hot * diff2_DN_HCS_hot - diff1_DN_HCS_hot * lab2_rad_HCS_hot) / denom_HCS_hot,
            np.nan
        )

#true radiance of UCS hot 
with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_hot = diff2_DN_UCS_hot - diff1_DN_UCS_hot
        onb_rad_UCS_hot = np.where(
            denom_UCS_hot != 0,
            (lab1_rad_UCS_hot * diff2_DN_UCS_hot - diff1_DN_UCS_hot * lab2_rad_UCS_hot) / denom_UCS_hot,
            np.nan
        )

print('True radiance of HCS hot source:', onb_rad_HCS_hot)
#===================================================================================================================================================================================================================================================================
#REPEAT THE ABOVE STEPS FOR THE AMBIENT TVAC TEST

#%%
#open image arrays for HCS & UCS Calibration Ambient TVAC test
image_array_amb = open_FITS('Amb_CIRIS_Cal_Transfer.fits')


#%%
#assign corresponding band 4 image array for the two onboard sources and external NIST-traceable sources

lab1_DN_HCS_amb = image_array_amb[7][:, 422:471] #science image DN for HCS at temp T1

onb1_DN_HCS_amba = image_array_amb[6][:, 422:471] #HCS image DN at temp T1 taken immediately before the science image 
onb1_DN_HCS_ambb = image_array_amb[9][:, 422:471] #HCS image DN at temp T1 taken immediately after the science image 
onb1_DN_HCS_amb = (onb1_DN_HCS_amba + onb1_DN_HCS_ambb) / 2 #average of the two HCS images taken at temp T1

lab2_DN_HCS_amb = image_array_amb[17][:, 422:471] #science image DN for HCS after temp change to T2

onb2_DN_HCS_amba = image_array_amb[16][:, 422:471] #HCS image DN at temp T2 taken immediately before the science image 
onb2_DN_HCS_ambb = image_array_amb[19][:, 422:471] #HCS image DN at temp T2 taken immediately after the science image 
onb2_DN_HCS_amb = (onb2_DN_HCS_amba + onb2_DN_HCS_ambb) / 2 #average of the two HCS images taken at temp T2

lab1_DN_UCS_amb = image_array_amb[2][:, 422:471] #science image DN for UCS at temp T1

onb1_DN_UCS_amba = image_array_amb[1][:, 422:471] #UCS image DN at temp T1 taken immediately before the science image 
onb1_DN_UCS_ambb = image_array_amb[4][:, 422:471] #UCS image DN at temp T1 taken immediately after the science image 
onb1_DN_UCS_amb = (onb1_DN_UCS_amba + onb1_DN_UCS_ambb) / 2 #average of the two UCS images taken at temp T1

lab2_DN_UCS_amb = image_array_amb[12][:, 422:471] #science image DN for UCS after temp change to T2

onb2_DN_UCS_amba = image_array_amb[11][:, 422:471] #UCS image DN at temp T2 taken immediately before the science image 
onb2_DN_UCS_ambb = image_array_amb[14][:, 422:471] #UCS image DN at temp T2 taken immediately after the science image 
onb2_DN_UCS_amb = (onb2_DN_UCS_amba + onb2_DN_UCS_ambb) / 2 #average of the two UCS images taken at temp T2


#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_amb = calculate_radiance(15.000) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_amba = calculate_radiance(np.mean([34.98509479751252, 34.9589143788867])) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_ambb = calculate_radiance(np.mean([35.0139306029579, 35.0106339576856])) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_amb = (onb1_rad_HCS_amba + onb1_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_amb = calculate_radiance(34.981) #blackbody radiance of external source at LEIF temp T2 for HCS 

onb2_rad_HCS_amba = calculate_radiance(np.mean([34.98308091915669, 34.97301152737754])) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_ambb = calculate_radiance(np.mean([34.97905316244503, 34.96898377066587])) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_amb = (onb2_rad_HCS_amba + onb2_rad_HCS_ambb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_amb = calculate_radiance(15.002) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_amba = calculate_radiance(np.mean([26.504603355348067, 26.546936536855696])) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_ambb = calculate_radiance(np.mean([26.478472622478392, 26.522775502464924])) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_amb = (onb1_rad_UCS_amba + onb1_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_amb = calculate_radiance(26.487) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_amba = calculate_radiance(np.mean([26.528819581374194, 26.57312490520249])) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_ambb = calculate_radiance(np.mean([26.526807841055586, 26.571109805111107])) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_amb = (onb2_rad_UCS_amba + onb2_rad_UCS_ambb) / 2 #average apparent radiance of UCS images at T2


#%%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_amb = (onb1_DN_HCS_amb) - (lab1_DN_HCS_amb) #HCS DN - LEIF DN at temp T1
diff2_DN_HCS_amb = (onb2_DN_HCS_amb) - (lab2_DN_HCS_amb) #HCS DN - LEIF DN at temp T2

diff1_DN_UCS_amb = (onb1_DN_UCS_amb) - (lab1_DN_UCS_amb) #UCS DN - LEIF DN at temp T1
diff2_DN_UCS_amb = (onb2_DN_UCS_amb) - (lab2_DN_UCS_amb) #UCS DN - LEIF DN at temp T2


#%%
#calculate the true radiance of the onboard sources by transferring the radiance from the external source
#this occurs when the DN difference between the onboard and external sources is zero

#output np.nan for instances where the denominator is equal to zero 

#true radiance of HCS ambient
with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_amb = diff2_DN_HCS_amb - diff1_DN_HCS_amb
        onb_rad_HCS_amb = np.where(
            denom_HCS_amb != 0,
            (lab1_rad_HCS_amb * diff2_DN_HCS_amb - diff1_DN_HCS_amb * lab2_rad_HCS_amb) / denom_HCS_amb,
            np.nan
        )

#true radiance of UCS ambient
with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_amb = diff2_DN_UCS_amb - diff1_DN_UCS_amb
        onb_rad_UCS_amb = np.where(
            denom_UCS_amb != 0,
            (lab1_rad_UCS_amb * diff2_DN_UCS_amb - diff1_DN_UCS_amb * lab2_rad_UCS_amb) / denom_UCS_amb,
            np.nan
        )


#%%
print('True radiance of UCS ambient source:', onb_rad_UCS_amb)

#====================================================================================================================================================================================================================================================================================
#REPEAT THE ABOVE STEPS FOR THE COLD TVAC TEST

#%%
#open image arrays for HCS & UCS Calibration Cold TVAC test
image_array_cold = open_FITS('Cold_CIRIS_Cal_Transfer.fits')


#%%
#assign corresponding band 4 image array for the two onboard sources and external NIST-traceable source

lab1_DN_HCS_cold = image_array_cold[7][:, 422:471] #science image DN for HCS at temp T1

onb1_DN_HCS_colda = image_array_cold[6][:, 422:471] #HCS image DN at temp T1 taken immediately before the science image
onb1_DN_HCS_coldb = image_array_cold[9][:, 422:471] #HCS image DN at temp T1 taken immediately after the science image
onb1_DN_HCS_cold = (onb1_DN_HCS_colda + onb1_DN_HCS_coldb) / 2 #average of the two HCS images taken at temp T1

lab2_DN_HCS_cold = image_array_cold[17][:, 422:471] #science image DN for HCS after temp change to T2

onb2_DN_HCS_colda = image_array_cold[16][:, 422:471] #HCS image DN at temp T2 taken immediately before the science image
onb2_DN_HCS_coldb = image_array_cold[19][:, 422:471] #HCS image DN at temp T2 taken immediately after the science image
onb2_DN_HCS_cold = (onb2_DN_HCS_colda + onb2_DN_HCS_coldb) / 2 #average of the two HCS images taken at temp T2

lab1_DN_UCS_cold = image_array_cold[2][:, 422:471] #science image DN for UCS at temp T1

onb1_DN_UCS_colda = image_array_cold[1][:, 422:471] #UCS image DN at temp T1 taken immediately before the science image
onb1_DN_UCS_coldb = image_array_cold[4][:, 422:471] #UCS image DN at temp T1 taken immediately after the science image
onb1_DN_UCS_cold = (onb1_DN_UCS_colda + onb1_DN_UCS_coldb) / 2 #average of the two UCS images taken at temp T1

lab2_DN_UCS_cold = image_array_cold[12][:, 422:471] #science image DN for UCS after temp change to T2

onb2_DN_UCS_colda = image_array_cold[11][:, 422:471] #UCS image DN at temp T2 taken immediately before the science image
onb2_DN_UCS_coldb = image_array_cold[14][:, 422:471] #UCS image DN at temp T2 taken immediately after the science image
onb2_DN_UCS_cold = (onb2_DN_UCS_colda + onb2_DN_UCS_coldb) / 2 #average of the two UCS images taken at temp T2


#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiances of the onboard sources
#take the average of the center and side temperature readings of the onboard sources to calculate their apparent radiances

lab1_rad_HCS_cold = calculate_radiance(-9.921) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_colda = calculate_radiance(np.mean([-9.913432312953539, -9.895989323546587])) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_coldb = calculate_radiance(np.mean([-9.90761798315122, -9.90761798315122])) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_cold = (onb1_rad_HCS_colda + onb1_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_cold = calculate_radiance(10.07) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_colda = calculate_radiance(np.mean([-9.912605504587155, -9.89322602168474])) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_coldb = calculate_radiance(np.mean([-9.899865543414798, -9.88629877387605])) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_cold = (onb2_rad_HCS_colda + onb2_rad_HCS_coldb) / 2 #average apparent radiance of HCS images at T2

lab1_rad_UCS_cold = calculate_radiance(-19.246) #blackbody radiance of external source at LEIF temp T1 for UCS

onb1_rad_UCS_colda = calculate_radiance(np.mean([-19.291946284093754, -19.212483776795395])) #apparent radiance of UCS image before science (at T1)
onb1_rad_UCS_coldb = calculate_radiance(np.mean([-19.278134666666666, -19.198744999999995])) #apparent radiance of UCS image after science (at T1)
onb1_rad_UCS_cold = (onb1_rad_UCS_colda + onb1_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T1

lab2_rad_UCS_cold = calculate_radiance(0.716) #blackbody radiance of external source at LEIF temp T2 for UCS

onb2_rad_UCS_colda = calculate_radiance(np.mean([-19.21088140116764, -19.12948757297748])) #apparent radiance of UCS image before science (at T2)
onb2_rad_UCS_coldb = calculate_radiance(np.mean([-19.210545666861286, -19.127206939694716])) #apparent radiance of UCS image after science (at T2)
onb2_rad_UCS_cold = (onb2_rad_UCS_colda + onb2_rad_UCS_coldb) / 2 #average apparent radiance of UCS images at T2


#%%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_cold = (onb1_DN_HCS_cold) - (lab1_DN_HCS_cold) #HCS DN - LEIF DN at temp T1
diff2_DN_HCS_cold = (onb2_DN_HCS_cold) - (lab2_DN_HCS_cold) #HCS DN - LEIF DN at temp T2

diff1_DN_UCS_cold = (onb1_DN_UCS_cold) - (lab1_DN_UCS_cold) #UCS DN - LEIF DN at temp T1
diff2_DN_UCS_cold = (onb2_DN_UCS_cold) - (lab2_DN_UCS_cold) #UCS DN - LEIF DN at temp T2


#%%
#calculate the true radiance of the onboard sources by transferring the radiance from the external source
#this occurs when the DN difference between the onboard and external sources is zero

#output np.nan for instances where the denominator is equal to zero 

#true radiance of HCS cold 
with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_cold = diff2_DN_HCS_cold - diff1_DN_HCS_cold
        onb_rad_HCS_cold = np.where(
            denom_HCS_cold != 0,
            (lab1_rad_HCS_cold * diff2_DN_HCS_cold - diff1_DN_HCS_cold * lab2_rad_HCS_cold) / denom_HCS_cold,
            np.nan
        )

#true radiance of UCS cold 
with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_cold = diff2_DN_UCS_cold - diff1_DN_UCS_cold
        onb_rad_UCS_cold = np.where(
            denom_UCS_cold != 0,
            (lab1_rad_UCS_cold * diff2_DN_UCS_cold - diff1_DN_UCS_cold * lab2_rad_UCS_cold) / denom_UCS_cold,
            np.nan
        )

print('True radiance of UCS cold source:', onb_rad_UCS_cold)
#====================================================================================================================================================================================================================================================================================
#REPEAT THE ABOVE STEPS FOR THE RAMP-TO-AMBIENT TVAC TEST FOR HCS ONLY (BECAUSE UCS WAS NOT TESTED IN RAMP-TO-AMBIENT TVAC)

#%%
#open image arrays for HCS Calibration Ramp to Ambient TVAC test
image_array_ramp = open_FITS('Ramp_CIRIS_Cal_Transfer.fits')


#%%
#assign corresponding band 4 image array for HCS and the external NIST-traceable source

lab1_DN_HCS_ramp = image_array_ramp[2][:, 422:471] #science image DN for HCS at temp T1

onb1_DN_HCS_rampa = image_array_ramp[1][:, 422:471] #HCS image DN at temp T1 taken immediately before the science image 
onb1_DN_HCS_rampb = image_array_ramp[4][:, 422:471] #HCS image DN at temp T1 taken immediately after the science image
onb1_DN_HCS_ramp = (onb1_DN_HCS_rampa + onb1_DN_HCS_rampb) / 2 #average DN of HCS images at temp T1

lab2_DN_HCS_ramp = image_array_ramp[7][:, 422:471] #science image DN for HCS after temp change to T2

onb2_DN_HCS_rampa = image_array_ramp[6][:, 422:471] #HCS image DN at temp T2 taken immediately before the science image
onb2_DN_HCS_rampb = image_array_ramp[9][:, 422:471] #HCS image DN at temp T2 taken immediately after the science image
onb2_DN_HCS_ramp = (onb2_DN_HCS_rampa + onb2_DN_HCS_rampb) / 2 #average DN of HCS images at temp T2


#%%
#calculate the blackbody radiance of the NIST-traceable external source and the apparent radiance of HCS
#take the average of the center and side temperature readings of HCS to calculate its apparent radiance 

lab1_rad_HCS_ramp = calculate_radiance(15.06) #blackbody radiance of external source at LEIF temp T1 for HCS

onb1_rad_HCS_rampa = calculate_radiance(np.mean([15.047672656419131, 15.065169950205679])) #apparent radiance of HCS image before science (at T1)
onb1_rad_HCS_rampb = calculate_radiance(np.mean([15.078778956484093, 15.072946525221916])) #apparent radiance of HCS image after science (at T1)
onb1_rad_HCS_ramp = (onb1_rad_HCS_rampa + onb1_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T1

lab2_rad_HCS_ramp = calculate_radiance(35.07) #blackbody radiance of external source at LEIF temp T2 for HCS

onb2_rad_HCS_rampa = calculate_radiance(np.mean([15.091766998700741, 15.08982243395409])) #apparent radiance of HCS image before science (at T2)
onb2_rad_HCS_rampb = calculate_radiance(np.mean([15.128723011825969, 15.124825865248994])) #apparent radiance of HCS image after science (at T2)
onb2_rad_HCS_ramp = (onb2_rad_HCS_rampa + onb2_rad_HCS_rampb) / 2 #average apparent radiance of HCS images at T2


#%%
diff1_DN_HCS_ramp = (onb1_DN_HCS_ramp) - (lab1_DN_HCS_ramp) #HCS DN - LEIF DN at temp T1
diff2_DN_HCS_ramp = (onb2_DN_HCS_ramp) - (lab2_DN_HCS_ramp) #HCS DN - LEIF DN at temp T2


#%%
#calculate the true radiance of HCS by transferring the radiance from the external source
#this occurs when the DN difference between HCS and the external source is zero

#output np.nan for instances where the denominator is equal to zero 

#true radiance of HCS ramp-to-ambient
with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_ramp = diff2_DN_HCS_ramp - diff1_DN_HCS_ramp
        onb_rad_HCS_ramp = np.where(
            denom_HCS_ramp != 0,
            (lab1_rad_HCS_ramp * diff2_DN_HCS_ramp - diff1_DN_HCS_ramp * lab2_rad_HCS_ramp) / denom_HCS_ramp,
            np.nan
        )

#%%
print('True radiance of HCS ramp source:', onb_rad_HCS_ramp)

#=====================================================================================================================================================================================================================================================================================
#Use the true radiance and apparent radiance values at the different temperatures to obtain the master calibration transfer curve for each onboard source

#%%
#convert the apparent radiance values to 2D arrays
def convert2array(num):
    
    new_array = np.full_like(onb_rad_HCS_amb, num)

    return(new_array)


#%%
#collect and convert the apparent radiance values for HCS (x-axis)
app_rad_HCS_nums = np.array((onb1_rad_HCS_amb, onb2_rad_HCS_amb, onb1_rad_HCS_cold, onb2_rad_HCS_cold, onb1_rad_HCS_hot, onb2_rad_HCS_hot, onb1_rad_HCS_ramp, onb2_rad_HCS_ramp))

app_rad_HCS = []
for i in app_rad_HCS_nums:
    
    new_array = convert2array(i)
    app_rad_HCS.append(new_array)
    
app_rad_HCS = np.array(app_rad_HCS)

#%%
#collect the true radiance arrays for HCS (y-axis)
true_rad_HCS = np.array((onb_rad_HCS_amb, onb_rad_HCS_amb, onb_rad_HCS_cold, onb_rad_HCS_cold, onb_rad_HCS_hot, onb_rad_HCS_hot, onb_rad_HCS_ramp, onb_rad_HCS_ramp))

#Take the average of each pixel for the 8 points 
app_rad_HCS_mean = np.mean(app_rad_HCS, axis=0)   
true_rad_HCS_mean = np.mean(true_rad_HCS, axis=0)

#Calculate slope using the least squares method: slope = sum((x - x_mean) * (y - y_mean)) / sum((x - x_mean)^2)
slope_HCS = np.sum((app_rad_HCS - app_rad_HCS_mean) * (true_rad_HCS - true_rad_HCS_mean), axis=0) / np.sum((app_rad_HCS - app_rad_HCS_mean)**2, axis=0)

#Calculate the intercept using the least squares method: intercept = y_mean - slope * x_mean
intercept_HCS = true_rad_HCS_mean - slope_HCS * app_rad_HCS_mean

#%%
#save the pixel-wise slope and intercept values for HCS as .npy files
np.save('HCS_slope_lv.npy', slope_HCS)
np.save('HCS_intercept_lv.npy', intercept_HCS)


#======================================================================================================================================================================================================================================================================================
#REPEAT THE ABOVE STEPS FOR UCS TO OBTAIN THE MASTER CALIBRATION TRANSFER CURVE FOR UCS

#%%
#collect and convert the apparent radiance values for UCS (x-axis)
app_rad_UCS_nums = np.array((onb1_rad_UCS_amb, onb2_rad_UCS_amb, onb1_rad_UCS_cold, onb2_rad_UCS_cold, onb1_rad_UCS_hot, onb2_rad_UCS_hot))

app_rad_UCS = []

for i in app_rad_UCS_nums:
    
    new_array = convert2array(i)
    app_rad_UCS.append(new_array)
    
app_rad_UCS = np.array(app_rad_UCS)

#%%
#collect the true radiance arrays for UCS (y-axis)
true_rad_UCS = np.array((onb_rad_UCS_amb, onb_rad_UCS_amb, onb_rad_UCS_cold, onb_rad_UCS_cold, onb_rad_UCS_hot, onb_rad_UCS_hot))

#Take the average of each pixel for the 8 points 
app_rad_UCS_mean = np.mean(app_rad_UCS, axis=0)   # (640,48)
true_rad_UCS_mean = np.mean(true_rad_UCS, axis=0)

#Calculate slope using the least squares method: slope = sum((x - x_mean) * (y - y_mean)) / sum((x - x_mean)^2)
slope_UCS = np.sum((app_rad_UCS - app_rad_UCS_mean) * (true_rad_UCS - true_rad_UCS_mean), axis=0) / np.sum((app_rad_UCS - app_rad_UCS_mean)**2, axis=0)

#Calculate the intercept using the least squares method: intercept = y_mean - slope * x_mean
intercept_UCS = true_rad_UCS_mean - slope_UCS * app_rad_UCS_mean

#%%
#save the pixel-wise slope and intercept values for UCS as .npy files
np.save('UCS_slope_lv.npy', slope_UCS)
np.save('UCS_intercept_lv.npy', intercept_UCS)