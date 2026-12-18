#this function is to understand the structure of the panorama sequence. It will not expiclicitly state the 
#number of coadded frames per image but it will give some idea of the number of images per scene 
#the printed numbers will also show the number of consecutive images per source;
#where 0=science, 1=UCS, 2=HCS, 3=zenith

import numpy as np
from itertools import groupby
from matplotlib import pyplot as plt

SOURCE_NAMES = {0: "science", 1: "UCS", 2: "HCS", 3: "zenith"}

def get_image_info(hdul):

    """
    Read every image HDU, print the run length of each source in sequence
    order, and plot source vs. image ID.

    Returns a list of (image, source_id, image_id) tuples, with images
    transposed (filters vertical) and converted to float32.
    """

    all_images=[]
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

        #skip glitch duplicates: same img_id as the previous image
        if img_id == prev_img_id:
            continue
        prev_img_id = img_id

        #transpose data to get filters in vertical orientation and convert to float32 to avoid sign issues
        all_images.append(((data.T).astype(np.float32), cal_src, img_id))

    img_ids = [img[2] for img in all_images]   
    img_src = [img[1] for img in all_images]   

    #this prints out the image source and the number of consecutive images of that source in the sequence
    runs = [(SOURCE_NAMES.get(val, val), len(list(grp))) for val, grp in groupby(img_src)]    
    print(runs)

    plt.figure(figsize=(20, 6))
    plt.scatter(img_ids, img_src, s=5)
    plt.xlabel('Image ID')
    plt.ylabel('Source')
    plt.show()

    return all_images
