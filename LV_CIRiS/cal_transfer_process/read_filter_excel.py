#Read the corresponding excel file for each filter and extract the wavelength (nm) and transmission data (0-1)
#Create an interpolator for the filter response as a function of wavelength in micrometers (μm)
#arguments:
# - dirname: the directory where the excel file is located
#- filename: the name of the excel
#- sheet: the sheet name in the excel file
#- skipnum: the number of rows to skip at the beginning of the sheet
#returns:
#- spec_interp: an interpolator function that takes wavelength in μm and returns the corresponding filter response

#%%
import os
import pandas as pd
import numpy as np


def read_filter_excel(dirname, filename, sheet, skipnum):
    
    df = pd.read_excel(os.path.join(dirname, filename), sheet_name=sheet, skiprows=skipnum)
    
    #errors='coerce' turns anything that isn't a number into NaN
    #then convert both columns to numpy arrays
    wl_nm = pd.to_numeric(df.iloc[:, 0], errors='coerce').to_numpy()
    resp  = pd.to_numeric(df['Average'], errors='coerce').to_numpy()

    #only keep the rows where both wavelength and response are finite numbers and convert wavelength to microns
    good = np.isfinite(wl_nm) & np.isfinite(resp)   
    wl_um, resp = wl_nm[good] * 1e-3, resp[good]

    #get sorted index order of wavelengths
    order = np.argsort(wl_um)                       
    
    return resp[order], wl_um[order]

