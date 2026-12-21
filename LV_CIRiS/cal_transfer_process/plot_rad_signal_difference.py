import numpy as np
import matplotlib.pyplot as plt

def plot_rad_signal_difference(diff1_DN_HCS, diff2_DN_HCS, 
                               diff1_DN_UCS, diff2_DN_UCS, 
                               lab1_rad_HCS, lab2_rad_HCS, 
                               lab1_rad_UCS, lab2_rad_UCS, 
                               start_col, end_col, TVAC):

    slope_HCS = (lab2_rad_HCS - lab1_rad_HCS) / (np.mean(diff2_DN_HCS[300:340, start_col:end_col]) - np.mean(diff1_DN_HCS[300:340, start_col:end_col]))
    intercept_HCS = lab2_rad_HCS - (slope_HCS * np.mean(diff2_DN_HCS[300:340, start_col:end_col]))
    
    slope_UCS = (lab2_rad_UCS - lab1_rad_UCS) / (np.mean(diff2_DN_UCS[300:340, start_col:end_col]) - np.mean(diff1_DN_UCS[300:340, start_col:end_col]))
    intercept_UCS = lab2_rad_UCS - (slope_UCS * np.mean(diff2_DN_UCS[300:340, start_col:end_col]))

    plt.figure(figsize=(8,6))
    
    plt.plot([np.mean(diff1_DN_HCS[300:340, start_col:end_col]), np.mean(diff2_DN_HCS[300:340, start_col:end_col])], [lab1_rad_HCS, lab2_rad_HCS], color='red', linestyle='--', marker='o', label='HCS Calibration Transfer')
    plt.plot([np.mean(diff1_DN_UCS[300:340, start_col:end_col]), np.mean(diff2_DN_UCS[300:340, start_col:end_col])], [lab1_rad_UCS, lab2_rad_UCS], color='blue', linestyle='--', marker='o', label='UCS Calibration Transfer')
    plt.scatter(0, intercept_HCS, color='red', marker='^', s=100, label='Transferred HCS')
    plt.scatter(0, intercept_UCS, color='blue', marker='^', s=100, label='Transferred UCS')
    plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)
    plt.xlabel('Signal Difference (DN)', fontsize=13)

    plt.title('HCS & UCS Calibration Transfer from {} TVAC Test'.format(TVAC))
    plt.legend()
    plt.show()
    
    return intercept_HCS, intercept_UCS
