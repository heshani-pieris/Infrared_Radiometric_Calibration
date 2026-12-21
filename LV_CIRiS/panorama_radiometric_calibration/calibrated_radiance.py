#this function calculates the calibrated radiance for each science image 

#all offsets contains the original UCS, HCS, and space images as well as the interpolated offset images
#cal_radiance_img contains all_offsets converted to radiance
def calibrated_radiance(all_offsets, cal_radiance_img, sci_img, gain):

    
    final_radiance = [[] for _ in range(4)]
            
    for i in range(4):
        
        #dictionaries where the key is the img id and the values are the DN and radiance arrays
        offset_dn_lookup = {item[2]: item[0] for item in all_offsets[i]}
        #print(f"band {i} offset IDs:", sorted(offset_dn_lookup))
        #print(f"band {i} science IDs:", [sci[1] for sci in sci_img[i]])
        radiance_lookup = {item[2]: item[0] for item in cal_radiance_img[i]}
         

        for sci in sci_img[i]:

            img_id = sci[1]
            #print(f"Processing Science Image ID: {img_id}")

            # get the DN and radiance of the offset image matching the science image id
            offset_dn = offset_dn_lookup.get(img_id)
            offset_radiance = radiance_lookup.get(img_id) 
                        
            science_rad = ((sci[0] - offset_dn) * gain[i]) + offset_radiance 

            #save the final calibrated radiance with its image ID
            final_radiance[i].append((science_rad, sci[1]))
                        
    return tuple(final_radiance)



