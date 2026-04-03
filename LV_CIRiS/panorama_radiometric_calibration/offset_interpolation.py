#this function performs an interpolation of the UCS calibration images so that each science image
#has a corresponding interpolated offset image

from scipy.interpolate import interp1d
import numpy as np

def offset_interpolation(cal_imgs):

    cal_img_interp_funcs = [[] for _ in range(4)]

    for i in range(4):

        #filter out calibration images to only keep UCS images (these are the ones that 
        #have been consistently taken throughout the panorama)
        #Need to check with BAE on if this will be the case for all future panoramas
        cal_imgs = [cal for cal in cal_imgs[i] if cal[1] == 1]  # Only UCS calibrations

        #first UCS image temperature looked anomalous so it's being excluded from interpolation for now
        DN_arrays = np.stack([item[0] for item in cal_imgs[i][1:]], axis=0)
        img_ids = [item[2] for item in cal_imgs[i][1:]]
        temp1_vals = [item[3] for item in cal_imgs[i][1:]]
        temp2_vals = [item[4] for item in cal_imgs[i][1:]]

        new_DN = interp1d(img_ids, DN_arrays, axis=0, fill_value='extrapolate')
        new_temp1 = interp1d(img_ids, temp1_vals, fill_value='extrapolate')
        new_temp2 = interp1d(img_ids, temp2_vals, fill_value='extrapolate')

        #new image ids corresponding to the interpolated offset images
        #starts at 2 because the first UCS image starts at id 2
        new_img_ids = np.arange(2, img_ids[-1]+1, 1)
        cal_src = [1] * len(new_img_ids)

        for num, id in enumerate(new_img_ids):
            cal_img_interp_funcs[i].append((new_DN(id), cal_src[num], id, new_temp1(id), new_temp2(id)))


    return tuple(cal_img_interp_funcs)