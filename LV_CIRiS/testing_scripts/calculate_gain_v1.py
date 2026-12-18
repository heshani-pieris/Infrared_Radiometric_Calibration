import numpy as np
import matplotlib.pyplot as plt
import sys
import os

# Get the directory of the current script (scripts/)
current_dir = os.path.dirname(os.path.abspath(__file__))

# Get the parent directory (Project_Root/)
parent_dir = os.path.dirname(current_dir)

# Add the parent directory to sys.path
sys.path.append(parent_dir)

from cal_transfer_process.read_filter_excel import read_filter_excel    
from cal_transfer_process.calculate_radiance import calculate_radiance
from cal_transfer_process.open_FITS_cube import open_FITS
from cal_transfer_process.ubol_window import read_ubol_window

transmission_funcs = [
        read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7),
        read_filter_excel('../filter_functions', 'Band3_LV-CIRIS.xlsx', '26', 9),
        read_filter_excel('../filter_functions', 'Band2_LV-CIRIS.xlsx', '24', 9),
        read_filter_excel('../filter_functions', 'Band1_LV-CIRIS.xlsx', '14', 9)
    ]

window_interp = read_ubol_window('../filter_functions', 'ubol_window_transmission.xlsx', 'Sheet1')

def planck_radiance(temp, filter_funcs, window_interp):

    lambda_ranges = [(9e-6, 1.45e-5), 
                     (7e-6, 8.6e-6), 
                     (6.8e-6, 8.2e-6), 
                     (6.5e-6, 8e-6)]  # wavelength ranges for each band

    shape = [
        (640, 77),
        (640, 163),
        (640, 163),
        (640, 77)
    ]
    
    emissivity = 0.9981

    planck_rad = [[] for _ in range(4)]

    for i in range(4):

        radiance = calculate_radiance(filter_funcs[i], lambda x: 1, temp, lambda_ranges[i][0], lambda_ranges[i][1], emissivity)
        planck_rad[i] = np.full(shape[i], radiance)

    return planck_rad


def true_rad(app_rad, cal_src):

    if cal_src == 'UCS':

        slope = [np.load('../npy_products/UCS_slope_lv_band4_480.npy'),
                 np.load('../npy_products/UCS_slope_lv_band3_480.npy'),
                 np.load('../npy_products/UCS_slope_lv_band2_480.npy'),
                 np.load('../npy_products/UCS_slope_lv_band1_480.npy')]
        
        intercept = [np.load('../npy_products/UCS_intercept_lv_band4_480.npy'),
                     np.load('../npy_products/UCS_intercept_lv_band3_480.npy'),
                     np.load('../npy_products/UCS_intercept_lv_band2_480.npy'),
                     np.load('../npy_products/UCS_intercept_lv_band1_480.npy')]

    elif cal_src == 'HCS':

        slope = [np.load('../npy_products/HCS_slope_lv_band4_480.npy'),
                 np.load('../npy_products/HCS_slope_lv_band3_480.npy'),
                 np.load('../npy_products/HCS_slope_lv_band2_480.npy'),
                 np.load('../npy_products/HCS_slope_lv_band1_480.npy')]
        
        intercept = [np.load('../npy_products/HCS_intercept_lv_band4_480.npy'),
                     np.load('../npy_products/HCS_intercept_lv_band3_480.npy'),
                     np.load('../npy_products/HCS_intercept_lv_band2_480.npy'),
                     np.load('../npy_products/HCS_intercept_lv_band1_480.npy')]

    true_rad = [[] for _ in range(4)]

    for i in range(4):

        true_rad[i] = (slope[i] * app_rad[i]) + intercept[i]

    return true_rad


def gain_for_calibration(cal_rad, leif_rad, cal_DN, leif_DN):

    slices = [(403, 480), 
              (240, 403), 
              (77, 240), 
              (0, 77)]

    gain_for_cal = np.empty(4, dtype=object)

    for i in range(4):

        cal_rad_band = cal_rad[i]
        leif_rad_band = leif_rad[i]
        cal_DN_band = cal_DN[:, slices[i][0]:slices[i][1]]  
        leif_DN_band = leif_DN[:, slices[i][0]:slices[i][1]]

        gain_for_cal[i] = (cal_rad_band - leif_rad_band) / (cal_DN_band - leif_DN_band)

    return gain_for_cal


