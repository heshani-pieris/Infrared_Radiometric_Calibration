#%%
import numpy as np
from astropy.io import fits
import os
import pandas as pd
from scipy.interpolate import interp1d
import matplotlib.pyplot as plt
from scipy.integrate import quad
import matplotlib.patches as patches

#%%
def open_FITS(filename):
    
    # Location of FITS files
    #change filepath as needed
    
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
excel_path = os.path.join('../..', 'Band3_LV-CIRIS.xlsx')
df = pd.read_excel(excel_path, sheet_name='26', skiprows=9)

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
    
    radiance, error = quad(integral_func_band4, 7e-6, 8.6e-6, args=(T,), limit=5000)
    print(temp)
    print(f"Integrated radiance: {radiance:.3e} W m^-2 sr^-1, error estimate: {error:.3e} ({error/radiance:.2%})")

    return(radiance*0.9981)


#%%
#open image arrays for HCS & UCS Calibration Hot TVAC test
image_array_hot = open_FITS('Hot_CIRIS_Cal_Transfer.fits')

#%%
start = 251
end = 422

#%%
def create_image(image_array):
    
    image = np.arange(0, 10, 1) #number of images in one FITS file
    
    for i in image:
                
        #xticks = [0, 10, 20, 30, 40]

        #xticklabels = [422 + x for x in xticks]  # maps indices to pixel numbers

        plt.figure(figsize=(16, 4)) 

        plt.subplot(1, 2, 1)
        plt.pcolormesh(image_array[i][:, start:end], cmap='rainbow')
        
        rect = patches.Rectangle((35, 0), 10, 639, linewidth=2, edgecolor='white', facecolor='none')

        # Add the patch to the Axes
        plt.gca().add_patch(rect)
        #plt.xticks(ticks=xticks, labels=xticklabels)

        plt.title(f'Image {i+1}')
        cbar = plt.colorbar()
        cbar.ax.set_ylabel('DN')
        
        flattened_data = image_array[i][:, start:end].flatten()

        plt.subplot(1, 2, 2)
        plt.hist(flattened_data, bins=100, fc='k', ec='k');
        plt.show()
    
    return()


#%%
create_image(image_array_hot)


#%%
#assign corresponding band 3 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_hot = image_array_hot[2][:, start:end] #science image DN for HCS

