# %%
import numpy as np
from astropy.io import fits
import os
import pandas as pd
from scipy.interpolate import interp1d
import matplotlib.pyplot as plt
from scipy.integrate import quad

# %%
def open_FITS(filename):
    
    # Location of FITS files
    #change filepath as needed
    
    fits_path = os.path.join('..', filename)

    hdul = fits.open(fits_path)

    print(hdul.info())
    
    #contains primary image data and metadata
    #this set of new files has no hsk (only index is 0)
    primary_hdu = hdul[0].data.transpose(0, 2, 1)

    # Convert to int32 to prevent unsigned underflow issues
    primary_hdu = primary_hdu.astype(np.int32)

    return(primary_hdu)


# %%
excel_path = os.path.join('..', 'Band4_LV-CIRIS.xlsx')
df = pd.read_excel(excel_path, sheet_name='1', skiprows=7)

#extract the wavelength and transmission data from the first two columns of the data sheet
wavelength_nm = df.iloc[:, 0].values  
response = df['9-Shifted'].values           

wavelength_um = wavelength_nm * 1e-3

# Create interpolator using μm
spec_interp = interp1d(
    wavelength_um,
    response,
    bounds_error=False,
    fill_value=0.0
)


# %%
#create function to calculate blackbody radiance of external source (and apparent radiance for non-blackbody sources)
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
    
    radiance, error = quad(integral_func_band4, 8e-6, 1.5e-5, args=(T,), limit=5000)
    print(temp)
    print(f"Integrated radiance: {radiance:.3e} W m^-2 sr^-1, error estimate: {error:.3e} ({error/radiance:.2%})")

    return(radiance)

#Hot LV-CIRiS Cal Transfer
# %%
#open image arrays for HCS & UCS Calibration Hot TVAC test
image_array_hot = open_FITS('Hot_CIRIS_Cal_Transfer.fits')


# %%
#plot the first 20 images as pcolormesh

image_num = np.arange(0, 20, 1)

for i in image_num:
    
    plt.figure(figsize=(6, 5))
    plt.pcolormesh(image_array_hot[i], cmap='rainbow')
    plt.title(f'Image {i}')
    cbar = plt.colorbar()
    cbar.ax.set_ylabel('DN')
    plt.show()

# %%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_hot = image_array_hot[2][:, 422:471] #science image DN for HCS
lab2_DN_HCS_hot = image_array_hot[12][:, 422:471] #science image DN for HCS after temp change 
onb1_DN_HCS_hot = image_array_hot[1][:, 422:471] #onboard cal image DN for HCS 
onb2_DN_HCS_hot = image_array_hot[11][:, 422:471] #onboard cal image DN for HCS after temp change 

lab1_DN_UCS_hot = image_array_hot[7][:, 422:471] #science image DN for UCS
lab2_DN_UCS_hot = image_array_hot[17][:, 422:471] #science image DN for UCS after temp change 
onb1_DN_UCS_hot = image_array_hot[6][:, 422:471] #onboard cal image DN for UCS 
onb2_DN_UCS_hot = image_array_hot[16][:, 422:471] #onboard cal image DN for UCS after temp change 


# %%
#take the average of the two leif temps and get the radiance of the NIST standard blackbodies 

lab1_rad_HCS_hot = calculate_radiance(60)
lab2_rad_HCS_hot = calculate_radiance(40)

lab1_rad_UCS_hot = calculate_radiance(50.8)
lab2_rad_UCS_hot = calculate_radiance(32)

print(lab1_rad_HCS_hot, lab2_rad_HCS_hot)
print(lab1_rad_UCS_hot, lab2_rad_UCS_hot)


# %%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_hot = (onb1_DN_HCS_hot) - (lab1_DN_HCS_hot)
diff2_DN_HCS_hot = (onb2_DN_HCS_hot) - (lab2_DN_HCS_hot)
diff1_DN_UCS_hot = (onb1_DN_UCS_hot) - (lab1_DN_UCS_hot)
diff2_DN_UCS_hot = (onb2_DN_UCS_hot) - (lab2_DN_UCS_hot)