image_array_cold = open_FITS('../fits_products', 'Cold_CIRIS_Cal_Transfer480.fits')
image_array_hot = open_FITS('../fits_products', 'Hot_CIRIS_Cal_Transfer480.fits')
image_array_ambient = open_FITS('../fits_products', 'Ambient_CIRIS_Cal_Transfer480.fits')
image_array_ramp = open_FITS('../fits_products', 'RampToAmbient_CIRIS_Cal_Transfer480.fits')


cold_UCS_leif_temp = 0.717
cold_UCS_leif_rad = planck_radiance(cold_UCS_leif_temp, transmission_funcs, lambda x: 1)
UCS_leif_DN_cold = image_array_cold[12]

UCS_cold_tempa = np.mean([-19.21088140116764, -19.12948757297748])
UCS_cold_app_rada = planck_radiance(UCS_cold_tempa, transmission_funcs, lambda x: 1)
UCS_cold_true_rada = true_rad(UCS_cold_app_rada, 'UCS')
UCS_cold_DNa = image_array_cold[11]

UCS_cold_tempb = np.mean([-19.210545666861286, -19.127206939694716])
UCS_cold_app_radb = planck_radiance(UCS_cold_tempb, transmission_funcs, lambda x: 1)
UCS_cold_true_radb = true_rad(UCS_cold_app_radb, 'UCS')
UCS_cold_DNb = image_array_cold[14]

gain_UCS_cold = gain_for_calibration(UCS_cold_true_rada, cold_UCS_leif_rad, UCS_cold_DNa, UCS_leif_DN_cold)
np.save('../npy_products/gain_UCS_cold.npy', gain_UCS_cold)
plt.figure()
plt.pcolormesh(gain_UCS_cold[0], cmap='viridis')
plt.title('Gain for UCS Cold - Band 4')
plt.colorbar()
plt.show()


cold_HCS_leif_temp = 10.07
cold_HCS_leif_rad = planck_radiance(cold_HCS_leif_temp, transmission_funcs, lambda x: 1)
HCS_leif_DN_cold = image_array_cold[17]

HCS_cold_tempa = np.mean([-9.912605504587155, -9.89322602168474])
HCS_cold_app_rada = planck_radiance(HCS_cold_tempa, transmission_funcs, lambda x: 1)
HCS_cold_true_rada = true_rad(HCS_cold_app_rada, 'HCS')
HCS_cold_DNa = image_array_cold[16]

HCS_cold_tempb = np.mean([-9.899865543414798, -9.88629877387605])
HCS_cold_app_radb = planck_radiance(HCS_cold_tempb, transmission_funcs, lambda x: 1)
HCS_cold_true_radb = true_rad(HCS_cold_app_radb, 'HCS')
HCS_cold_DNb = image_array_cold[19]

gain_HCS_cold = gain_for_calibration(HCS_cold_true_rada, cold_HCS_leif_rad, HCS_cold_DNa, HCS_leif_DN_cold)
np.save('../npy_products/gain_HCS_cold.npy', gain_HCS_cold)
plt.figure()
plt.pcolormesh(gain_HCS_cold[0], cmap='viridis')
plt.title('Gain for HCS Cold - Band 4')
plt.colorbar()
plt.show()


hot_UCS_leif_temp = 31.998
hot_UCS_leif_rad = planck_radiance(hot_UCS_leif_temp, transmission_funcs, lambda x: 1)
UCS_leif_DN_hot = image_array_hot[17]

UCS_hot_tempa = np.mean([50.58066446569519, 50.62097260170006])
UCS_hot_app_rada = planck_radiance(UCS_hot_tempa, transmission_funcs, lambda x: 1)
UCS_hot_true_rada = true_rad(UCS_hot_app_rada, 'UCS')
UCS_hot_DNa = image_array_hot[16]

