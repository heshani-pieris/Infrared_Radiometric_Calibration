#this function converts the planck radiance of the calibration source images to the true radiance
#using the calculated slopes and intercepts from the cal transfer process 

import numpy as np

from cal_transfer_process.calculate_radiance import calculate_radiance
from lv_ciris_config import CAL_EMISSIVITY


def get_true_calrad(cal_imgs, wl_um, filt, ucs_slopemaps, hcs_slopemaps, ucs_intcptmaps, hcs_intcptmaps):

    """
    cal_imgs : per band, list of (dn_image, cal_src, image_id, temp_a, temp_b)
               cal_src: 1 = UCS, 2 = HCS, 3 = [space / zenith]
               temp_a, temp_b: temperatures from center and side sensors, °C

    Returns a tuple (one list per band) of
    (true_radiance, cal_src, image_id, avg_temp).
    """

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
                    wl_um[i], 
                    filt[i],
                    avg_temp,
                    CAL_EMISSIVITY)

                #convert to true radiance using the UCS slope and intercept maps
                true_radiance = (ucs_slopemaps[i] * apparent_radiance) + ucs_intcptmaps[i]
                

            elif cal_src == 2:

                #find the apparent radiance using the Planck function
                apparent_radiance = calculate_radiance(
                    wl_um[i], 
                    filt[i],
                    avg_temp, 
                    CAL_EMISSIVITY)

                #convert to true radiance using the HCS slope and intercept maps
                true_radiance = (hcs_slopemaps[i] * apparent_radiance) + hcs_intcptmaps[i] 
                
    
            elif cal_src == 3:
                
                #for the deep space images, the radiance should be the cosmic microwave background
                true_radiance = calculate_radiance(
                    wl_um[i], 
                    filt[i],
                    -270.425, 
                    1)

            else:
                raise ValueError(f"Band {i + 1}, image {img_id}: "
                                 f"unexpected cal_src {cal_src!r}")
            
            #save the true radiance with the cal source, image ID, and average temperature for future use
            calsrc_radiance[i].append((true_radiance, cal_src, img_id, avg_temp))

                                   
    return tuple(calsrc_radiance)

