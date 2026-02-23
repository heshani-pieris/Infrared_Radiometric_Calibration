#%%
import numpy as np
from astropy.io import fits
import os
import pandas as pd
from scipy.interpolate import interp1d
import matplotlib.pyplot as plt
from scipy.integrate import quad


#%%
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


#%%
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


#%%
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


#%%
# %%
#function to integrate planck x filter response over wavelength range of filter 
#temp input is in C 
#wavelength range limits are from manufacturer excel sheet 

def calculate_radiance(temp):
    
    T = temp + 273.15 #convert from c to K
    
    radiance, error = quad(integral_func_band4, 8e-6, 1.5e-5, args=(T,), limit=5000)
    print(temp)
    print(f"Integrated radiance: {radiance:.3e} W m^-2 sr^-1, error estimate: {error:.3e} ({error/radiance:.2%})")

    return(radiance*0.9981)


#%%
#open image arrays for HCS & UCS Calibration Hot TVAC test
image_array_hot = open_FITS('Hot_CIRIS_Cal_Transfer.fits')


#%%
#plot the first 20 images as pcolormesh

image_num = np.arange(0, 20, 1)

for i in image_num:
    
    plt.figure(figsize=(6, 5))
    plt.pcolormesh(image_array_hot[i][:, 422:471], cmap='rainbow')
    plt.title(f'Image {i}')
    cbar = plt.colorbar()
    cbar.ax.set_ylabel('DN')
    plt.show()


#%%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_hot = image_array_hot[2][:, 422:471] #science image DN for HCS
lab2_DN_HCS_hot = image_array_hot[12][:, 422:471] #science image DN for HCS after temp change 
onb1_DN_HCS_hot = image_array_hot[1][:, 422:471] #onboard cal image DN for HCS 
onb2_DN_HCS_hot = image_array_hot[11][:, 422:471] #onboard cal image DN for HCS after temp change 

lab1_DN_UCS_hot = image_array_hot[7][:, 422:471] #science image DN for UCS
lab2_DN_UCS_hot = image_array_hot[17][:, 422:471] #science image DN for UCS after temp change 
onb1_DN_UCS_hot = image_array_hot[6][:, 422:471] #onboard cal image DN for UCS 
onb2_DN_UCS_hot = image_array_hot[16][:, 422:471] #onboard cal image DN for UCS after temp change 


#%%
#take the average of the two leif temps and get the radiance of the NIST standard blackbodies 

lab1_rad_HCS_hot = calculate_radiance(60)
lab2_rad_HCS_hot = calculate_radiance(40)

lab1_rad_UCS_hot = calculate_radiance(50.8)
lab2_rad_UCS_hot = calculate_radiance(32)

print(lab1_rad_HCS_hot, lab2_rad_HCS_hot)
print(lab1_rad_UCS_hot, lab2_rad_UCS_hot)


#%%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_hot = (onb1_DN_HCS_hot) - (lab1_DN_HCS_hot)
diff2_DN_HCS_hot = (onb2_DN_HCS_hot) - (lab2_DN_HCS_hot)
diff1_DN_UCS_hot = (onb1_DN_UCS_hot) - (lab1_DN_UCS_hot)
diff2_DN_UCS_hot = (onb2_DN_UCS_hot) - (lab2_DN_UCS_hot)


#%%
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


#%%
x_DN_HCS_hot = np.array([
    lab1_DN_HCS_hot[320, 33], 
    lab2_DN_HCS_hot[320, 33], 
    onb1_DN_HCS_hot[320, 33], 
    onb2_DN_HCS_hot[320, 33]
]) 

y_rad_HCS_hot = np.array([
    lab1_rad_HCS_hot, 
    lab2_rad_HCS_hot, 
    onb_rad_HCS_hot[320, 33], 
    onb_rad_HCS_hot[320, 33]
])

# Fit line through first two points only (NIST)
nist_indices = [0, 1]
slope, intercept = np.polyfit(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], 1)
print(slope, intercept)
# Generate fit line for visualization
x_fit = np.linspace(32000, 33000, 100)
y_fit = slope * x_fit + intercept

