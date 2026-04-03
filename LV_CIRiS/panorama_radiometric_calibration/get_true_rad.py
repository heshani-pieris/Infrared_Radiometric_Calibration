#script to get the true radiance values for each calibration image
#using the calculated slopes and intercepts from the cal transfer process 

import numpy as np
import sys
import os

# Get the directory of the current script (scripts/)
current_dir = os.path.dirname(os.path.abspath(__file__))

# Get the parent directory (Project_Root/)
parent_dir = os.path.dirname(current_dir)

# Add the parent directory to sys.path
sys.path.append(parent_dir)

from cal_transfer_process.read_filter_excel import read_filter_excel    
from cal_transfer_process.calculate_radiance import calculate_radiance

def get_true_calrad(cal_imgs):

    ucs_slopes = [np.load('../npy_products/UCS_slope_lv_band4_480.npy'), 
                  np.load('../npy_products/UCS_slope_lv_band3_480.npy'), 
                  np.load('../npy_products/UCS_slope_lv_band2_480.npy'), 
                  np.load('../npy_products/UCS_slope_lv_band1_480.npy')]
    
    hcs_slopes = [np.load('../npy_products/HCS_slope_lv_band4_480.npy'), 
                  np.load('../npy_products/HCS_slope_lv_band3_480.npy'), 
                  np.load('../npy_products/HCS_slope_lv_band2_480.npy'), 
                  np.load('../npy_products/HCS_slope_lv_band1_480.npy')]

    ucs_intercepts = [np.load('../npy_products/UCS_intercept_lv_band4_480.npy'), 
                      np.load('../npy_products/UCS_intercept_lv_band3_480.npy'), 
                      np.load('../npy_products/UCS_intercept_lv_band2_480.npy'), 
                      np.load('../npy_products/UCS_intercept_lv_band1_480.npy')]
    
    hcs_intercepts = [np.load('../npy_products/HCS_intercept_lv_band4_480.npy'), 
                      np.load('../npy_products/HCS_intercept_lv_band3_480.npy'), 
                      np.load('../npy_products/HCS_intercept_lv_band2_480.npy'), 
                      np.load('../npy_products/HCS_intercept_lv_band1_480.npy')]

    #wavelength ranges for each band (in meters)
    #obtained from the filter transmission excel files from the manufacturers
    lambda_ranges = [(9e-6, 1.5e-5), (7e-6, 8.6e-6), (6.8e-6, 8.2e-6), (6.5e-6, 8e-6)]  

    transmission_funcs = [
        read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7),
        read_filter_excel('../filter_functions', 'Band3_LV-CIRIS.xlsx', '26', 9),
        read_filter_excel('../filter_functions', 'Band2_LV-CIRIS.xlsx', '24', 9),
        read_filter_excel('../filter_functions', 'Band1_LV-CIRIS.xlsx', '14', 9)
    ]

    calsrc_radiance = [[] for _ in range(4)]
    
    #emissivity of UCS and HCS
    emissivity = 0.9981

    #loop through each of the 4 bands
    for i in range(4):

        #loop through each image in this specific band
        for (data, cal_src, img_id, t1, t2) in cal_imgs[i]:
            
            #average the temperatures from the two temp sensors
            avg_temp = np.average([t1, t2])
            
            #find the apparent radiance using the Planck function
            apparent_radiance = calculate_radiance(
                transmission_funcs[i], 
                avg_temp, 
                lambda_ranges[i][0], 
                lambda_ranges[i][1], 
                emissivity
            )

            if cal_src == 1:

                true_radiance = ucs_slopes[i] * apparent_radiance + ucs_intercepts[i]

            else:

                true_radiance = hcs_slopes[i] * apparent_radiance + hcs_intercepts[i]
            
        
            calsrc_radiance[i].append((true_radiance, cal_src, img_id, avg_temp))

    return tuple(calsrc_radiance)

