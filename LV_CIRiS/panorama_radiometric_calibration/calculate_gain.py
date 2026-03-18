#enumerate(calsrc_radiance_band4) -> [ (0, (rad_val, ...)), (1, (rad_val, ...)), ... ]
#key=lambda x: x[1][0] -> x represents one item from the enumerated list: (index, (radiance, src, id, t1, t2)), 
#x[1] grabs the inner data tuple: (radiance, src, id, t1, t2),
#x[1][0] grabs the radiance value
#The result of that max() function is still an enumerated pair, like (5, (0.0045, 1, ...))

def calculate_gain(calsrc_radiance, cal_imgs):

    gains = []

    for i in range(4):

        # Find the index of the max avg temp directly
        max_idx, max_tuple = max(enumerate(calsrc_radiance[i]), key=lambda x: x[1][3])
        min_idx, min_tuple = min(enumerate(calsrc_radiance[i]), key=lambda x: x[1][3])

        # Pull Radiance from the radiance list
        max_rad = max_tuple[0]
        min_rad = min_tuple[0]

        # Pull DN from the calibration images list and average it
        max_dn = cal_imgs[i][max_idx][0]
        min_dn = cal_imgs[i][min_idx][0]
        #print(max_dn.shape)
        
        # Now the Gain calculation is clean
        gain = (max_rad - min_rad) / (max_dn - min_dn)

        #print(max_tuple[3], min_tuple[3])
        #print(max_tuple[2], min_tuple[2])

        gains.append(gain)
    
    return gains