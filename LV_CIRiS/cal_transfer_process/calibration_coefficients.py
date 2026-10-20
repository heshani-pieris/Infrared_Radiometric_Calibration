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

def find_coefficients(apparent_stack, true_stack):
    """
    Computes a quadratic pixel-wise calibration curve (y = ax^2 + bx + c)
    across a stack of images.
    
    Parameters:
    -----------
    apparent_stack : ndarray of shape (num_frames, height, width)
        The raw/measured data stack (X).
    true_stack : ndarray of shape (num_frames, height, width)
        The reference/true radiance data stack (Y).
        
    Returns:
    --------
    a_map, b_map, c_map : ndarrays of shape (height, width)
        2D grids containing the quadratic, linear, and intercept coefficients
        for each individual pixel.
    """
    
    # 1. Define the 1D core worker function with basic error handling
    def _fit_single_pixel(x_1d, y_1d):
        try:
            return np.polyfit(x_1d, y_1d, deg=2)
        except (ValueError, np.linalg.LinAlgError):
            # Returns zeros if a pixel has dead, empty, or NaN data
            return np.array([0.0, 0.0, 0.0])

    # 2. Vectorize the worker function to map over the 1D observation axis
    # (n),(n)->(3) expects two vectors of length n, outputs 3 coefficients [a, b, c]
    pixel_fitter = np.vectorize(_fit_single_pixel, signature='(n),(n)->(3)')

    # 3. Move the frames/observations axis (axis 0) to the very end (-1)
    # This transforms shapes from (N, H, W) to (H, W, N) so NumPy loops correctly
    X_prepared = np.moveaxis(apparent_stack, 0, -1)
    Y_prepared = np.moveaxis(true_stack, 0, -1)

    # 4. Execute the pixel-wise fit
    # Output shape will be (height, width, 3)
    coefficients = pixel_fitter(X_prepared, Y_prepared)

    # 5. Extract the 2D coefficient maps
    a_map = coefficients[..., 0]  # Coefficient for x^2
    b_map = coefficients[..., 1]  # Coefficient for x
    c_map = coefficients[..., 2]  # Intercept (constant)

    return a_map, b_map, c_map

"""
def find_coefficients(app_rad_array, true_rad_array):
    
    #Take the average of each pixel across the 2D arrays

    app_rad_mean = np.mean(app_rad_array, axis=0)   
    true_rad_mean = np.mean(true_rad_array, axis=0)

    
    #Calculate slope using the least squares method: slope = sum((x - x_mean) * (y - y_mean)) / sum((x - x_mean)^2)
    slope = np.sum((app_rad_array - app_rad_mean) * (true_rad_array - true_rad_mean), axis=0) / np.sum((app_rad_array - app_rad_mean)**2, axis=0)

    
    #Calculate the intercept using the least squares method: intercept = y_mean - slope * x_mean
    intercept = true_rad_mean - slope * app_rad_mean

    return slope, intercept

"""
# %%
