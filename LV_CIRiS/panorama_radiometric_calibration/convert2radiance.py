#this function converts science images to radiance using the gain and offset calculated previously
#arguments:
#- calsrc_radiance: a list of 4 lists (one for each band), where each inner list contains 
# tuples of (radiance_array, cal_src, id, avg_temp) - the calibration imgs converted to true radiance
#- sci_imgs: a list of 4 lists (one for each band), where each inner list contains 
# tuples of (DN_array, id) - the science images sliced by band
#- offsets: a list of 4 lists (one for each band), where each inner list contains 
# tuples of (DN_array, id) - the closest offset to each science image
#- gains: a list of 4 gain arrays (one for each band) 

def radiance_calibration(calsrc_radiance, sci_imgs, offsets, gains):

    #empty list to capture final radiance results per band
    final_radiance = [[] for _ in range(4)]

    #iterate through each band
    for i in range(4):

        #dictionary where the key is the img id and the value is the true radiance of the cal source
        radiance_lookup = {item[2]: item[0] for item in calsrc_radiance[i]}

        for idx, sci in enumerate(sci_imgs[i]):
    
            offset_id = offsets[i][idx][1] #closest_offset[band_idx][img_idx][1] is the id of the offset img matching index of sci img
            offset_dn = offsets[i][idx][0] #closest_offset[band_idx][img_idx][0] is the DN array of the offset img matching index of sci img
            offset_radiance = radiance_lookup.get(offset_id) #use the img id of the offset to get the corresponding offset radiance from dictionary
            
                
            science_rad = ((sci[0] - offset_dn) * gains[i]) + offset_radiance
    
            final_radiance[i].append((science_rad, sci[1]))

    return tuple(final_radiance)