UCS_hot_tempb = np.mean([50.54795813106796, 50.59227017597088])
UCS_hot_app_radb = planck_radiance(UCS_hot_tempb, transmission_funcs, lambda x: 1)
UCS_hot_true_radb = true_rad(UCS_hot_app_radb, 'UCS')
UCS_hot_DNb = image_array_hot[19]

gain_UCS_hot = gain_for_calibration(UCS_hot_true_rada, hot_UCS_leif_rad, UCS_hot_DNa, UCS_leif_DN_hot)
np.save('../npy_products/gain_UCS_hot.npy', gain_UCS_hot)
plt.figure()
plt.pcolormesh(gain_UCS_hot[0], cmap='viridis')
plt.title('Gain for UCS Hot - Band 4')
plt.colorbar()
plt.show()


hot_HCS_leif_temp = 39.998
hot_HCS_leif_rad = planck_radiance(hot_HCS_leif_temp, transmission_funcs, lambda x: 1)
HCS_leif_DN_hot = image_array_hot[12]

HCS_hot_tempa = np.mean([60.02635121803141, 59.98201563330045])
HCS_hot_app_rada = planck_radiance(HCS_hot_tempa, transmission_funcs, lambda x: 1)
HCS_hot_true_rada = true_rad(HCS_hot_app_rada, 'HCS')
HCS_hot_DNa = image_array_hot[11]

HCS_hot_tempb = np.mean([59.998508798543696, 59.982395327669906])
HCS_hot_app_radb = planck_radiance(HCS_hot_tempb, transmission_funcs, lambda x: 1)
HCS_hot_true_radb = true_rad(HCS_hot_app_radb, 'HCS')
HCS_hot_DNb = image_array_hot[14]

gain_HCS_hot = gain_for_calibration(HCS_hot_true_rada, hot_HCS_leif_rad, HCS_hot_DNa, HCS_leif_DN_hot)
np.save('../npy_products/gain_HCS_hot.npy', gain_HCS_hot)
plt.figure()
plt.pcolormesh(gain_HCS_hot[0], cmap='viridis')
plt.title('Gain for HCS Hot - Band 4')
plt.colorbar()
plt.show()


amb_UCS_leif_temp = 15.0015
amb_UCS_leif_rad = planck_radiance(amb_UCS_leif_temp, transmission_funcs, lambda x: 1)
UCS_leif_DN_amb = image_array_ambient[2]

UCS_amb_tempa = np.mean([26.504603355348067, 26.546936536855696])
UCS_amb_app_rada = planck_radiance(UCS_amb_tempa, transmission_funcs, lambda x: 1)
UCS_amb_true_rada = true_rad(UCS_amb_app_rada, 'UCS')
UCS_amb_DNa = image_array_ambient[1]

UCS_amb_tempb = np.mean([26.478472622478392, 26.522775502464924])
UCS_amb_app_radb = planck_radiance(UCS_amb_tempb, transmission_funcs, lambda x: 1)
UCS_amb_true_radb = true_rad(UCS_amb_app_radb, 'UCS')
UCS_amb_DNb = image_array_ambient[4]

gain_UCS_amb = gain_for_calibration(UCS_amb_true_rada, amb_UCS_leif_rad, UCS_amb_DNa, UCS_leif_DN_amb)
np.save('../npy_products/gain_UCS_amb.npy', gain_UCS_amb)
plt.figure()
plt.pcolormesh(gain_UCS_amb[0], cmap='viridis')
plt.title('Gain for UCS Amb - Band 4')
plt.colorbar()
plt.show()


amb_HCS_leif_temp = 15.0005
amb_HCS_leif_rad = planck_radiance(amb_HCS_leif_temp, transmission_funcs, lambda x: 1)
HCS_leif_DN_amb = image_array_ambient[7]

