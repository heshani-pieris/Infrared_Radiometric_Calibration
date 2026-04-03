#this function converts science images from DN to radiance
#arguments:
#- calsrc_radiance: list of calibration images converted to radiance (each science image has 
#a corresponding cal image due to interpolation)
#- sci_imgs: list of science images in DN
#- offsets: list of calibration images in DN (results from interpolation)
#- gains: list of gain values for each band (results from calculate_gain.py)

def radiance_calibration(calsrc_radiance, sci_imgs, offsets, gains):

    #empty list to capture final radiance results per band
    final_radiance = [[] for _ in range(4)]

    #iterate through each band
    for i in range(4):

        #dictionary where the key is the img id and the value is the true radiance of the cal source
        radiance_lookup = {item[2]: item[0] for item in calsrc_radiance[i]}

        #dictionary where the key is the img id and the value is the DN array of the offset image
        offset_dn_lookup = {item[2]: item[0] for item in offsets[i]}
        
        for idx, sci in enumerate(sci_imgs[i]):
    
            img_id = sci[1]

            #get the DN of the offset image matching the science image id
            offset_dn = offset_dn_lookup.get(img_id) 
            #get the radiance of the offset image matching the science image id
            offset_radiance = radiance_lookup.get(img_id) 
                
            science_rad = ((sci[0] - offset_dn) * gains[i]) + offset_radiance
    
            final_radiance[i].append((science_rad, sci[1]))

    return tuple(final_radiance)