#calculate the slope and intercept of the pixel-wise master calibration transfer curves
#using least squares method
#arguments:
#- app_rad_array: 3D stack of 2D apparent radiance arrays of the onboard cal source in each TVAC test
#- true_rad_array: 3D stack of 2D true radiance arrays of the onboard cal source in each TVAC test
#returns:
#- slope: 2D array of the slope of the master calibration transfer curve for each pixel
#- intercept: 2D array of the intercept of the master calibration transfer curve for each pixel

#%%
import numpy as np

def find_coefficients(app_rad_array, true_rad_array):
    
    height, width = app_rad_array.shape[1], app_rad_array.shape[2]

    slope_array = np.zeros((height, width))
    intercept_array = np.zeros((height, width))

    for y in range(height):
        for x in range(width):
            
            # 1D slice of 6 points at pixel (y, x)
            app_rad_stack = app_rad_array[:, y, x]
            true_rad_stack = true_rad_array[:, y, x]

            # Fit 1D vectors
            slope, intercept = np.polyfit(app_rad_stack, true_rad_stack, deg=1)

            slope_array[y, x] = slope
            intercept_array[y, x] = intercept

    return slope_array, intercept_array    


# %%