HCS_amb_tempa = np.mean([34.98509479751252, 34.9589143788867])
HCS_amb_app_rada = planck_radiance(HCS_amb_tempa, transmission_funcs, lambda x: 1)
HCS_amb_true_rada = true_rad(HCS_amb_app_rada, 'HCS')
HCS_amb_DNa = image_array_ambient[6]

HCS_amb_tempb = np.mean([35.0139306029579, 35.0106339576856])
HCS_amb_app_radb = planck_radiance(HCS_amb_tempb, transmission_funcs, lambda x: 1)
HCS_amb_true_radb = true_rad(HCS_amb_app_radb, 'HCS')
HCS_amb_DNb = image_array_ambient[9]

gain_HCS_amb = gain_for_calibration(HCS_amb_true_rada, amb_HCS_leif_rad, HCS_amb_DNa, HCS_leif_DN_amb)
np.save('../npy_products/gain_HCS_amb.npy', gain_HCS_amb)
plt.figure()
plt.pcolormesh(gain_HCS_amb[0], cmap='viridis') 
plt.title('Gain for HCS Amb - Band 4')
plt.colorbar()
plt.show()


ramp_HCS_leif_temp = 35.0455
ramp_HCS_leif_rad = planck_radiance(ramp_HCS_leif_temp, transmission_funcs, lambda x: 1)
HCS_leif_DN_ramp = image_array_ramp[7]

HCS_ramp_tempa = np.mean([15.091766998700741, 15.08982243395409])
HCS_ramp_app_rada = planck_radiance(HCS_ramp_tempa, transmission_funcs, lambda x: 1)
HCS_ramp_true_rada = true_rad(HCS_ramp_app_rada, 'HCS')
HCS_ramp_DNa = image_array_ramp[6]

HCS_ramp_tempb = np.mean([15.128723011825969, 15.124825865248994])
HCS_ramp_app_radb = planck_radiance(HCS_ramp_tempb, transmission_funcs, lambda x: 1)
HCS_ramp_true_radb = true_rad(HCS_ramp_app_radb, 'HCS')
HCS_ramp_DNb = image_array_ramp[9]

gain_HCS_ramp = gain_for_calibration(HCS_ramp_true_rada, ramp_HCS_leif_rad, HCS_ramp_DNa, HCS_leif_DN_ramp)
np.save('../npy_products/gain_HCS_ramp.npy', gain_HCS_ramp)
plt.figure()
plt.pcolormesh(gain_HCS_ramp[0], cmap='viridis')
plt.title('Gain for HCS Ramp - Band 4')
plt.colorbar()
plt.show()



def gain_and_intercept(cal_rad, leif_rad, cal_DN, leif_DN):

    roi_band = (slice(315, 325), slice(57, 77))
    roi_full = (slice(315, 325), slice(460, 480))

    gain = (
        np.mean(cal_rad[0][roi_band]) - np.mean(leif_rad[0][roi_band])
    ) / (
        np.mean(cal_DN[roi_full]) - np.mean(leif_DN[roi_full])
    )

    return gain


roi_band = (slice(315, 325), slice(57, 77))      # local Band 4 coords
roi_full = (slice(315, 325), slice(460, 480))    # full-frame coords


plt.figure()

plt.plot(
    [np.mean(UCS_leif_DN_cold[roi_full]), np.mean(UCS_cold_DNa[roi_full])], 
    [np.mean(cold_UCS_leif_rad[0][roi_band]), np.mean(UCS_cold_true_rada[0][roi_band])], 
    color='blue', 
    linestyle='-', 
    marker='o',
    label = 'UCS Cold')
#plt.plot(
    #[np.mean(UCS_leif_DN_cold[roi_full]), np.mean(UCS_cold_DNb[roi_full])], 
    #[np.mean(cold_UCS_leif_rad[0][roi_band]), np.mean(UCS_cold_true_radb[0][roi_band])], 
    #color='blue', 
    #linestyle='--', 
    #marker='s',
    #label = 'UCS Cold B')

