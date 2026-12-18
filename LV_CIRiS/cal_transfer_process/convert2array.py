#%%
#convert the singular apparent radiance values to 2D arrays of the repeated value

import numpy as np


def convert2array(num, shape):
    
    array_like = np.zeros((shape))
    new_array = np.full_like(array_like, num)

    return(new_array)

# %%