# %%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

#output np.nan for instances where the denominator is equal to zero 

with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_hot = diff2_DN_HCS_hot - diff1_DN_HCS_hot
        onb_rad_HCS_hot = np.where(
            denom_HCS_hot != 0,
            (lab1_rad_HCS_hot * diff2_DN_HCS_hot - diff1_DN_HCS_hot * lab2_rad_HCS_hot) / denom_HCS_hot,
            np.nan
        )

with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_hot = diff2_DN_UCS_hot - diff1_DN_UCS_hot
        onb_rad_UCS_hot = np.where(
            denom_UCS_hot != 0,
            (lab1_rad_UCS_hot * diff2_DN_UCS_hot - diff1_DN_UCS_hot * lab2_rad_UCS_hot) / denom_UCS_hot,
            np.nan
        )


#Cold LV-CIRiS Cal Transfer
# %%
#open image arrays for HCS & UCS Calibration Cold TVAC test
image_array_cold = open_FITS('Cold_CIRIS_Cal_Transfer.fits')

# %%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_cold = image_array_cold[7][:, 422:471] #science image DN for HCS
lab2_DN_HCS_cold = image_array_cold[17][:, 422:471] #science image DN for HCS after temp change 
onb1_DN_HCS_cold = image_array_cold[6][:, 422:471] #onboard cal image DN for HCS 
onb2_DN_HCS_cold = image_array_cold[16][:, 422:471] #onboard cal image DN for HCS after temp change 

lab1_DN_UCS_cold = image_array_cold[2][:, 422:471] #science image DN for UCS
lab2_DN_UCS_cold = image_array_cold[12][:, 422:471] #science image DN for UCS after temp change 
onb1_DN_UCS_cold = image_array_cold[1][:, 422:471] #onboard cal image DN for UCS 
onb2_DN_UCS_cold = image_array_cold[11][:, 422:471] #onboard cal image DN for UCS after temp change 


# %%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_cold = calculate_radiance(-9.93)
lab2_rad_HCS_cold = calculate_radiance(10.07)
lab1_rad_UCS_cold = calculate_radiance(-19.25)
lab2_rad_UCS_cold = calculate_radiance(0.71) 

print(lab1_rad_HCS_cold, lab2_rad_HCS_cold)
print(lab1_rad_UCS_cold, lab2_rad_UCS_cold) 

# %%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_cold = (onb1_DN_HCS_cold) - (lab1_DN_HCS_cold)
diff2_DN_HCS_cold = (onb2_DN_HCS_cold) - (lab2_DN_HCS_cold)
diff1_DN_UCS_cold = (onb1_DN_UCS_cold) - (lab1_DN_UCS_cold)
diff2_DN_UCS_cold = (onb2_DN_UCS_cold) - (lab2_DN_UCS_cold)


# %%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

#output np.nan for instances where the denominator is equal to zero 

with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_cold = diff2_DN_HCS_cold - diff1_DN_HCS_cold
        onb_rad_HCS_cold = np.where(
            denom_HCS_cold != 0,
            (lab1_rad_HCS_cold * diff2_DN_HCS_cold - diff1_DN_HCS_cold * lab2_rad_HCS_cold) / denom_HCS_cold,
            np.nan
        )

with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_cold = diff2_DN_UCS_cold - diff1_DN_UCS_cold
        onb_rad_UCS_cold = np.where(
            denom_UCS_cold != 0,
            (lab1_rad_UCS_cold * diff2_DN_UCS_cold - diff1_DN_UCS_cold * lab2_rad_UCS_cold) / denom_UCS_cold,
            np.nan
        )


