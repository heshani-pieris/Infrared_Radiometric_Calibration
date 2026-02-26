#calculate the slope and intercept of the pixel-wise master calibration transfer curves
#using least squares method
#arguments:
#- app_rad_array: 3D stack of 2D apparent radiance arrays of the onboard cal source in each TVAC test
#- true_rad_array: 3D stack of 2D true radiance arrays of the onboard cal source in each TVAC test
#returns:
#- slope: 2D array of the slope of the master calibration transfer curve for each pixel
#- intercept: 2D array of the intercept of the master calibration transfer curve for each pixel


import numpy as np

def find_coefficients(app_rad_array, true_rad_array, ):

    #%%
    #Take the average of each pixel across the 2D arrays

    app_rad_mean = np.mean(app_rad_array, axis=0)   
    true_rad_mean = np.mean(true_rad_array, axis=0)

    #%%
    #Calculate slope using the least squares method: slope = sum((x - x_mean) * (y - y_mean)) / sum((x - x_mean)^2)
    slope = np.sum((app_rad_array - app_rad_mean) * (true_rad_array - true_rad_mean), axis=0) / np.sum((app_rad_array - app_rad_mean)**2, axis=0)

    #%%
    #Calculate the intercept using the least squares method: intercept = y_mean - slope * x_mean
    intercept = true_rad_mean - slope * app_rad_mean

    return slope, intercept