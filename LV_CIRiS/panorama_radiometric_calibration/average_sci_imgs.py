#this function averages the science images if there are multiple images per scene 
#this will work even if there is only one image per scene 
#the Moon panoramas will most likely not have multiple images per scene but would be best to have this as a part of the script either way

import numpy as np

#input sci_imgs which is the (image, img id) tuples container of the four bands and the number of images that need to be averaged together (block_size)
def average_sci_imgs(sci_imgs, block_size):

    #container to hold averaged images of each band 
    averaged_scis = [[] for _ in range(4)]
    
    for i in range(4):
        
        for start in range(0, len(sci_imgs[i]), block_size):
        
            end = start + block_size
            block = sci_imgs[i][start:end]

            #grab the image array and average the images pixel-wise
            frames = [item[0] for item in block]    
            average = np.mean(frames, axis=0)       
            
            #get the average of the image ID as well and store both per band
            center_id = float(np.mean([item[1] for item in block]))   
            averaged_scis[i].append((average, center_id))
        
    return tuple(averaged_scis)