plt.plot(
    [np.mean(UCS_leif_DN_hot[roi_full]), np.mean(UCS_hot_DNa[roi_full])], 
    [np.mean(hot_UCS_leif_rad[0][roi_band]), np.mean(UCS_hot_true_rada[0][roi_band])], 
    color='red',
    linestyle='-', 
    marker='o',
    label = 'UCS Hot')
#plt.plot(
    #[np.mean(UCS_leif_DN_hot[roi_full]), np.mean(UCS_hot_DNb[roi_full])], 
    #[np.mean(hot_UCS_leif_rad[0][roi_band]), np.mean(UCS_hot_true_radb[0][roi_band])], 
    #color='red', 
    #linestyle='--', 
    #marker='s',
    #label = 'UCS Hot B')

plt.plot(
    [np.mean(UCS_leif_DN_amb[roi_full]), np.mean(UCS_amb_DNa[roi_full])], 
    [np.mean(amb_UCS_leif_rad[0][roi_band]), np.mean(UCS_amb_true_rada[0][roi_band])], 
    color='green', 
    linestyle='-', 
    marker='o',
    label = 'UCS Amb')
#plt.plot(
    #[np.mean(UCS_leif_DN_amb[roi_full]), np.mean(UCS_amb_DNb[roi_full])], 
    #[np.mean(amb_UCS_leif_rad[0][roi_band]), np.mean(UCS_amb_true_radb[0][roi_band])], 
    #color='green', 
    #linestyle='--', 
    #marker='s',
    #label = 'UCS Amb B')

plt.plot(
    [np.mean(HCS_leif_DN_cold[roi_full]), np.mean(HCS_cold_DNa[roi_full])], 
    [np.mean(cold_HCS_leif_rad[0][roi_band]), np.mean(HCS_cold_true_rada[0][roi_band])], 
    color='cyan',   
    linestyle='-', 
    marker='o',
    label = 'HCS Cold')
#plt.plot(
    #[np.mean(HCS_leif_DN_cold[roi_full]), np.mean(HCS_cold_DNb[roi_full])], 
    #[np.mean(cold_HCS_leif_rad[0][roi_band]), np.mean(HCS_cold_true_radb[0][roi_band])], 
    #color='cyan',   
    #linestyle='--', 
    #marker='s',
    #label = 'HCS Cold B')

plt.plot(
    [np.mean(HCS_leif_DN_hot[roi_full]), np.mean(HCS_hot_DNa[roi_full])], 
    [np.mean(hot_HCS_leif_rad[0][roi_band]), np.mean(HCS_hot_true_rada[0][roi_band])], 
    color='magenta',
    linestyle='-', 
    marker='o',
    label = 'HCS Hot')
#plt.plot(
    #[np.mean(HCS_leif_DN_hot[roi_full]), np.mean(HCS_hot_DNb[roi_full])], 
    #[np.mean(hot_HCS_leif_rad[0][roi_band]), np.mean(HCS_hot_true_radb[0][roi_band])], 
    #color='magenta',
    #linestyle='--', 
    #marker='s',
    #label = 'HCS Hot B')

plt.plot(
    [np.mean(HCS_leif_DN_amb[roi_full]), np.mean(HCS_amb_DNa[roi_full])], 
    [np.mean(amb_HCS_leif_rad[0][roi_band]), np.mean(HCS_amb_true_rada[0][roi_band])], 
    color='limegreen',
    linestyle='-', 
    marker='o',
    label = 'HCS Amb')
#plt.plot(
    #[np.mean(HCS_leif_DN_amb[roi_full]), np.mean(HCS_amb_DNb[roi_full])], 
    #[np.mean(amb_HCS_leif_rad[0][roi_band]), np.mean(HCS_amb_true_radb[0][roi_band])], 
    #color='limegreen',
    #linestyle='--', 
    #marker='s',
    #label = 'HCS Amb B')