# Create figure
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], color='blue', marker='o', s=100, label='NIST Standard Blackbody')

# Plot UCS points
ucs_indices = [2, 3]
plt.scatter(x_DN_HCS_hot[ucs_indices], y_rad_HCS_hot[ucs_indices], color='red', marker='^', s=100, label='Onboard Source (UCS)')

# Plot fitted line
plt.plot(x_fit, y_fit, 'k--', label='Linear Fit (NIST)')

# Axis labels
plt.xlabel('DN')
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)')

# Legend
plt.legend()

# Grid
#plt.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.show()


#%%
#open image arrays for HCS & UCS Calibration Ambient TVAC test
image_array_amb = open_FITS('Amb_CIRIS_Cal_Transfer.fits')


#%%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_amb = image_array_amb[7][:, 422:471] #science image DN for HCS
lab2_DN_HCS_amb = image_array_amb[17][:, 422:471] #science image DN for HCS after temp change 
onb1_DN_HCS_amb = image_array_amb[6][:, 422:471] #onboard cal image DN for HCS 
onb2_DN_HCS_amb = image_array_amb[16][:, 422:471] #onboard cal image DN for HCS after temp change 

lab1_DN_UCS_amb = image_array_amb[2][:, 422:471] #science image DN for UCS
lab2_DN_UCS_amb = image_array_amb[12][:, 422:471] #science image DN for UCS after temp change 
onb1_DN_UCS_amb = image_array_amb[1][:, 422:471] #onboard cal image DN for UCS 
onb2_DN_UCS_amb = image_array_amb[11][:, 422:471] #onboard cal image DN for UCS after temp change 


#%%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_amb = calculate_radiance(15)
lab2_rad_HCS_amb = calculate_radiance(34.99)
lab1_rad_UCS_amb = calculate_radiance(15)
lab2_rad_UCS_amb = calculate_radiance(26.49) 

print(lab1_rad_HCS_amb, lab2_rad_HCS_amb)
print(lab1_rad_UCS_amb, lab2_rad_UCS_amb) 


#%%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_amb = (onb1_DN_HCS_amb) - (lab1_DN_HCS_amb)
diff2_DN_HCS_amb = (onb2_DN_HCS_amb) - (lab2_DN_HCS_amb)
diff1_DN_UCS_amb = (onb1_DN_UCS_amb) - (lab1_DN_UCS_amb)
diff2_DN_UCS_amb = (onb2_DN_UCS_amb) - (lab2_DN_UCS_amb)


#%%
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


#%%
x_DN_HCS_amb = np.array([
    lab1_DN_HCS_amb[320, 33], 
    lab2_DN_HCS_amb[320, 33], 
    onb1_DN_HCS_amb[320, 33], 
    onb2_DN_HCS_amb[320, 33]
]) 

y_rad_HCS_amb = np.array([
    lab1_rad_HCS_amb, 
    lab2_rad_HCS_amb, 
    onb_rad_HCS_amb[320, 33], 
    onb_rad_HCS_amb[320, 33]
])

# Fit line through first two points only (NIST)
nist_indices = [0, 1]
slope, intercept = np.polyfit(x_DN_HCS_amb[nist_indices], y_rad_HCS_amb[nist_indices], 1)
print(slope, intercept)
# Generate fit line for visualization
x_fit = np.linspace(32600, 33000, 100)
y_fit = slope * x_fit + intercept

# Create figure
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_amb[nist_indices], y_rad_HCS_amb[nist_indices], color='blue', marker='o', s=100, label='NIST Standard Blackbody')

# Plot UCS points
ucs_indices = [2, 3]
plt.scatter(x_DN_HCS_amb[ucs_indices], y_rad_HCS_amb[ucs_indices], color='red', marker='^', s=100, label='Onboard Source (UCS)')

# Plot fitted line
plt.plot(x_fit, y_fit, 'k--', label='Linear Fit (NIST)')

# Axis labels
plt.xlabel('DN')
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)')

# Legend
plt.legend()

# Grid
#plt.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.show()


#%%
