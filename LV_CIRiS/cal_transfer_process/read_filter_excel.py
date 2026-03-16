#Read the corresponding excel file for each filter and extract the wavelength (nm) and transmission data (0-1)
#Create an interpolator for the filter response as a function of wavelength in micrometers (μm)
#arguments:
# - dirname: the directory where the excel file is located
#- filename: the name of the excel
#- sheet: the sheet name in the excel file
#- skipnum: the number of rows to skip at the beginning of the sheet
#returns:
#- spec_interp: an interpolator function that takes wavelength in μm and returns the corresponding filter response

import os
import pandas as pd
from scipy.interpolate import interp1d


def read_filter_excel(dirname, filename, sheet, skipnum):

    excel_path = os.path.join(dirname, filename)
    df = pd.read_excel(excel_path, sheet_name=sheet, skiprows=skipnum)

    #extract the wavelength and transmission data from the first two columns of the data sheet
    wavelength_nm = df.iloc[:, 0].values  
    response = df['Average'].values           

    wavelength_um = wavelength_nm * 1e-3

    # Create interpolator using μm
    spec_interp = interp1d(
        wavelength_um,
        response,
        bounds_error=False,
        fill_value=0.0
    )
    return spec_interp