plt.plot(
    [np.mean(HCS_leif_DN_ramp[roi_full]), np.mean(HCS_ramp_DNa[roi_full])], 
    [np.mean(ramp_HCS_leif_rad[0][roi_band]), np.mean(HCS_ramp_true_rada[0][roi_band])], 
    color='orange',
    linestyle='-', 
    marker='o',
    label = 'HCS Ramp')
#plt.plot(
    #[np.mean(HCS_leif_DN_ramp[roi_full]), np.mean(HCS_ramp_DNb[roi_full])], 
    #[np.mean(ramp_HCS_leif_rad[0][roi_band]), np.mean(HCS_ramp_true_radb[0][roi_band])], 
    #color='orange',
    #linestyle='--', 
    #marker='s',
    #label = 'HCS Ramp B')

plt.plot(
    [33079.41, 32750.59], 
    [4.868e+01, 4.359e+01], 
    color='k',
    linestyle='-', 
    marker='o',
    label = 'Panorama (HCS & UCS)')


plt.xlabel('DN')
plt.ylabel('Radiance (W/m$^2$/sr)')
plt.title('Instrument Response at Different Temperatures')

plt.legend(loc='upper left', bbox_to_anchor=(1.05, 1))
plt.tight_layout()
plt.show()


cold_UCS_gain = gain_and_intercept(UCS_cold_true_rada, cold_UCS_leif_rad, UCS_cold_DNa, UCS_leif_DN_cold)
cold_HCS_gain = gain_and_intercept(HCS_cold_true_rada, cold_HCS_leif_rad, HCS_cold_DNa, HCS_leif_DN_cold)

hot_UCS_gain = gain_and_intercept(UCS_hot_true_rada, hot_UCS_leif_rad, UCS_hot_DNa, UCS_leif_DN_hot)
hot_HCS_gain = gain_and_intercept(HCS_hot_true_rada, hot_HCS_leif_rad, HCS_hot_DNa, HCS_leif_DN_hot)

amb_UCS_gain = gain_and_intercept(UCS_amb_true_rada, amb_UCS_leif_rad, UCS_amb_DNa, UCS_leif_DN_amb)
amb_HCS_gain = gain_and_intercept(HCS_amb_true_rada, amb_HCS_leif_rad, HCS_amb_DNa, HCS_leif_DN_amb)

ramp_HCS_gain = gain_and_intercept(HCS_ramp_true_rada, ramp_HCS_leif_rad, HCS_ramp_DNa, HCS_leif_DN_ramp)


plt.figure()

plt.plot(
    [0.717, 15.001, 31.998],
    [cold_UCS_gain, amb_UCS_gain, hot_UCS_gain],
    color='blue',
    linestyle='-',
    marker='o',
    label = 'UCS')

plt.plot(
    [10.07, 15.0005,  35.0455, 39.998],
    [cold_HCS_gain, amb_HCS_gain, ramp_HCS_gain, hot_HCS_gain],
    color='red',    
    linestyle='-',
    marker='o',
    label = 'HCS')

plt.xlabel('Source Temperature (°C)')
plt.ylabel('Gain')
plt.title('Gain at Different Source Temperatures')
plt.legend(loc='upper left', bbox_to_anchor=(1.05, 1))
plt.tight_layout()
plt.show()

plt.figure()

plt.plot(
    [-52.6, 11.1, 25.4],
    [cold_UCS_gain, amb_UCS_gain, hot_UCS_gain],
    color='blue',
    linestyle='-',
    marker='o',
    label = 'UCS')

plt.plot(
    [-52.5, 9.6, 11.1, 25.4],
    [cold_HCS_gain, ramp_HCS_gain, amb_HCS_gain, hot_HCS_gain],
    color='red',    
    linestyle='-',
    marker='o',
    label = 'HCS')

plt.xlabel('Source Temperature (°C)')
plt.ylabel('Gain')
plt.title('Gain at Different Shroud Temperatures')
plt.legend(loc='upper left', bbox_to_anchor=(1.05, 1))
plt.tight_layout()
plt.show()


plt.figure()

