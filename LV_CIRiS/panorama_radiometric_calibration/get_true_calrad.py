#this function converts the planck radiance of the calibration source images to the true radiance
#using the calculated slopes and intercepts from the cal transfer process 

import numpy as np

from cal_transfer_process.calculate_radiance import calculate_radiance

def get_true_calrad(cal_imgs, wavelengths, filt, ucs_slopemaps, hcs_slopemaps, ucs_intcptmaps, hcs_intcptmaps):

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
                true_radiance = (ucs_slopemaps[i] * apparent_radiance) + ucs_intcptmaps[i]
                

            elif cal_src == 2:

                #find the apparent radiance using the Planck function
                apparent_radiance = calculate_radiance(
                    wavelengths[i], 
                    filt[i],
                    avg_temp, 
                    0.9981)

                #convert to true radiance using the HCS slope and intercept maps
                true_radiance = (hcs_slopemaps[i] * apparent_radiance) + hcs_intcptmaps[i] 
                
    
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

