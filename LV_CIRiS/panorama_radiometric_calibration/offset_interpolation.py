#this function performs an interpolation of the UCS calibration images so that each science image
#has a corresponding interpolated offset image

from scipy.interpolate import interp1d
import numpy as np

def offset_interpolation(cal_imgs):

    cal_img_interp_funcs = [[] for _ in range(4)]

    for i in range(4):

        #separate images so the interpolation is only performed on the UCS images,
        #as these are the ones that have been consistently taken throughout the panorama.
        #need to check with BAE on if this will be the case for all future panoramas
        ucs_imgs = [cal for cal in cal_imgs[i] if cal[1] == 1]
        hcs_imgs = [cal for cal in cal_imgs[i] if cal[1] != 1]

        #first UCS image temperature looked anomalous so it's being excluded from interpolation for now
        DN_arrays = np.stack([item[0] for item in ucs_imgs[1:]], axis=0)
        img_ids = [item[2] for item in ucs_imgs[1:]]
        temp1_vals = [item[3] for item in ucs_imgs[1:]]
        temp2_vals = [item[4] for item in ucs_imgs[1:]]

        new_DN = interp1d(img_ids, DN_arrays, axis=0, fill_value='extrapolate')
        new_temp1 = interp1d(img_ids, temp1_vals, fill_value='extrapolate')
        new_temp2 = interp1d(img_ids, temp2_vals, fill_value='extrapolate')

        #create a dictionary to hold the results {img_id: tuple_data}
        # This will temporarily hold the interpolated "placeholders"
        combined_data = {}
        
        #new image ids corresponding to the interpolated offset images
        #starts at 2 because the first UCS image starts at id 2
        new_img_ids = np.arange(2, img_ids[-1] + 1, 1)

        for id in new_img_ids:
            combined_data[id] = (new_DN(id), 1, id, new_temp1(id), new_temp2(id))

        #OVERWRITE with HCS images - this is important because we will need the HCS to calculate the gain
        #since HCS IDs already exist in the dictionary, this replaces the 
        #interpolated version with the real HCS version.
        for hcs in hcs_imgs:

            #extract the image ID of the HCS image and replace the corresponding entry
            #in dictionary with the actual HCS data
            h_id = hcs[2]
            combined_data[h_id] = hcs

        #convert dictionary back to a sorted list
        sorted_ids = sorted(combined_data.keys())

        for id in sorted_ids:
            cal_img_interp_funcs[i].append(combined_data[id])

    return tuple(cal_img_interp_funcs)




