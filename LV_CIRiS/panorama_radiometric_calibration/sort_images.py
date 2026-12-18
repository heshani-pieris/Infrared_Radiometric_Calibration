#this function categorizes the calibration images and science images from the FITS file 

import numpy as np

SPACE_TEMP_C = -270.45   # 2.7 K; assigned to  BAND ID 3 (space view) images

def sort_images(hdul):

    """
    Source (BAND_ID): 0 = science, 1 = UCS (unheated cal),
                      2 = HCS (heated cal), 3 = space view (sky view cal)

    Images are transposed (filters vertical) and converted to float32 so
    later subtractions don't wrap around with unsigned-integer DN.
    Consecutive HDUs with a repeated IMG_NUM (seen in some FITS files) are
    skipped.

    BAND ID 3 images are given a temperature of 2.7 K. This is valid for
    space views only, not for ambient zenith views.

    Returns
    -------
    calibration_images : list of (image, cal_src, image_id, temp_a, temp_b)
    science_images     : list of (image, image_id)
    """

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
        cal_src = header.get('BAND_ID')
        img_id = header.get('IMG_NUM')

        #added this line because there were a few FITS files with repeating IMG_NUM values
        if img_id == prev_img_id:
            continue
        prev_img_id = img_id


        if cal_src == 1:

            #UCS Temps
            t1, t2 = header.get('HIERARCH TEMPCHAN_2'), header.get('HIERARCH TEMPCHAN_12')
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))

        elif cal_src == 2:

            #HCS Temps
            t1, t2 = header.get('HIERARCH TEMPCHAN_3'), header.get('HIERARCH TEMPCHAN_13')
            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, t1, t2))

        elif cal_src == 3:

            calibration_images.append(((data.T).astype(np.float32), cal_src, img_id, SPACE_TEMP_C, SPACE_TEMP_C))

        elif cal_src == 0:
            science_images.append(((data.T).astype(np.float32), img_id))
            
        else:

            print(f"Warning: Found unexpected BAND_ID {cal_src} in HDU {i}. Skipping...")

    return calibration_images, science_images

