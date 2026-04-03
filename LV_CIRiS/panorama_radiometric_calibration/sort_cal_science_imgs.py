#function to sort out the calibration and science images from the fits file

import numpy as np
from convert_hsk_temps import convert_temps

def sort_images(hdul):

    calibration_images = []
    science_images = []

    for i in range(len(hdul)):

        #extract header data and image data from each HDU
        header = hdul[i].header
        data = hdul[i].data
    
        #skip HDUs that don't have image data
        if data is None:
            continue

        #band_id specifies which source you are looking at
        #0./0x0  - IR science port
        #1./0x1  - IR unheated cal
        #2./0x2  - IR heated cal
        #3./0x3  - IR sky view cal
        cal_src = header.get('BAND_ID')
        img_id = header.get('ASSOC_ID')

        if cal_src == 1:

            #UCS Temps
            #transpose data to get filters in vertical orientation and convert to float32 to avoid sign issues
            t1, t2 = convert_temps(header, cal_src)
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))
            #print(img_id, t1, t2)

        elif cal_src == 2:

            #HCS Temps
            t1, t2 = convert_temps(header, cal_src)
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))
            #print(img_id, t1, t2)

        elif cal_src == 0:
            science_images.append(((data.T).astype(np.float32), img_id))
        
        else:
            
            #in the actual pipeline, we would want cal_src == 3, to be added to the 
            #calibration images list as well

            print(f"Warning: Found unexpected BAND_ID {cal_src} in HDU {i}. Skipping...")

    return calibration_images, science_images