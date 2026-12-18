#this function is used to extract the wavelength and air transmission data from the csv file 
#this returns the wavelength and air tranmission data with the wavelength in ascending order
#this is used for the emitted radiance function and is only necessary for **ambient datasets**

import numpy as np
import pandas as pd

def read_airtrans_csv(filename):

    csv_path = filename
    df = pd.read_csv(csv_path)

    #extract the wavelength and transmission data from the first two columns of the data sheet
    wavelength = pd.to_numeric(df.iloc[:, 0], errors='coerce').to_numpy()  
    transmission = pd.to_numeric(df.iloc[:, 1], errors='coerce').to_numpy()         

    good = np.isfinite(wavelength) & np.isfinite(transmission)   # drop blank/text rows
    wavelength, transmission = wavelength[good], transmission[good]

    order = np.argsort(wavelength)                       # trapz needs ascending λ
    
    return transmission[order], wavelength[order]