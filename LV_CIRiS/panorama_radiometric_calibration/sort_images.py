#this function categorizes the calibration images and science images from the FITS file 

import numpy as np

def sort_images(hdul):

    calibration_images = []
    science_images = []
    prev_img_id = None
    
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
        img_id = header.get('IMG_NUM')

        #added this line because there were a few FITS files with repeating IMG_NUM values
        if img_id == prev_img_id:
            continue
        prev_img_id = img_id


        if cal_src == 1:

            #UCS Temps
            #transpose data to get filters in vertical orientation and convert to float32 to avoid sign issues
            t1, t2 = header.get('HIERARCH TEMPCHAN_2'), header.get('HIERARCH TEMPCHAN_12')
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))

        elif cal_src == 2:

            #HCS Temps
            t1, t2 = header.get('HIERARCH TEMPCHAN_3'), header.get('HIERARCH TEMPCHAN_13')
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))

        elif cal_src == 3:

            #hard code 2.7 K / -270.45 C for deep space temp
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, -270.45, -270.45))

        elif cal_src == 0:
            science_images.append(((data.T).astype(np.float32), img_id))
            
        else:

            print(f"Warning: Found unexpected BAND_ID {cal_src} in HDU {i}. Skipping...")

    return calibration_images, science_images