#Amb LV-CIRIS Cal Transfer
# %%
#open image arrays for HCS & UCS Calibration Ambient TVAC test
image_array_amb = open_FITS('Amb_CIRIS_Cal_Transfer.fits')


# %%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_amb = image_array_amb[7][:, 422:471] #science image DN for HCS
lab2_DN_HCS_amb = image_array_amb[17][:, 422:471] #science image DN for HCS after temp change 
onb1_DN_HCS_amb = image_array_amb[6][:, 422:471] #onboard cal image DN for HCS 
onb2_DN_HCS_amb = image_array_amb[16][:, 422:471] #onboard cal image DN for HCS after temp change 

lab1_DN_UCS_amb = image_array_amb[2][:, 422:471] #science image DN for UCS
lab2_DN_UCS_amb = image_array_amb[12][:, 422:471] #science image DN for UCS after temp change 
onb1_DN_UCS_amb = image_array_amb[1][:, 422:471] #onboard cal image DN for UCS 
onb2_DN_UCS_amb = image_array_amb[11][:, 422:471] #onboard cal image DN for UCS after temp change 


# %%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_amb = calculate_radiance(15)
lab2_rad_HCS_amb = calculate_radiance(34.99)
lab1_rad_UCS_amb = calculate_radiance(15)
lab2_rad_UCS_amb = calculate_radiance(26.49) 

print(lab1_rad_HCS_amb, lab2_rad_HCS_amb)
print(lab1_rad_UCS_amb, lab2_rad_UCS_amb) 


# %%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_amb = (onb1_DN_HCS_amb) - (lab1_DN_HCS_amb)
diff2_DN_HCS_amb = (onb2_DN_HCS_amb) - (lab2_DN_HCS_amb)
diff1_DN_UCS_amb = (onb1_DN_UCS_amb) - (lab1_DN_UCS_amb)
diff2_DN_UCS_amb = (onb2_DN_UCS_amb) - (lab2_DN_UCS_amb)


# %%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

#output np.nan for instances where the denominator is equal to zero 

with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_amb = diff2_DN_HCS_amb - diff1_DN_HCS_amb
        onb_rad_HCS_amb = np.where(
            denom_HCS_amb != 0,
            (lab1_rad_HCS_amb * diff2_DN_HCS_amb - diff1_DN_HCS_amb * lab2_rad_HCS_amb) / denom_HCS_amb,
            np.nan
        )

with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_amb = diff2_DN_UCS_amb - diff1_DN_UCS_amb
        onb_rad_UCS_amb = np.where(
            denom_UCS_amb != 0,
            (lab1_rad_UCS_amb * diff2_DN_UCS_amb - diff1_DN_UCS_amb * lab2_rad_UCS_amb) / denom_UCS_amb,
            np.nan
        )


#Ramp to Ambient LV-CIRiS Cal Transfer
# %%    
#open image arrays for HCS & UCS Calibration Ramp to Ambient TVAC test
image_array_ramp = open_FITS('Ramp_CIRIS_Cal_Transfer.fits')

# %%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_ramp = image_array_ramp[2][:, 422:471] #science image DN for HCS
lab2_DN_HCS_ramp = image_array_ramp[7][:, 422:471] #science image DN for HCS after temp change 
onb1_DN_HCS_ramp = image_array_ramp[1][:, 422:471] #onboard cal image DN for HCS 
onb2_DN_HCS_ramp = image_array_ramp[6][:, 422:471] #onboard cal image DN for HCS after temp change 


# %%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_ramp = calculate_radiance(15.06)
lab2_rad_HCS_ramp = calculate_radiance(35.07)

print(lab1_rad_HCS_ramp, lab2_rad_HCS_ramp)


# %%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_ramp = (onb1_DN_HCS_ramp) - (lab1_DN_HCS_ramp)
diff2_DN_HCS_ramp = (onb2_DN_HCS_ramp) - (lab2_DN_HCS_ramp)


# %%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

