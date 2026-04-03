#this function plots the panorama that was stitched together using basic_stitching.py
#arguments:
#- band_pans: panorama array for each band
#- band_idx: which band panorama to plot (0-3) [0=band4, 1=band3, 2=band2, 3=band1]
#- measurement: 'radiance' or 'btemp' according to which panorama is to be plotted

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

def plot_panorama(band_pans, band_idx, measurement):
    
    plt.figure(figsize=(25, 4))
    
    # Plot the panorama
    plt.pcolormesh(band_pans[band_idx], cmap='magma')

    #this section was added for analysis purposes to get an average value of an outlined region
    #should not be in final pipeline
    """
    # --- Add Rectangular Outline ---
    # Define the coordinates from slice [570:600, 2000:2050]
    # y_start: 570, y_end: 600 -> height = 30
    # x_start: 2000, x_end: 2050 -> width = 50
    
    y_min, y_max = 570, 600
    x_min, x_max = 2000, 2050
    
    rect = patches.Rectangle(
        (x_min, y_min),            # Lower-left corner (x, y)
        x_max - x_min,             # Width
        y_max - y_min,             # Height
        linewidth=2, 
        edgecolor='cyan',          
        facecolor='none'           
    )
    
    # Add the patch to the current Axes
    plt.gca().add_patch(rect)
    # -------------------------------
    """

    if measurement == 'radiance':

        plt.colorbar(label='Radiance (W/m$^2$/sr)')
        plt.title(f'Radiance Panorama for Band {4 - band_idx}')# - Outlined Region Avg: {np.average(band_pans[band_idx][570:600, 2000:2050]):.2f} W/m$^2$/sr')
    
    elif measurement == 'btemp':

        plt.colorbar(label='Brightness Temperature (C)')
        plt.title(f'Brightness Temperature Panorama for Band {4 - band_idx}')# - Outlined Region Avg: {np.average(band_pans[band_idx][570:600, 2000:2050]):.2f} C')
    
    plt.xticks([])
    plt.ylabel('Pixel Row')
    plt.show()