onb1_DN_HCS_hota = image_array_hot[1][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_hotb = image_array_hot[4][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_hot = (onb1_DN_HCS_hota + onb1_DN_HCS_hotb) / 2

lab2_DN_HCS_hot = image_array_hot[12][:, start:end] #science image DN for HCS after temp change 

onb2_DN_HCS_hota = image_array_hot[11][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_hotb = image_array_hot[14][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_hot = (onb2_DN_HCS_hota + onb2_DN_HCS_hotb) / 2

lab1_DN_UCS_hot = image_array_hot[7][:, start:end] #science image DN for UCS

onb1_DN_UCS_hota = image_array_hot[6][:, start:end] #onboard cal image DN for UCS 
onb1_DN_UCS_hotb = image_array_hot[9][:, start:end] #onboard cal image DN for UCS 
onb1_DN_UCS_hot = (onb1_DN_UCS_hota + onb1_DN_UCS_hotb) / 2

lab2_DN_UCS_hot = image_array_hot[17][:, start:end] #science image DN for UCS after temp change 

onb2_DN_UCS_hota = image_array_hot[16][:, start:end] #onboard cal image DN for UCS after temp change 
onb2_DN_UCS_hotb = image_array_hot[19][:, start:end] #onboard cal image DN for UCS after temp change 
onb2_DN_UCS_hot = (onb2_DN_UCS_hota + onb2_DN_UCS_hotb) / 2


#%%
#take the average of the two leif temps and get the radiance of the NIST standard blackbodies 

lab1_rad_HCS_hot = calculate_radiance(59.988)

onb1_rad_HCS_hota = calculate_radiance(np.mean([60.00857971783982, 59.99649461468448]))
onb1_rad_HCS_hotb = calculate_radiance(np.mean([59.997986348122865, 59.90735494880546]))
onb1_rad_HCS_hot = (onb1_rad_HCS_hota + onb1_rad_HCS_hotb) / 2 #apparent radiance of HCS hot from set 1

lab2_rad_HCS_hot = calculate_radiance(39.998)

onb2_rad_HCS_hota = calculate_radiance(np.mean([60.02635121803141, 59.98201563330045]))
onb2_rad_HCS_hotb = calculate_radiance(np.mean([59.998508798543696, 59.982395327669906]))
onb2_rad_HCS_hot = (onb2_rad_HCS_hota + onb2_rad_HCS_hotb) / 2 #apparent radiance of HCS hot from set 2

lab1_rad_UCS_hot = calculate_radiance(50.810)

onb1_rad_UCS_hota = calculate_radiance(np.mean([50.80577366504855, 50.85008570995146]))
onb1_rad_UCS_hotb = calculate_radiance(np.mean([50.854114077669905, 50.803934395146]))
onb1_rad_UCS_hot = (onb1_rad_UCS_hota + onb1_rad_UCS_hotb) / 2 #apparent radiance of UCS hot from set 1

lab2_rad_UCS_hot = calculate_radiance(31.999)

onb2_rad_UCS_hota = calculate_radiance(np.mean([50.58066446569519, 50.62097260170006]))
onb2_rad_UCS_hotb = calculate_radiance(np.mean([50.54795813106796, 50.59227017597088]))
onb2_rad_UCS_hot = (onb2_rad_UCS_hota + onb2_rad_UCS_hotb) / 2 #apparent radiance of UCS hot from set 2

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

diff1_rad_HCS_hot = (onb1_rad_HCS_hot) - (lab1_rad_HCS_hot)
diff2_rad_HCS_hot = (onb2_rad_HCS_hot) - (lab2_rad_HCS_hot)

diff1_DN_UCS_hot = (onb1_DN_UCS_hot) - (lab1_DN_UCS_hot)
diff2_DN_UCS_hot = (onb2_DN_UCS_hot) - (lab2_DN_UCS_hot)

diff1_rad_UCS_hot = (onb1_rad_UCS_hot) - (lab1_rad_UCS_hot)
diff2_rad_UCS_hot = (onb2_rad_UCS_hot) - (lab2_rad_UCS_hot)

HCS_transferred_diff = diff1_rad_HCS_hot - ((diff2_rad_HCS_hot - diff1_rad_HCS_hot) / (diff2_DN_HCS_hot - diff1_DN_HCS_hot)) * diff1_DN_HCS_hot
UCS_transferred_diff = diff1_rad_UCS_hot - ((diff2_rad_UCS_hot - diff1_rad_UCS_hot) / (diff2_DN_UCS_hot - diff1_DN_UCS_hot)) * diff1_DN_UCS_hot


#%%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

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


#%%
x_DN_HCS_hot = np.array([
    np.mean(diff1_DN_HCS_hot[:, 35:46]), 
    np.mean(diff2_DN_HCS_hot[:, 35:46]),
    0
]) 

x_DN_UCS_hot = np.array([
    np.mean(diff1_DN_UCS_hot[:, 35:46]), 
    np.mean(diff2_DN_UCS_hot[:, 35:46]),
    0
])

y_rad_HCS_hot = np.array([
    diff1_rad_HCS_hot, 
    diff2_rad_HCS_hot,
    np.mean(HCS_transferred_diff[:, 35:46])
])

y_rad_UCS_hot = np.array([
    diff1_rad_UCS_hot, 
    diff2_rad_UCS_hot, 
    np.mean(UCS_transferred_diff[:, 35:46])
])

nist_indices = [0, 1]
cal_indices = [2]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_hot[nist_indices], y_rad_UCS_hot[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

x_fit_HCS = np.linspace(-100, 800, 100)
x_fit_UCS = np.linspace(-100, 700, 100)

y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], color='blue', marker='o', s=100, label='HCS Calibration Transfer')
plt.scatter(x_DN_HCS_hot[cal_indices], y_rad_HCS_hot[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')

plt.scatter(x_DN_UCS_hot[nist_indices], y_rad_UCS_hot[nist_indices], color='green', marker='o', s=100, label='UCS Calibration Transfer')
plt.scatter(x_DN_UCS_hot[cal_indices], y_rad_UCS_hot[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')
plt.plot(x_fit_UCS, y_fit_UCS, 'b:', label='UCS Cal Transfer')

plt.title('HCS & UCS Calibration Transfer from Hot TVAC Test')
plt.ylabel('Radiance Difference (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.xlabel('Signal Difference (DN)', fontsize=13)
plt.legend()

#plt.savefig('hcs_hot_lv.jpg', bbox_inches='tight', dpi=400)


#%%
x_DN_HCS_hot = np.array([
    np.mean(diff1_DN_HCS_hot[:, 35:46]), 
    np.mean(diff2_DN_HCS_hot[:, 35:46]),
    0
])

x_DN_UCS_hot = np.array([
    np.mean(diff1_DN_UCS_hot[:, 35:46]), 
    np.mean(diff2_DN_UCS_hot[:, 35:46]),
    0
])

y_rad_HCS_hot = np.array([
    lab1_rad_HCS_hot, 
    lab2_rad_HCS_hot,
    np.mean(onb_rad_HCS_hot[:, 35:46])
])

y_rad_UCS_hot = np.array([
    diff1_rad_UCS_hot, 
    diff2_rad_UCS_hot, 
    np.mean(UCS_transferred_diff[:, 35:46])
])

nist_indices = [0, 1]
cal_indices = [2]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_hot[nist_indices], y_rad_UCS_hot[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

x_fit_HCS = np.linspace(-100, 800, 100)
x_fit_UCS = np.linspace(-100, 700, 100)

y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], color='blue', marker='o', s=100, label='HCS Calibration Transfer')
plt.scatter(x_DN_HCS_hot[cal_indices], y_rad_HCS_hot[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')

#plt.scatter(x_DN_UCS_hot[nist_indices], y_rad_UCS_hot[nist_indices], color='green', marker='o', s=100, label='UCS Calibration Transfer')
#plt.scatter(x_DN_UCS_hot[cal_indices], y_rad_UCS_hot[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')
#plt.plot(x_fit_UCS, y_fit_UCS, 'b:', label='UCS Cal Transfer')

plt.title('HCS Calibration Transfer from Hot TVAC Test')
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.xlabel('Signal Difference (DN)', fontsize=13)
plt.legend()

#plt.savefig('hcs_hot_lv1.jpg', bbox_inches='tight', dpi=400)


#%%
x_DN_HCS_hot = np.array([
    np.mean(lab1_DN_HCS_hot[:, 35:46]), 
    np.mean(lab2_DN_HCS_hot[:, 35:46]), 
    np.mean(onb1_DN_HCS_hot[:, 35:46]), 
    np.mean(onb2_DN_HCS_hot[:, 35:46])
]) 

y_rad_HCS_hot = np.array([
    lab1_rad_HCS_hot, 
    lab2_rad_HCS_hot, 
    np.mean(onb_rad_HCS_hot[:, 35:46]), 
    np.mean(onb_rad_HCS_hot[:, 35:46])
])

x_DN_UCS_hot = np.array([
    np.mean(lab1_DN_UCS_hot[:, 35:46]), 
    np.mean(lab2_DN_UCS_hot[:, 35:46]), 
    np.mean(onb1_DN_UCS_hot[:, 35:46]), 
    np.mean(onb2_DN_UCS_hot[:, 35:46])
]) 

y_rad_UCS_hot = np.array([
    lab1_rad_UCS_hot, 
    lab2_rad_UCS_hot, 
    np.mean(onb_rad_UCS_hot[:, 35:46]), 
    np.mean(onb_rad_UCS_hot[:, 35:46])
])

# Fit line through first two points only (NIST)
nist_indices = [0, 1]
cal_indices = [2, 3]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_hot[nist_indices], y_rad_UCS_hot[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

# Generate fit line for visualization
x_fit_HCS = np.linspace(32000, 32900, 100)
y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS

x_fit_UCS = np.linspace(32100, 32850, 100)
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

# Create figure
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_hot[nist_indices], y_rad_HCS_hot[nist_indices], color='blue', marker='o', s=100, label='External Blackbody for HCS')
plt.scatter(x_DN_UCS_hot[nist_indices], y_rad_UCS_hot[nist_indices], color='green', marker='o', s=100, label='External Blackbody for UCS')

# Plot UCS points
plt.scatter(x_DN_HCS_hot[cal_indices], y_rad_HCS_hot[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')
plt.scatter(x_DN_UCS_hot[cal_indices], y_rad_UCS_hot[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

# Plot fitted line
plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')
plt.plot(x_fit_UCS, y_fit_UCS, 'b:', label='UCS Cal Transfer')

# Axis labels
plt.xlabel('DN', fontsize=13)
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)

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
create_image(image_array_amb)


#%%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_amb = image_array_amb[7][:, start:end] #science image DN for HCS
lab2_DN_HCS_amb = image_array_amb[17][:, start:end] #science image DN for HCS after temp change 

onb1_DN_HCS_amba = image_array_amb[6][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_ambb = image_array_amb[9][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_amb = (onb1_DN_HCS_amba + onb1_DN_HCS_ambb) / 2

onb2_DN_HCS_amba = image_array_amb[16][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_ambb = image_array_amb[19][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_amb = (onb2_DN_HCS_amba + onb2_DN_HCS_ambb) / 2

lab1_DN_UCS_amb = image_array_amb[2][:, start:end] #science image DN for UCS
lab2_DN_UCS_amb = image_array_amb[12][:, start:end] #science image DN for UCS after temp change 

onb1_DN_UCS_amba = image_array_amb[1][:, start:end] #onboard cal image DN for UCS 
onb1_DN_UCS_ambb = image_array_amb[4][:, start:end] #onboard cal image DN for UCS 
onb1_DN_UCS_amb = (onb1_DN_UCS_amba + onb1_DN_UCS_ambb) / 2

onb2_DN_UCS_amba = image_array_amb[11][:, start:end] #onboard cal image DN for UCS after temp change 
onb2_DN_UCS_ambb = image_array_amb[14][:, start:end] #onboard cal image DN for UCS after temp change 
onb2_DN_UCS_amb = (onb2_DN_UCS_amba + onb2_DN_UCS_ambb) / 2


#%%
#take the average of the two leif temps and get the radiance of the NIST standard
#blackbodies
lab1_rad_HCS_amb = calculate_radiance(15.000)

onb1_rad_HCS_amba = calculate_radiance(np.mean([34.98509479751252, 34.9589143788867]))
onb1_rad_HCS_ambb = calculate_radiance(np.mean([35.0139306029579, 35.0106339576856]))
onb1_rad_HCS_amb = (onb1_rad_HCS_amba + onb1_rad_HCS_ambb) / 2

lab2_rad_HCS_amb = calculate_radiance(34.981)

onb2_rad_HCS_amba = calculate_radiance(np.mean([34.98308091915669, 34.97301152737754]))
onb2_rad_HCS_ambb = calculate_radiance(np.mean([34.97905316244503, 34.96898377066587]))
onb2_rad_HCS_amb = (onb2_rad_HCS_amba + onb2_rad_HCS_ambb) / 2

lab1_rad_UCS_amb = calculate_radiance(15.002)

onb1_rad_UCS_amba = calculate_radiance(np.mean([26.504603355348067, 26.546936536855696]))
onb1_rad_UCS_ambb = calculate_radiance(np.mean([26.478472622478392, 26.522775502464924]))
onb1_rad_UCS_amb = (onb1_rad_UCS_amba + onb1_rad_UCS_ambb) / 2

lab2_rad_UCS_amb = calculate_radiance(26.487) 

onb2_rad_UCS_amba = calculate_radiance(np.mean([26.528819581374194, 26.57312490520249]))
onb2_rad_UCS_ambb = calculate_radiance(np.mean([26.526807841055586, 26.571109805111107]))
onb2_rad_UCS_amb = (onb2_rad_UCS_amba + onb2_rad_UCS_ambb) / 2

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

diff1_rad_HCS_amb = (onb1_rad_HCS_amb) - (lab1_rad_HCS_amb)
diff2_rad_HCS_amb = (onb2_rad_HCS_amb) - (lab2_rad_HCS_amb)

diff1_DN_UCS_amb = (onb1_DN_UCS_amb) - (lab1_DN_UCS_amb)
diff2_DN_UCS_amb = (onb2_DN_UCS_amb) - (lab2_DN_UCS_amb)

diff1_rad_UCS_amb = (onb1_rad_UCS_amb) - (lab1_rad_UCS_amb)
diff2_rad_UCS_amb = (onb2_rad_UCS_amb) - (lab2_rad_UCS_amb)

HCS_transferred_diff_amb = diff1_rad_HCS_amb - ((diff2_rad_HCS_amb - diff1_rad_HCS_amb) / (diff2_DN_HCS_amb - diff1_DN_HCS_amb)) * diff1_DN_HCS_amb
UCS_transferred_diff_amb = diff1_rad_UCS_amb - ((diff2_rad_UCS_amb - diff1_rad_UCS_amb) / (diff2_DN_UCS_amb - diff1_DN_UCS_amb)) * diff1_DN_UCS_amb


#%%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

#output np.nan for instances where the denominator is equal to zero 

#true radiance of HCS amb
with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_amb = diff2_DN_HCS_amb - diff1_DN_HCS_amb
        onb_rad_HCS_amb = np.where(
            denom_HCS_amb != 0,
            (lab1_rad_HCS_amb * diff2_DN_HCS_amb - diff1_DN_HCS_amb * lab2_rad_HCS_amb) / denom_HCS_amb,
            np.nan
        )

#true radiance of UCS amb
with np.errstate(divide='ignore', invalid='ignore'):
        denom_UCS_amb = diff2_DN_UCS_amb - diff1_DN_UCS_amb
        onb_rad_UCS_amb = np.where(
            denom_UCS_amb != 0,
            (lab1_rad_UCS_amb * diff2_DN_UCS_amb - diff1_DN_UCS_amb * lab2_rad_UCS_amb) / denom_UCS_amb,
            np.nan
        )


#%%
x_DN_HCS_amb = np.array([
    np.mean(diff1_DN_HCS_amb[:, 35:46]), 
    np.mean(diff2_DN_HCS_amb[:, 35:46]),
    0
]) 

x_DN_UCS_amb = np.array([
    np.mean(diff1_DN_UCS_amb[:, 35:46]), 
    np.mean(diff2_DN_UCS_amb[:, 35:46]),
    0
])

y_rad_HCS_amb = np.array([
    diff1_rad_HCS_amb, 
    diff2_rad_HCS_amb,
    np.mean(HCS_transferred_diff_amb[:, 35:46])
])

y_rad_UCS_amb = np.array([
    diff1_rad_UCS_amb, 
    diff2_rad_UCS_amb, 
    np.mean(UCS_transferred_diff_amb[:, 35:46])
])

nist_indices = [0, 1]
cal_indices = [2]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_amb[nist_indices], y_rad_HCS_amb[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_amb[nist_indices], y_rad_UCS_amb[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

x_fit_HCS = np.linspace(-100, 1000, 100)
x_fit_UCS = np.linspace(-100, 600, 100)

y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_amb[nist_indices], y_rad_HCS_amb[nist_indices], color='blue', marker='o', s=100, label='HCS Calibration Transfer')
plt.scatter(x_DN_HCS_amb[cal_indices], y_rad_HCS_amb[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')

plt.scatter(x_DN_UCS_amb[nist_indices], y_rad_UCS_amb[nist_indices], color='green', marker='o', s=100, label='UCS Calibration Transfer')
plt.scatter(x_DN_UCS_amb[cal_indices], y_rad_UCS_amb[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

plt.plot(x_fit_HCS, y_fit_HCS, 'k--', zorder=0, label='HCS Cal Transfer')
plt.plot(x_fit_UCS, y_fit_UCS, 'b:', zorder=0, label='UCS Cal Transfer')

plt.title('HCS & UCS Calibration Transfer from Ambient TVAC Test')
plt.ylabel('Radiance Difference (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.xlabel('Signal Difference (DN)', fontsize=13)
plt.legend()


#%%
x_DN_HCS_amb = np.array([
    np.mean(lab1_DN_HCS_amb[:, 35:46]), 
    np.mean(lab2_DN_HCS_amb[:, 35:46]), 
    np.mean(onb1_DN_HCS_amb[:, 35:46]), 
    np.mean(onb2_DN_HCS_amb[:, 35:46])
]) 

y_rad_HCS_amb = np.array([
    lab1_rad_HCS_amb, 
    lab2_rad_HCS_amb, 
    np.mean(onb_rad_HCS_amb[:, 35:46]), 
    np.mean(onb_rad_HCS_amb[:, 35:46])
])

x_DN_UCS_amb = np.array([
    np.mean(lab1_DN_UCS_amb[:, 35:46]), 
    np.mean(lab2_DN_UCS_amb[:, 35:46]), 
    np.mean(onb1_DN_UCS_amb[:, 35:46]), 
    np.mean(onb2_DN_UCS_amb[:, 35:46])
]) 

y_rad_UCS_amb = np.array([
    lab1_rad_UCS_amb, 
    lab2_rad_UCS_amb, 
    np.mean(onb_rad_UCS_amb[:, 35:46]), 
    np.mean(onb_rad_UCS_amb[:, 35:46])
])

# Fit line through first two points only (NIST)
nist_indices = [0, 1]
cal_indices = [2, 3]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_amb[nist_indices], y_rad_HCS_amb[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_amb[nist_indices], y_rad_UCS_amb[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

# Generate fit line for visualization
x_fit_HCS = np.linspace(31820, 32850, 100)
y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS

x_fit_UCS = np.linspace(32250, 32850, 100)
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

# Create figure
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_amb[nist_indices], y_rad_HCS_amb[nist_indices], color='blue', marker='o', s=100, label='External Blackbody for HCS')
plt.scatter(x_DN_UCS_amb[nist_indices], y_rad_UCS_amb[nist_indices], color='green', marker='o', s=100, label='External Blackbody for UCS')

# Plot UCS points
plt.scatter(x_DN_HCS_amb[cal_indices], y_rad_HCS_amb[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')
plt.scatter(x_DN_UCS_amb[cal_indices], y_rad_UCS_amb[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

# Plot fitted line
plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')
plt.plot(x_fit_UCS, y_fit_UCS, 'b:', label='UCS Cal Transfer')

# Axis labels
plt.xlabel('DN', fontsize=13)
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)

# Legend
plt.legend()

# Grid
#plt.grid(True, linestyle='--', alpha=0.5)
plt.title('HCS & UCS Calibration Transfer from Ambient TVAC Test')

plt.tight_layout()
plt.show()


#%%
#open image arrays for HCS & UCS Calibration Ambient TVAC test
image_array_cold = open_FITS('Cold_CIRIS_Cal_Transfer.fits')


#%%
create_image(image_array_cold)


#%%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_cold = image_array_cold[7][:, start:end] #science image DN for HCS
lab2_DN_HCS_cold = image_array_cold[17][:, start:end] #science image DN for HCS after temp change 

onb1_DN_HCS_colda = image_array_cold[6][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_coldb = image_array_cold[9][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_cold = (onb1_DN_HCS_colda + onb1_DN_HCS_coldb) / 2

onb2_DN_HCS_colda = image_array_cold[16][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_coldb = image_array_cold[19][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_cold = (onb2_DN_HCS_colda + onb2_DN_HCS_coldb) / 2

lab1_DN_UCS_cold = image_array_cold[2][:, start:end] #science image DN for UCS
lab2_DN_UCS_cold = image_array_cold[12][:, start:end] #science image DN for UCS after temp change 

onb1_DN_UCS_colda = image_array_cold[1][:, start:end] #onboard cal image DN for UCS 
onb1_DN_UCS_coldb = image_array_cold[4][:, start:end] #onboard cal image DN for UCS 
onb1_DN_UCS_cold = (onb1_DN_UCS_colda + onb1_DN_UCS_coldb) / 2

onb2_DN_UCS_colda = image_array_cold[11][:, start:end] #onboard cal image DN for UCS after temp change 
onb2_DN_UCS_coldb = image_array_cold[14][:, start:end] #onboard cal image DN for UCS after temp change 
onb2_DN_UCS_cold = (onb2_DN_UCS_colda + onb2_DN_UCS_coldb) / 2


#%%
#take the average of the two leif temps and get the radiance of the NIST standard blackbodies 

lab1_rad_HCS_cold = calculate_radiance(-9.921)

onb1_rad_HCS_colda = calculate_radiance(np.mean([-9.913432312953539, -9.895989323546587]))
onb1_rad_HCS_coldb = calculate_radiance(np.mean([-9.90761798315122, -9.90761798315122]))
onb1_rad_HCS_cold = (onb1_rad_HCS_colda + onb1_rad_HCS_coldb) / 2

lab2_rad_HCS_cold = calculate_radiance(10.07)

onb2_rad_HCS_colda = calculate_radiance(np.mean([-9.912605504587155, -9.89322602168474]))
onb2_rad_HCS_coldb = calculate_radiance(np.mean([-9.899865543414798, -9.88629877387605]))
onb2_rad_HCS_cold = (onb2_rad_HCS_colda + onb2_rad_HCS_coldb) / 2

lab1_rad_UCS_cold = calculate_radiance(-19.246)

onb1_rad_UCS_colda = calculate_radiance(np.mean([-19.291946284093754, -19.212483776795395]))
onb1_rad_UCS_coldb = calculate_radiance(np.mean([-19.278134666666666, -19.198744999999995]))
onb1_rad_UCS_cold = (onb1_rad_UCS_colda + onb1_rad_UCS_coldb) / 2

lab2_rad_UCS_cold = calculate_radiance(0.716)

onb2_rad_UCS_colda = calculate_radiance(np.mean([-19.21088140116764, -19.12948757297748]))
onb2_rad_UCS_coldb = calculate_radiance(np.mean([-19.210545666861286, -19.127206939694716]))
onb2_rad_UCS_cold = (onb2_rad_UCS_colda + onb2_rad_UCS_coldb) / 2

print(lab1_rad_HCS_cold, lab2_rad_HCS_cold)
print(lab1_rad_UCS_cold, lab2_rad_UCS_cold)


#%%
#define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
#x1a = first onboard image's DN
#x1b = first external image's DN
#x2a = second onboard image's DN 
#x2b = second external image's DN 

diff1_DN_HCS_cold = (onb1_DN_HCS_cold) - (lab1_DN_HCS_cold)
diff2_DN_HCS_cold = (onb2_DN_HCS_cold) - (lab2_DN_HCS_cold)

diff1_rad_HCS_cold = (onb1_rad_HCS_cold) - (lab1_rad_HCS_cold)
diff2_rad_HCS_cold = (onb2_rad_HCS_cold) - (lab2_rad_HCS_cold)

diff1_DN_UCS_cold = (onb1_DN_UCS_cold) - (lab1_DN_UCS_cold)
diff2_DN_UCS_cold = (onb2_DN_UCS_cold) - (lab2_DN_UCS_cold)

diff1_rad_UCS_cold = (onb1_rad_UCS_cold) - (lab1_rad_UCS_cold)
diff2_rad_UCS_cold = (onb2_rad_UCS_cold) - (lab2_rad_UCS_cold)

HCS_transferred_diff_cold = diff1_rad_HCS_cold - ((diff2_rad_HCS_cold - diff1_rad_HCS_cold) / (diff2_DN_HCS_cold - diff1_DN_HCS_cold)) * diff1_DN_HCS_cold
UCS_transferred_diff_cold = diff1_rad_UCS_cold - ((diff2_rad_UCS_cold - diff1_rad_UCS_cold) / (diff2_DN_UCS_cold - diff1_DN_UCS_cold)) * diff1_DN_UCS_cold


#%%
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


#%%
x_DN_HCS_cold = np.array([
    np.mean(diff1_DN_HCS_cold[:, 35:46]), 
    np.mean(diff2_DN_HCS_cold[:, 35:46]),
    0
])
#print(x_DN_HCS_amb)
x_DN_UCS_cold = np.array([
    np.mean(diff1_DN_UCS_cold[:, 35:46]), 
    np.mean(diff2_DN_UCS_cold[:, 35:46]),
    0
])
#print(x_DN_UCS_amb)
y_rad_HCS_cold = np.array([
    diff1_rad_HCS_cold, 
    diff2_rad_HCS_cold,
    np.mean(HCS_transferred_diff_cold[:, 35:46])
])

y_rad_UCS_cold = np.array([
    diff1_rad_UCS_cold, 
    diff2_rad_UCS_cold, 
    np.mean(UCS_transferred_diff_cold[:, 35:46])
])

nist_indices = [0, 1]
cal_indices = [2]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_cold[nist_indices], y_rad_HCS_cold[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_cold[nist_indices], y_rad_UCS_cold[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

x_fit_HCS = np.linspace(-750, 50, 100)
x_fit_UCS = np.linspace(-620, 50, 100)

y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_cold[nist_indices], y_rad_HCS_cold[nist_indices], color='blue', marker='o', s=100, label='HCS Calibration Transfer')
plt.scatter(x_DN_HCS_cold[cal_indices], y_rad_HCS_cold[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')

plt.scatter(x_DN_UCS_cold[nist_indices], y_rad_UCS_cold[nist_indices], color='green', marker='o', s=100, label='UCS Calibration Transfer')
plt.scatter(x_DN_UCS_cold[cal_indices], y_rad_UCS_cold[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

plt.plot(x_fit_HCS, y_fit_HCS, 'k--', zorder=0, label='HCS Cal Transfer')
plt.plot(x_fit_UCS, y_fit_UCS, 'b:', zorder=0, label='UCS Cal Transfer')

plt.title('HCS & UCS Calibration Transfer from Cold TVAC Test')
plt.ylabel('Radiance Difference (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.xlabel('Signal Difference (DN)', fontsize=13)
plt.legend()


#%%
x_DN_HCS_cold = np.array([
    np.mean(lab1_DN_HCS_cold[:, 35:46]), 
    np.mean(lab2_DN_HCS_cold[:, 35:46]), 
    np.mean(onb1_DN_HCS_cold[:, 35:46]), 
    np.mean(onb2_DN_HCS_cold[:, 35:46])
]) 

y_rad_HCS_cold = np.array([
    lab1_rad_HCS_cold, 
    lab2_rad_HCS_cold, 
    np.mean(onb_rad_HCS_cold[:, 35:46]), 
    np.mean(onb_rad_HCS_cold[:, 35:46])
])

x_DN_UCS_cold = np.array([
    np.mean(lab1_DN_UCS_cold[:, 35:46]), 
    np.mean(lab2_DN_UCS_cold[:, 35:46]), 
    np.mean(onb1_DN_UCS_cold[:, 35:46]), 
    np.mean(onb2_DN_UCS_cold[:, 35:46])
]) 

y_rad_UCS_cold = np.array([
    lab1_rad_UCS_cold, 
    lab2_rad_UCS_cold, 
    np.mean(onb_rad_UCS_cold[:, 35:46]), 
    np.mean(onb_rad_UCS_cold[:, 35:46])
])

# Fit line through first two points only (NIST)
nist_indices = [0, 1]
cal_indices = [2, 3]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_cold[nist_indices], y_rad_HCS_cold[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS_cold[nist_indices], y_rad_UCS_cold[nist_indices], 1)
print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

# Generate fit line for visualization
x_fit_HCS = np.linspace(32600, 33500, 100)
y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS

x_fit_UCS = np.linspace(32600, 33500, 100)
y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

# Create figure
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_cold[nist_indices], y_rad_HCS_cold[nist_indices], color='blue', marker='o', s=100, label='External Blackbody for HCS')
plt.scatter(x_DN_UCS_cold[nist_indices], y_rad_UCS_cold[nist_indices], color='green', marker='o', s=100, label='External Blackbody for UCS')

# Plot UCS points
plt.scatter(x_DN_HCS_cold[cal_indices], y_rad_HCS_cold[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')
plt.scatter(x_DN_UCS_cold[cal_indices], y_rad_UCS_cold[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

# Plot fitted line
plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')
plt.plot(x_fit_UCS, y_fit_UCS, 'b:', label='UCS Cal Transfer')

# Axis labels
plt.xlabel('DN', fontsize=13)
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)

# Legend
plt.legend()

# Grid
#plt.grid(True, linestyle='--', alpha=0.5)
plt.title('HCS & UCS Calibration Transfer from Cold TVAC Test')

plt.tight_layout()
plt.show()


#%%
#open image arrays for HCS & UCS Calibration Ambient TVAC test
image_array_ramp = open_FITS('Ramp_CIRIS_Cal_Transfer.fits')


#%%
create_image(image_array_ramp)


#%%
#assign corresponding band 4 image array for the two onboard sources and two external NIST sources

lab1_DN_HCS_ramp = image_array_ramp[2][:, start:end] #science image DN for HCS

onb1_DN_HCS_rampa = image_array_ramp[1][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_rampb = image_array_ramp[4][:, start:end] #onboard cal image DN for HCS 
onb1_DN_HCS_ramp = (onb1_DN_HCS_rampa + onb1_DN_HCS_rampb) / 2

lab2_DN_HCS_ramp = image_array_ramp[7][:, start:end] #science image DN for HCS after temp change 

onb2_DN_HCS_rampa = image_array_ramp[6][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_rampb = image_array_ramp[9][:, start:end] #onboard cal image DN for HCS after temp change 
onb2_DN_HCS_ramp = (onb2_DN_HCS_rampa + onb2_DN_HCS_rampb) / 2


#%%
#take the average of the two leif temps and get the radiance of the NIST standard blackbodies 

lab1_rad_HCS_ramp = calculate_radiance(15.06)

onb1_rad_HCS_rampa = calculate_radiance(np.mean([15.047672656419131, 15.065169950205679]))
onb1_rad_HCS_rampb = calculate_radiance(np.mean([15.078778956484093, 15.072946525221916]))
onb1_rad_HCS_ramp = (onb1_rad_HCS_rampa + onb1_rad_HCS_rampb) / 2

lab2_rad_HCS_ramp = calculate_radiance(35.07)

onb2_rad_HCS_rampa = calculate_radiance(np.mean([15.091766998700741, 15.08982243395409]))
onb2_rad_HCS_rampb = calculate_radiance(np.mean([15.128723011825969, 15.124825865248994]))
onb2_rad_HCS_ramp = (onb2_rad_HCS_rampa + onb2_rad_HCS_rampb) / 2

print(lab1_rad_HCS_ramp, lab2_rad_HCS_ramp)


#%%
diff1_DN_HCS_ramp = (onb1_DN_HCS_ramp) - (lab1_DN_HCS_ramp)
diff2_DN_HCS_ramp = (onb2_DN_HCS_ramp) - (lab2_DN_HCS_ramp)

diff1_rad_HCS_ramp = (onb1_rad_HCS_ramp) - (lab1_rad_HCS_ramp)
diff2_rad_HCS_ramp = (onb2_rad_HCS_ramp) - (lab2_rad_HCS_ramp)

HCS_transferred_diff_ramp = diff1_rad_HCS_ramp - ((diff2_rad_HCS_ramp - diff1_rad_HCS_ramp) / (diff2_DN_HCS_ramp - diff1_DN_HCS_ramp)) * diff1_DN_HCS_ramp


#%%
#onb_radc = (lab1_radc * diff2_DNc - diff1_DNc * lab2_radc) / (diff2_DNc - diff1_DNc)

#output np.nan for instances where the denominator is equal to zero 

with np.errstate(divide='ignore', invalid='ignore'):
        denom_HCS_ramp = diff2_DN_HCS_ramp - diff1_DN_HCS_ramp
        onb_rad_HCS_ramp = np.where(
            denom_HCS_ramp != 0,
            (lab1_rad_HCS_ramp * diff2_DN_HCS_ramp - diff1_DN_HCS_ramp * lab2_rad_HCS_ramp) / denom_HCS_ramp,
            np.nan
        )


#%%
x_DN_HCS_ramp = np.array([
    np.mean(diff1_DN_HCS_ramp[:, 35:46]), 
    np.mean(diff2_DN_HCS_ramp[:, 35:46]),
    0
])

y_rad_HCS_ramp = np.array([
    diff1_rad_HCS_ramp, 
    diff2_rad_HCS_ramp,
    np.mean(HCS_transferred_diff_ramp[:, 35:46])
])

nist_indices = [0, 1]
cal_indices = [2]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_ramp[nist_indices], y_rad_HCS_ramp[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

x_fit_HCS = np.linspace(-1000, 50, 100)

y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS

plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_ramp[nist_indices], y_rad_HCS_ramp[nist_indices], color='blue', marker='o', s=100, label='HCS Calibration Transfer')
plt.scatter(x_DN_HCS_ramp[cal_indices], y_rad_HCS_ramp[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')

plt.plot(x_fit_HCS, y_fit_HCS, 'k--', zorder=0, label='HCS Cal Transfer')

plt.title('HCS & UCS Calibration Transfer from Ramp-to-Ambient TVAC Test')
plt.ylabel('Radiance Difference (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.xlabel('Signal Difference (DN)', fontsize=13)
plt.legend()


#%%
x_DN_HCS_ramp = np.array([
    np.mean(lab1_DN_HCS_ramp[:, 35:46]), 
    np.mean(lab2_DN_HCS_ramp[:, 35:46]), 
    np.mean(onb1_DN_HCS_ramp[:, 35:46]), 
    np.mean(onb2_DN_HCS_ramp[:, 35:46])
]) 

y_rad_HCS_ramp = np.array([
    lab1_rad_HCS_ramp, 
    lab2_rad_HCS_ramp, 
    np.mean(onb_rad_HCS_ramp[:, 35:46]), 
    np.mean(onb_rad_HCS_ramp[:, 35:46])
])

# Fit line through first two points only (NIST)
nist_indices = [0, 1]
cal_indices = [2, 3]

slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS_ramp[nist_indices], y_rad_HCS_ramp[nist_indices], 1)
print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

# Generate fit line for visualization
x_fit_HCS = np.linspace(32700, 33700, 100)
y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS

# Create figure
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(x_DN_HCS_ramp[nist_indices], y_rad_HCS_ramp[nist_indices], color='blue', marker='o', s=100, label='External Blackbody for HCS')

# Plot UCS points
plt.scatter(x_DN_HCS_ramp[cal_indices], y_rad_HCS_ramp[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')

# Plot fitted line
plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')

# Axis labels
plt.xlabel('DN', fontsize=13)
plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)

# Legend
plt.legend()

# Grid
#plt.grid(True, linestyle='--', alpha=0.5)
plt.title('HCS & UCS Calibration Transfer from Ramp-to-Ambient TVAC Test')

plt.tight_layout()
plt.show()


#%%
def convert2array(num):
    
    new_array = np.full_like(onb_rad_HCS_amb, num)

    return(new_array)


#%%
app_rad_HCS_nums = np.array((onb1_rad_HCS_amb, onb2_rad_HCS_amb, onb1_rad_HCS_cold, onb2_rad_HCS_cold, onb1_rad_HCS_hot, onb2_rad_HCS_hot, onb1_rad_HCS_ramp, onb2_rad_HCS_ramp))

app_rad_HCS = []
for i in app_rad_HCS_nums:
    
    new_array = convert2array(i)
    app_rad_HCS.append(new_array)
    
app_rad_HCS = np.array(app_rad_HCS)


#%%
true_rad_HCS = np.array((onb_rad_HCS_amb, onb_rad_HCS_amb, onb_rad_HCS_cold, onb_rad_HCS_cold, onb_rad_HCS_hot, onb_rad_HCS_hot, onb_rad_HCS_ramp, onb_rad_HCS_ramp))
print((true_rad_HCS[0]))


#%%
# Means along the 8-point axis
app_rad_HCS_mean = np.mean(app_rad_HCS, axis=0)   # (640,48)
true_rad_HCS_mean = np.mean(true_rad_HCS, axis=0)

# Compute slope
slope_HCS = np.sum((app_rad_HCS - app_rad_HCS_mean) * (true_rad_HCS - true_rad_HCS_mean), axis=0) / np.sum((app_rad_HCS - app_rad_HCS_mean)**2, axis=0)

# Compute intercept
intercept_HCS = true_rad_HCS_mean - slope_HCS * app_rad_HCS_mean

#np.save('HCS_slope_lv.npy', slope_HCS)
#np.save('HCS_intercept_lv.npy', intercept_HCS)


#%%
app_rad_UCS_nums = np.array((onb1_rad_UCS_amb, onb2_rad_UCS_amb, onb1_rad_UCS_cold, onb2_rad_UCS_cold, onb1_rad_UCS_hot, onb2_rad_UCS_hot))

app_rad_UCS = []

for i in app_rad_UCS_nums:
    
    new_array = convert2array(i)
    app_rad_UCS.append(new_array)
    
app_rad_UCS = np.array(app_rad_UCS)


#%%
true_rad_UCS = np.array((onb_rad_UCS_amb, onb_rad_UCS_amb, onb_rad_UCS_cold, onb_rad_UCS_cold, onb_rad_UCS_hot, onb_rad_UCS_hot))


#%%
# Means along the 8-point axis
app_rad_UCS_mean = np.mean(app_rad_UCS, axis=0)   # (640,48)
true_rad_UCS_mean = np.mean(true_rad_UCS, axis=0)

# Compute slope
slope_UCS = np.sum((app_rad_UCS - app_rad_UCS_mean) * (true_rad_UCS - true_rad_UCS_mean), axis=0) / np.sum((app_rad_UCS - app_rad_UCS_mean)**2, axis=0)
print(slope_UCS)
# Compute intercept
intercept_UCS = true_rad_UCS_mean - slope_UCS * app_rad_UCS_mean
print(intercept_UCS)
#np.save('UCS_slope_lv.npy', slope_UCS)
#np.save('UCS_intercept_lv.npy', intercept_UCS)


#%%
def get_mean(array):
    
    slice_mean = np.mean(array[:, 35:46])
    
    return(slice_mean)
    

#%%
app_rad_HCS = np.array((onb1_rad_HCS_amb, onb2_rad_HCS_amb, onb1_rad_HCS_cold, onb2_rad_HCS_cold, onb1_rad_HCS_hot, onb2_rad_HCS_hot))#, onb1_rad_HCS_ramp, onb2_rad_HCS_ramp))
print(app_rad_HCS)
true_rad_HCS = np.array((get_mean(onb_rad_HCS_amb), get_mean(onb_rad_HCS_amb), get_mean(onb_rad_HCS_cold), get_mean(onb_rad_HCS_cold), get_mean(onb_rad_HCS_hot), get_mean(onb_rad_HCS_hot)))#, get_mean(onb_rad_HCS_ramp), get_mean(onb_rad_HCS_ramp)))

idx_HCS = np.argsort(app_rad_HCS)
app_rad_HCS = app_rad_HCS[idx_HCS]
true_rad_HCS = true_rad_HCS[idx_HCS]

app_rad_UCS = np.array((onb1_rad_UCS_amb, onb2_rad_UCS_amb, onb1_rad_UCS_cold, onb2_rad_UCS_cold, onb1_rad_UCS_hot, onb2_rad_UCS_hot))
true_rad_UCS = np.array((get_mean(onb_rad_UCS_amb), get_mean(onb_rad_UCS_amb), get_mean(onb_rad_UCS_cold), get_mean(onb_rad_UCS_cold), get_mean(onb_rad_UCS_hot), get_mean(onb_rad_UCS_hot)))

idx_UCS = np.argsort(app_rad_UCS)
app_rad_UCS = app_rad_UCS[idx_UCS]
true_rad_UCS = true_rad_UCS[idx_UCS]

coeffs_linear_HCS = np.polyfit(app_rad_HCS, true_rad_HCS, 1) # returns [m, c] for y = mx + c
coeffs_linear_UCS = np.polyfit(app_rad_UCS, true_rad_UCS, 1) # returns [m, c] for y = mx + c

slope_HCS, intercept_HCS = coeffs_linear_HCS
slope_UCS, intercept_UCS = coeffs_linear_UCS
# Fit a quadratic polynomial (degree 2)

# Evaluate the polynomials at the given x points for plotting the fitted line/curve
y_fit_linear_HCS = np.polyval(coeffs_linear_HCS, app_rad_HCS)
y_fit_linear_UCS = np.polyval(coeffs_linear_UCS, app_rad_UCS)

print(y_fit_linear_HCS)
print(true_rad_HCS)
plt.figure(figsize=(8, 6))

# Plot NIST points
plt.scatter(app_rad_HCS, true_rad_HCS, color='blue', marker='o', s=100, label='External Blackbody for HCS')
plt.plot(app_rad_HCS, y_fit_linear_HCS, 'b:')

# Plot UCS points
plt.scatter(app_rad_UCS, true_rad_UCS, color='green', marker='o', s=100, label='HCS Transferred Radiance')
plt.plot(app_rad_UCS, y_fit_linear_UCS, 'g:')

plt.text(5, 1, f'y$_{{HCS}}$ = {slope_HCS:.3f}x$_{{HCS}}$ + {intercept_HCS:.3f}', 
         fontsize=12, color='blue', bbox=dict(facecolor='white', alpha=0.5))

plt.text(1, 5, f'y$_{{UCS}}$ = {slope_UCS:.3f}x$_{{UCS}}$ + {intercept_UCS:.3f}', 
         fontsize=12, color='green', bbox=dict(facecolor='white', alpha=0.5))

plt.xlabel('Apparent Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.ylabel('Transferred Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
plt.title('Final Calibration Transfer Equations for HCS & UCS')

#plt.savefig('final_cal_transfer_lv.jpg', bbox_inches='tight', dpi=400)
# %%
