#this function calculates the gain for each band by finding the two frames with the largest 
#temperature difference

#arguments:
#- calsrc_radiance: a list of 4 lists (one for each band), where each inner list contains 
# tuples of (radiance_array, cal_src, id, avg_temp) - output from get_true_rad.py
#- cal_imgs: a list of 4 lists (one for each band), where each inner list contains 
# tuples of (DN_array, cal_src, id, t1, t2) - output from slice_bands.py


#enumerate(calsrc_radiance_band4) -> [ (0, (rad_val, ...)), (1, (rad_val, ...)), ... ]
#key=lambda x: x[1][3] -> x represents one item from the enumerated list: (index, (radiance, src, id, t1, t2)), 
#x[1] grabs the inner data tuple: (radiance, src, id, t1, t2),
#x[1][3] grabs the average temperature value
#The result of that max() function is still an enumerated pair, like (5, (0.0045, 1, ...))

def calculate_gain(calsrc_radiance, cal_imgs):

    gains = []

    for i in range(4):

        #find the index of the max avg temp directly
        max_idx, max_tuple = max(enumerate(calsrc_radiance[i]), key=lambda x: x[1][3])
        min_idx, min_tuple = min(enumerate(calsrc_radiance[i]), key=lambda x: x[1][3])
        
        #pull radiance array from the radiance tuple
        max_rad = max_tuple[0]
        min_rad = min_tuple[0]

        #pull DN from the calibration images list - cal_imgs[band_idx][img_idx][0]
        max_dn = cal_imgs[i][max_idx][0]
        min_dn = cal_imgs[i][min_idx][0]
        #print(max_dn.shape)

        gain = (max_rad - min_rad) / (max_dn - min_dn)

        print(max_tuple[3], min_tuple[3]) #avg temp
        print(max_tuple[2], min_tuple[2]) #img id
        
        gains.append(gain)
    
    return gains

