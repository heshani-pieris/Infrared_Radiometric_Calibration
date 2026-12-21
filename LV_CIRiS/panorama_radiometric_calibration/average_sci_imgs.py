#this function averages the science images if there are multiple images per scene 
#this will work even if there is only one image per scene 
#the Moon panoramas will most likely not have multiple images per scene but would be best to have this as a part of the script either way

import numpy as np

#input sci_imgs which is the (image, img id) tuples container of the four bands and the number of images that need to be averaged together (block_size)
def average_sci_imgs(sci_imgs, block_size):

    """
    Average consecutive science images within each band to reduce noise.

    Assumes images in each band are in acquisition order and that every
    scene has exactly `block_size` consecutive images. Use block_size=1 to
    pass images through unchanged (e.g., lunar panoramas with one image
    per scene).

    Parameters
    ----------
    sci_imgs : sequence of lists
        One list per band, each containing (image_array, image_id) tuples.
    block_size : int
        Number of consecutive images per scene to average together.

    Returns
    -------
    tuple of lists
        One list per band of (averaged_image, center_id) tuples. center_id is
        the mean image ID of the block, used later to interpolate offsets.
    """

    #container to hold averaged images of each band 
    averaged_scis = [[] for _ in range(4)]
    
    for i in range(4):
        
        for start in range(0, len(sci_imgs[i]), block_size):
        
            end = start + block_size
            block = sci_imgs[i][start:end]

            #extract the image array and average the images pixel-wise
            frames = [item[0] for item in block]    
            average = np.mean(frames, axis=0)       
            
            #mean image ID marks the block's center for offset interpolation
            center_id = float(np.mean([item[1] for item in block]))   
            averaged_scis[i].append((average, center_id))
        
    return tuple(averaged_scis)