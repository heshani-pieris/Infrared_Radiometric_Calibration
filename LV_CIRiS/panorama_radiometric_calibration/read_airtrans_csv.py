#this function is used to extract the wavelength and air transmission data from the csv file 
#this returns the wavelength and air tranmission data with the wavelength in ascending order
#this is used for the emitted radiance function and is only necessary for **ambient datasets**
# Data: [MODTRAN data from BAE Bill Baugh], [3 m] horizontal path at [1655 m].


import numpy as np
import pandas as pd

def read_airtrans_csv(filename):

    """
    Returns (transmission, wavelength_um), sorted by ascending wavelength
    (np.interp requires increasing x). Transmission is a fraction (0-1);
    wavelength is in µm. Non-numeric rows (headers, blanks) are dropped.
    """

    csv_path = filename
    df = pd.read_csv(csv_path)

    #extract the wavelength and transmission data from the first two columns of the data sheet
    wavelength = pd.to_numeric(df.iloc[:, 0], errors='coerce').to_numpy()  
    transmission = pd.to_numeric(df.iloc[:, 1], errors='coerce').to_numpy()         

    good = np.isfinite(wavelength) & np.isfinite(transmission)   
    wavelength, transmission = wavelength[good], transmission[good]

    order = np.argsort(wavelength)                       
    
    return transmission[order], wavelength[order]