#output np.nan for instances where the denominator is equal to zero 

with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_ramp = diff2_DN_HCS_ramp - diff1_DN_HCS_ramp
        onb_rad_HCS_ramp = np.where(
            denom_HCS_ramp != 0,
            (lab1_rad_HCS_ramp * diff2_DN_HCS_ramp - diff1_DN_HCS_ramp * lab2_rad_HCS_ramp) / denom_HCS_ramp,
            np.nan
        )


# %%
#find the apparent radiances of the onboard calibration sources 

app_rad_HCS_hot = calculate_radiance(np.average([60.01, 60.03]))
app_rad_UCS_hot = calculate_radiance(np.average([50.81, 50.58]))

app_rad_HCS_cold = calculate_radiance(np.average([-9.91, -9.91]))
app_rad_UCS_cold = calculate_radiance(np.average([-19.29, -19.21]))

app_rad_HCS_amb = calculate_radiance(np.average([34.99, 34.97]))
app_rad_UCS_amb = calculate_radiance(np.average([26.50, 26.53]))

app_rad_HCS_ramp = calculate_radiance(np.average([15.05, 15.09]))


# %%
HCS_slope_cal_transfer = (onb_rad_HCS_cold - onb_rad_HCS_hot) / (app_rad_HCS_cold - app_rad_HCS_hot)
HCS_intercept_cal_transfer = onb_rad_HCS_cold - HCS_slope_cal_transfer * app_rad_HCS_cold

UCS_slope_cal_transfer = (onb_rad_UCS_cold - onb_rad_UCS_hot) / (app_rad_UCS_cold - app_rad_UCS_hot)
UCS_intercept_cal_transfer = onb_rad_UCS_cold - UCS_slope_cal_transfer * app_rad_UCS_cold

HCS_app_rad = (app_rad_HCS_hot, app_rad_HCS_cold, app_rad_HCS_amb, app_rad_HCS_ramp)
HCS_true_rad = (onb_rad_HCS_hot[320, 33], onb_rad_HCS_cold[320, 33], onb_rad_HCS_amb[320, 33], onb_rad_HCS_ramp[320, 33])

UCS_app_rad = (app_rad_UCS_hot, app_rad_UCS_cold, app_rad_UCS_amb)
UCS_true_rad = (onb_rad_UCS_hot[320, 33], onb_rad_UCS_cold[320, 33], onb_rad_UCS_amb[320, 33])

#%%
# Generate fit line
HCS_x_fit = np.linspace(10, 80, 100)
HCS_y_fit = HCS_slope_cal_transfer[320, 33] * HCS_x_fit + HCS_intercept_cal_transfer[320, 33]

UCS_x_fit = np.linspace(10, 80, 100)
UCS_y_fit = UCS_slope_cal_transfer[320, 33] * UCS_x_fit + UCS_intercept_cal_transfer[320, 33]

# Create plot
plt.figure(figsize=(7, 5))

# Plot the two points
plt.scatter(HCS_app_rad, HCS_true_rad, color='blue', marker='o', s=100, label='HCS Calibration Points')
plt.scatter(UCS_app_rad, UCS_true_rad, color='red', marker='o', s=100, label='UCS Calibration Points')

# Plot the fit line
plt.plot(HCS_x_fit, HCS_y_fit, 'k--')#, label=f'Fit: y = {slope_cal_transfer[320, 38]:.3f}x + {intercept_cal_transfer[320, 38]:.3f}')
plt.plot(UCS_x_fit, UCS_y_fit, 'k--')

# Labels
plt.xlabel('Apparent Radiance (W m$^{-2}$ sr$^{-1}$)')
plt.ylabel('True Radiance (W m$^{-2}$ sr$^{-1}$)')

# Legend
#plt.legend()

# Grid and layout
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()

plt.title('HCS and UCS Transfer of Calibration for Band 4 Center Pixel')
plt.show()