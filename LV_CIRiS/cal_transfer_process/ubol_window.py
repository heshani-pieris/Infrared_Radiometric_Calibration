import os
import pandas as pd
from scipy.interpolate import interp1d


def read_ubol_window(dirname, filename, sheet):

    excel_path = os.path.join(dirname, filename)
    df = pd.read_excel(excel_path, sheet_name=sheet)

    #extract the wavelength and transmission data from the first two columns of the data sheet
    wavelength_um = df['Wavelength'].values  
    transmission = df['Transmission'].values           

    # Create interpolator using μm
    window_interp = interp1d(
        wavelength_um,
        transmission,
        bounds_error=False,
        fill_value=0.0
    )
    return window_interp