plt.plot(
    [cold_UCS_leif_temp, UCS_cold_tempa], [cold_UCS_gain, cold_UCS_gain],
    color='blue',
    linestyle='-',
    marker='s',
    label = 'UCS Cold')
plt.plot(
    [hot_UCS_leif_temp, UCS_hot_tempa], [hot_UCS_gain, hot_UCS_gain],
    color='red',
    linestyle='-',
    marker='s',
    label = 'UCS Hot')
plt.plot(
    [amb_UCS_leif_temp, UCS_amb_tempa], [amb_UCS_gain, amb_UCS_gain],
    color='green',
    linestyle='-',
    marker='s',
    label = 'UCS Amb')  

plt.plot(
    [cold_HCS_leif_temp, HCS_cold_tempa], [cold_HCS_gain, cold_HCS_gain],
    color='cyan',
    linestyle='-',
    marker='s',
    label = 'HCS Cold')
plt.plot(
    [hot_HCS_leif_temp, HCS_hot_tempa], [hot_HCS_gain, hot_HCS_gain],
    color='magenta',
    linestyle='-',
    marker='s',
    label = 'HCS Hot')
plt.plot(
    [amb_HCS_leif_temp, HCS_amb_tempa], [amb_HCS_gain, amb_HCS_gain],
    color='limegreen',
    linestyle='-',
    marker='s',
    label = 'HCS Amb')
plt.plot(
    [ramp_HCS_leif_temp, HCS_ramp_tempa], [ramp_HCS_gain, ramp_HCS_gain],
    color='orange',
    linestyle='-',
    marker='s',
    label = 'HCS Ramp')

plt.plot(
    [25.758216343238328, 33.5433484308672], [1.546e-02, 1.546e-02],
    color='k',
    linestyle='-',
    marker='s',
    label = 'Panorama (HCS & UCS)')

plt.xlabel('Temperature (°C)')
plt.ylabel('Gain')
plt.title('Gain at Different Temperatures')
plt.legend(loc='upper left', bbox_to_anchor=(1.05, 1))
plt.tight_layout()

plt.show()



cold_UCS_gain_full = gain_for_calibration(UCS_cold_true_rada, cold_UCS_leif_rad, UCS_cold_DNa, UCS_leif_DN_cold)
#np.save('../npy_products', 'cold_UCS_gain_b4.npy', cold_UCS_gain_full)
cold_HCS_gain_full = gain_for_calibration(HCS_cold_true_rada, cold_HCS_leif_rad, HCS_cold_DNa, HCS_leif_DN_cold)
#np.save('../npy_products', 'cold_HCS_gain_b4.npy', cold_HCS_gain_full)


hot_UCS_gain_full = gain_for_calibration(UCS_hot_true_rada, hot_UCS_leif_rad, UCS_hot_DNa, UCS_leif_DN_hot)
#np.save('../npy_products', 'hot_UCS_gain_b4.npy', hot_UCS_gain_full)
hot_HCS_gain_full = gain_for_calibration(HCS_hot_true_rada, hot_HCS_leif_rad, HCS_hot_DNa, HCS_leif_DN_hot)
#np.save('../npy_products', 'hot_HCS_gain_b4.npy', hot_HCS_gain_full)


amb_UCS_gain_full = gain_for_calibration(UCS_amb_true_rada, amb_UCS_leif_rad, UCS_amb_DNa, UCS_leif_DN_amb)
#np.save('../npy_products', 'amb_UCS_gain_b4.npy', amb_UCS_gain_full)
amb_HCS_gain_full = gain_for_calibration(HCS_amb_true_rada, amb_HCS_leif_rad, HCS_amb_DNa, HCS_leif_DN_amb)
#np.save('../npy_products', 'amb_HCS_gain_b4.npy', amb_HCS_gain_full)


ramp_HCS_gain_full = gain_for_calibration(HCS_ramp_true_rada, ramp_HCS_leif_rad, HCS_ramp_DNa, HCS_leif_DN_ramp)
#np.save('../npy_products', 'ramp_HCS_gain_b4.npy', ramp_HCS_gain_full)
