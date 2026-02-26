#calculate the true radiance of the onboard sources by transferring the radiance from the external source
#this occurs when the DN difference between the onboard and external sources is zero
#%%
import numpy as np


def find_true_radiance(TVAC, diff1_DN_1CS, diff2_DN_1CS, lab1_rad_1CS, lab2_rad_1CS, diff1_DN_2CS, diff2_DN_2CS, lab1_rad_2CS, lab2_rad_2CS):

    if TVAC == 'hot' or TVAC == 'cold' or TVAC == 'ambient':
           
        #true radiance of HCS hot 
        #output np.nan for instances where the denominator is equal to zero 
        with np.errstate(divide='ignore', invalid='ignore'):
                denom_1CS = diff2_DN_1CS - diff1_DN_1CS
                onb_rad_1CS = np.where(
                    denom_1CS != 0,
                    (lab1_rad_1CS * diff2_DN_1CS - diff1_DN_1CS * lab2_rad_1CS) / denom_1CS,
                    np.nan
                )

        #true radiance of UCS hot 
        with np.errstate(divide='ignore', invalid='ignore'):
                denom_2CS = diff2_DN_2CS - diff1_DN_2CS
                onb_rad_2CS = np.where(
                    denom_2CS != 0,
                    (lab1_rad_2CS * diff2_DN_2CS - diff1_DN_2CS * lab2_rad_2CS) / denom_2CS,
                    np.nan
                )

        return onb_rad_1CS, onb_rad_2CS
    
    else:
          
        with np.errstate(divide='ignore', invalid='ignore'):
            denom_1CS = diff2_DN_1CS - diff1_DN_1CS
            onb_rad_1CS = np.where(
                denom_1CS != 0,
                (lab1_rad_1CS * diff2_DN_1CS - diff1_DN_1CS * lab2_rad_1CS) / denom_1CS,
                np.nan
            )

        return onb_rad_1CS
# %%
