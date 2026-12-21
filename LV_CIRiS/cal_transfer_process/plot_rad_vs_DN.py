import numpy as np
import matplotlib.pyplot as plt

def plot_rad_vs_DN(lab1_DN_HCS, lab2_DN_HCS, onb1_DN_HCS, onb2_DN_HCS,
                   lab1_rad_HCS, lab2_rad_HCS, onb_rad_HCS,
                   lab1_DN_UCS, lab2_DN_UCS, onb1_DN_UCS, onb2_DN_UCS,
                   lab1_rad_UCS, lab2_rad_UCS, onb_rad_UCS, col_start, col_end):

    x_DN_HCS = np.array([
        np.mean(lab1_DN_HCS[300:340, col_start:col_end]), 
        np.mean(lab2_DN_HCS[300:340, col_start:col_end]), 
        np.mean(onb1_DN_HCS[300:340, col_start:col_end]), 
        np.mean(onb2_DN_HCS[300:340, col_start:col_end])
    ]) 

    y_rad_HCS = np.array([
        lab1_rad_HCS, 
        lab2_rad_HCS, 
        np.mean(onb_rad_HCS[300:340, col_start:col_end]), 
        np.mean(onb_rad_HCS[300:340, col_start:col_end])
    ])

    x_DN_UCS = np.array([
        np.mean(lab1_DN_UCS[300:340, col_start:col_end]), 
        np.mean(lab2_DN_UCS[300:340, col_start:col_end]), 
        np.mean(onb1_DN_UCS[300:340, col_start:col_end]), 
        np.mean(onb2_DN_UCS[300:340, col_start:col_end])
    ]) 

    y_rad_UCS = np.array([
        lab1_rad_UCS, 
        lab2_rad_UCS, 
        np.mean(onb_rad_UCS[300:340, col_start:col_end]), 
        np.mean(onb_rad_UCS[300:340, col_start:col_end])
    ])

    # Fit line through first two points only (NIST)
    nist_indices = [0, 1]
    cal_indices = [2, 3]

    slope_HCS, intercept_HCS = np.polyfit(x_DN_HCS[nist_indices], y_rad_HCS[nist_indices], 1)
    print('HCS slope = {}, HCS intercept = {}'.format(slope_HCS, intercept_HCS))

    slope_UCS, intercept_UCS = np.polyfit(x_DN_UCS[nist_indices], y_rad_UCS[nist_indices], 1)
    print('UCS slope = {}, UCS intercept = {}'.format(slope_UCS, intercept_UCS))

    # Generate fit line for visualization
    x_fit_HCS = np.linspace(32000, 32850, 100)
    y_fit_HCS = slope_HCS * x_fit_HCS + intercept_HCS

    x_fit_UCS = np.linspace(32000, 32850, 100)
    y_fit_UCS = slope_UCS * x_fit_UCS + intercept_UCS

    # Create figure
    plt.figure(figsize=(8, 6))

    # Plot NIST points
    plt.scatter(x_DN_HCS[nist_indices], y_rad_HCS[nist_indices], color='blue', marker='o', s=100, label='External Blackbody for HCS')
    plt.scatter(x_DN_UCS[nist_indices], y_rad_UCS[nist_indices], color='green', marker='o', s=100, label='External Blackbody for UCS')

    # Plot UCS points
    plt.scatter(x_DN_HCS[cal_indices], y_rad_HCS[cal_indices], color='red', marker='^', s=100, label='HCS Transferred Radiance')
    plt.scatter(x_DN_UCS[cal_indices], y_rad_UCS[cal_indices], color='gray', marker='^', s=100, label='UCS Transferred Radiance')

    # Plot fitted line
    plt.plot(x_fit_HCS, y_fit_HCS, 'k--', label='HCS Cal Transfer')
    plt.plot(x_fit_UCS, y_fit_UCS, 'b:', label='UCS Cal Transfer')

    # Axis labels
    plt.xlabel('DN', fontsize=13)
    plt.ylabel('Radiance (W m$^{-2}$ sr$^{-1}$)', fontsize=13)

    # Legend
    plt.legend()

    # Grid
    #plt.grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.show()