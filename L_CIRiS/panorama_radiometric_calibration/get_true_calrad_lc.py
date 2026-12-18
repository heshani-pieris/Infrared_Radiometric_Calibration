#this function converts the planck radiance of the calibration source images to the true radiance
#using the calculated slopes and intercepts from the cal transfer process 

import sys
from pathlib import Path
import numpy as np

ciris = Path(r"C:\Users\mipi0799\OneDrive - UCB-O365\Documents\Research\GitHub\L-CIRiS-Calibration-Jupyter-Notebooks")
sys.path.insert(0, str(ciris))

l_ciris = ciris / "L_CIRiS"        
sys.path.insert(0, str(l_ciris))

cal_transfer = l_ciris / "cal_transfer_process"
sys.path.insert(0, str(cal_transfer))

lv_ciris = ciris / "LV-CIRiS"        
sys.path.insert(0, str(lv_ciris))

cal_transfer_lv = lv_ciris / "cal_transfer_process"
sys.path.insert(0, str(cal_transfer_lv))

from LV_CIRiS.cal_transfer_process.calculate_radiance import calculate_radiance

def get_true_calrad_lc(cal_imgs, wavelengths, filt, slopemaps, intcptmaps):

    #create container to hold the true radiance values for each calibration image
    calsrc_radiance = [[] for _ in range(4)]
        
    #loop through each of the 4 bands
    for i in range(4):

        #loop through each image in this specific band
        for (_, cal_src, img_id, t1, t2) in cal_imgs[i]:
            
            #average the temperatures from the two temp sensors
            avg_temp = np.average([t1, t2])
            
            if cal_src == 1:

                #find the apparent radiance using the Planck function
                apparent_radiance = calculate_radiance(
                    wavelengths[i], 
                    filt[i],
                    avg_temp,
                    0.9981)

                #convert to true radiance using the UCS slope and intercept maps
                true_radiance = (slopemaps[i] * apparent_radiance) + intcptmaps[i]
                

            elif cal_src == 2:

                #find the apparent radiance using the Planck function
                apparent_radiance = calculate_radiance(
                    wavelengths[i], 
                    filt[i],
                    avg_temp, 
                    0.9981)

                #convert to true radiance using the HCS slope and intercept maps
                true_radiance = (slopemaps[i] * apparent_radiance) + intcptmaps[i] 
                
    
            elif cal_src == 3:
                
                #for the deep space images, we can calculate the true radiance using the Planck function 
                #directly since we know the temperature and emissivity
                true_radiance = calculate_radiance(
                    wavelengths[i], 
                    filt[i],
                    avg_temp, 
                    1)

            #save the true radiance with the cal source, image ID, and average temperature for future use
            calsrc_radiance[i].append((true_radiance, cal_src, img_id, avg_temp))

                                   
    return tuple(calsrc_radiance)

