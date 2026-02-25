#%%
import numpy as np
import matplotlib.pyplot as plt
import os

from astropy.io import fits
from scipy import stats
from scipy.ndimage import gaussian_filter1d

#%%
def open_FITS(filename):
    
    # Location of FITS files
    dirname = r'C:\Users\mipi0799\Documents\Bitbucket'
    full_path = os.path.join(dirname, filename)

    hdul = fits.open(full_path)

    #contains primary image data and metadata
    #this set of new files has no hsk (only index is 0)
    primary_hdu = hdul[0]

    return(primary_hdu)


#%%
#bin and plot average value to see variation in avg DN to understand band edges across image
def bin_2d_array(primary_hdu, i):
    
    #transposing so that the bands appear vertically 
    data = primary_hdu.data[i].transpose()

    ny, nx = data.shape
    print(ny, nx)
    x = np.arange(nx)  # Pixel indices along x-axis
    y = np.arange(ny)  # Pixel indices along y-axis

    # Create 2D coordinate grids
    X, Y = np.meshgrid(x, y)  

    #we need a meshgrid so it's easier to get (0,0), (0,1), (0,2) etc. when unraveled
    # Flatten arrays for binned_statistic_2d
    x_flat = X.ravel()
    y_flat = Y.ravel()
    
    data_flat = data.ravel()

    # Define the bin edges (adjust as needed)
    y_bins = np.arange(0, 641, 640)  # 1 bin that avoids smudges
    #print(x_bins)
    x_bins = np.arange(nx+1)  # bin for each pixel

    # Compute binned statistics (mean of each bin)
    returns = stats.binned_statistic_2d(
        x_flat, y_flat, data_flat, statistic='mean', bins=[x_bins, y_bins]
    )

    avg_array = (returns.statistic.flatten())
    
    return(avg_array)


#%%
def plot_image_histogram(img_array, primary_hdu, bin_2d_array):

    #array to iterate through images
    image = np.array(img_array)

    #picking midpoint of each pixel wide bin
    x_plot = np.arange(0, 470, 1)

    avg_arrays = []

    for i in image:
        
        #get avg(or max) of each column bin and append to list
        avg_array = bin_2d_array(primary_hdu, i)
        avg_arrays.append(avg_array)

        #fig, ax = plt.subplots(1, 2, figsize=(15,4))
        
        #plot original DN image 
        #mesh = ax[0].pcolormesh(primary_hdu.data[i].transpose(), cmap='viridis')#, vmin=32000, vmax=38000)
        #fig.colorbar(mesh, ax=ax[0])

        #ax1 = ax[0].twinx()

        #ax1.plot(x_plot, avg_array, color='white', linestyle='dashed', linewidth=1)
        #ax1.set_yticks([])
        #ax1.set_title(i)

        #flattened_data = primary_hdu.data[i].flatten()

        #ax[1].hist(flattened_data, bins=100, fc='k', ec='k'); #, range = (32000, 38000)
        plt.show()


    return(avg_arrays)


#%%
def get_col_avg_all_imgs(avg_arrays):

    stacked = np.stack(avg_arrays)

    median_avgs = np.average(stacked, axis=0)

    return(median_avgs)


#%%
def return_gaussian(median_avg):

    smooth = gaussian_filter1d(median_avg, 5)

    return(smooth)


# %%
tvac_amb = open_FITS('Amb_CIRIS_Cal_Transfer.fits')
# %%
tvac_cold = open_FITS('Cold_CIRIS_Cal_Transfer.fits')
#%%
tvac_hot = open_FITS('Hot_CIRIS_Cal_Transfer.fits')
#%%
tvac_ramp = open_FITS('Ramp_CIRIS_Cal_Transfer.fits')


