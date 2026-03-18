import numpy as np
from convert_hsk_temps import convert_temps

def sort_images(hdul):

    calibration_images = []
    science_images = []

    for i in range(len(hdul)):

        header = hdul[i].header
        data = hdul[i].data
    
        # Skip HDUs that don't have image data
        if data is None:
            continue

        cal_src = header.get('BAND_ID')
        img_id = header.get('ASSOC_ID')

        if cal_src == 1:

            # UCS Temps
            t1, t2 = convert_temps(header, cal_src)
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))
            #print(img_id, t1, t2)

        elif cal_src == 2:

            # HCS Temps
            t1, t2 = convert_temps(header, cal_src)
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))
            #print(img_id, t1, t2)

        elif cal_src == 0:
            science_images.append(((data.T).astype(np.float32), img_id))
        
        else:
            
            print(f"Warning: Found unexpected BAND_ID {cal_src} in HDU {i}. Skipping...")

    return calibration_images, science_images