#%%
avg_arrays_amb_UCS = plot_image_histogram([1, 4, 11, 14], tvac_amb, bin_2d_array)
#%%
avg_arrays_amb_HCS = plot_image_histogram([6, 9, 16, 19], tvac_amb, bin_2d_array)
#%%
avg_arrays_cold_UCS = plot_image_histogram([2, 5, 12, 15], tvac_cold, bin_2d_array)
#%%
avg_arrays_cold_HCS = plot_image_histogram([7, 10, 17, 20], tvac_cold, bin_2d_array)
#%%
avg_arrays_hot_HCS = plot_image_histogram([1, 4, 11, 14], tvac_hot, bin_2d_array)
#%%
avg_arrays_hot_UCS = plot_image_histogram([6, 9, 16, 19], tvac_hot, bin_2d_array)
#%%
avg_arrays_ramp_HCS = plot_image_histogram([1, 4, 6, 9], tvac_ramp, bin_2d_array)


#%%
median_avgs_amb_UCS = get_col_avg_all_imgs(avg_arrays_amb_UCS)
#%%
median_avgs_amb_HCS = get_col_avg_all_imgs(avg_arrays_amb_HCS)
#%%
median_avgs_cold_UCS = get_col_avg_all_imgs(avg_arrays_cold_UCS)
#%%
median_avgs_cold_HCS = get_col_avg_all_imgs(avg_arrays_cold_HCS)
#%%
median_avgs_hot_HCS = get_col_avg_all_imgs(avg_arrays_hot_HCS)
#%%
median_avgs_hot_UCS = get_col_avg_all_imgs(avg_arrays_hot_UCS)
#%%
median_avgs_ramp_HCS = get_col_avg_all_imgs(avg_arrays_ramp_HCS)


#%%
smooth_amb_UCS = return_gaussian(median_avgs_amb_UCS)
#%%
smooth_amb_HCS = return_gaussian(median_avgs_amb_HCS)
#%%
smooth_cold_UCS = return_gaussian(median_avgs_cold_UCS)
#%%
smooth_cold_HCS = return_gaussian(median_avgs_cold_HCS)
#%%
smooth_hot_HCS = return_gaussian(median_avgs_hot_HCS)
#%%
smooth_hot_UCS = return_gaussian(median_avgs_hot_UCS)
#%%
smooth_ramp_HCS = return_gaussian(median_avgs_ramp_HCS)


# %%
x_plot = np.arange(0.5, 470.5, 1)

plt.figure(figsize=(12,8))
plt.plot(x_plot, smooth_amb_HCS, label='Amb HCS')
plt.plot(x_plot, smooth_cold_HCS, label='Cold HCS')
plt.plot(x_plot, smooth_hot_HCS, label='Hot HCS')
plt.plot(x_plot, smooth_ramp_HCS, label='Ramp HCS') 
plt.plot(x_plot, smooth_amb_UCS, label='Amb UCS')
plt.plot(x_plot, smooth_cold_UCS, label='Cold UCS')
plt.plot(x_plot, smooth_hot_UCS, label='Hot UCS')
plt.axvline(x = 77, color = 'gray', linestyle = '--')
plt.axvline(x = 240, color = 'gray', linestyle = '--')
plt.axvline(x = 403, color = 'gray', linestyle = '--')
plt.ylim(32750, 32780)
plt.title('HCS & UCS Average Across FOV')
plt.xlabel('Horizontal Pixel')
plt.ylabel('Average DN')
plt.legend()


#%%
amb_LEIF1_avg = plot_image_histogram([2], tvac_amb, bin_2d_array)
amb_LEIF2_avg = plot_image_histogram([7], tvac_amb, bin_2d_array)
amb_LEIF3_avg = plot_image_histogram([12], tvac_amb, bin_2d_array)
amb_LEIF4_avg = plot_image_histogram([17], tvac_amb, bin_2d_array)


#%%
cold_LEIF1_avg = plot_image_histogram([2], tvac_cold, bin_2d_array)
cold_LEIF2_avg = plot_image_histogram([7], tvac_cold, bin_2d_array)
cold_LEIF3_avg = plot_image_histogram([12], tvac_cold, bin_2d_array)
cold_LEIF4_avg = plot_image_histogram([17], tvac_cold, bin_2d_array)


#%%
hot_LEIF1_avg = plot_image_histogram([2], tvac_hot, bin_2d_array)
hot_LEIF2_avg = plot_image_histogram([7], tvac_hot, bin_2d_array)
hot_LEIF3_avg = plot_image_histogram([12], tvac_hot, bin_2d_array)
hot_LEIF4_avg = plot_image_histogram([17], tvac_hot, bin_2d_array)


#%%
ramp_LEIF1_avg = plot_image_histogram([2], tvac_ramp, bin_2d_array)
ramp_LEIF2_avg = plot_image_histogram([7], tvac_ramp, bin_2d_array)



#%%
smooth_amb_LEIF1 = return_gaussian(amb_LEIF1_avg[0])
smooth_amb_LEIF2 = return_gaussian(amb_LEIF2_avg[0])
smooth_amb_LEIF3 = return_gaussian(amb_LEIF3_avg[0])
smooth_amb_LEIF4 = return_gaussian(amb_LEIF4_avg[0])


#%%
smooth_cold_LEIF1 = return_gaussian(cold_LEIF1_avg[0])
smooth_cold_LEIF2 = return_gaussian(cold_LEIF2_avg[0])
smooth_cold_LEIF3 = return_gaussian(cold_LEIF3_avg[0])
smooth_cold_LEIF4 = return_gaussian(cold_LEIF4_avg[0])


#%%
smooth_hot_LEIF1 = return_gaussian(hot_LEIF1_avg[0])
smooth_hot_LEIF2 = return_gaussian(hot_LEIF2_avg[0])
smooth_hot_LEIF3 = return_gaussian(hot_LEIF3_avg[0])
smooth_hot_LEIF4 = return_gaussian(hot_LEIF4_avg[0])


#%%
smooth_ramp_LEIF1 = return_gaussian(ramp_LEIF1_avg[0])
smooth_ramp_LEIF2 = return_gaussian(ramp_LEIF2_avg[0])


#%%
plt.figure(figsize=(12,8))
plt.plot(x_plot, smooth_amb_LEIF1, label='Amb LEIF1 15\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_amb_LEIF2, label='Amb LEIF2 15\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_amb_LEIF3, label='Amb LEIF3 26.5\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_amb_LEIF4, label='Amb LEIF4 35\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_cold_LEIF1, label='Cold LEIF1 -19\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_cold_LEIF2, label='Cold LEIF2 -10\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_cold_LEIF3, label='Cold LEIF3 0.71\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_cold_LEIF4, label='Cold LEIF4 10\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_hot_LEIF1, label='Hot LEIF1 60\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_hot_LEIF2, label='Hot LEIF2 50\N{DEGREE SIGN}C')   
plt.plot(x_plot, smooth_hot_LEIF3, label='Hot LEIF3 40\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_hot_LEIF4, label='Hot LEIF4 32\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_ramp_LEIF1, label='Ramp LEIF1 15\N{DEGREE SIGN}C')
plt.plot(x_plot, smooth_ramp_LEIF2, label='Ramp LEIF2 35\N{DEGREE SIGN}C')
plt.axvline(x = 77, color = 'gray', linestyle = '--')
plt.axvline(x = 240, color = 'gray', linestyle = '--')
plt.axvline(x = 403, color = 'gray', linestyle = '--')
#plt.ylim(32600, 32850)
plt.title('HCS & UCS Average Across FOV')
plt.xlabel('Horizontal Pixel')
plt.ylabel('Average DN')
plt.legend()


# %%
#stack avg/max series for the images with the hot-source visible, then take max of that array 
mean_avgDN = np.max(avg_arrays, axis=0)
fig, ax = plt.subplots(2, 1, figsize=(8,12))

ax[0].plot(x_plot, median_avgs)
ax[0].set_title('Amb TVAC HCS & LEIF @ 35\N{DEGREE SIGN}C (mean of images)')
ax[1].scatter(x_plot, median_avgs)
ax[1].plot(x_plot, gaussian_filter1d(median_avgs, 5), color='red', linestyle='--')
ax[1].axvline(x = 77, color = 'k', linestyle = '--')
ax[1].axvline(x = 240, color = 'k', linestyle = '--')
ax[1].axvline(x = 403, color = 'k', linestyle = '--')

# %%
