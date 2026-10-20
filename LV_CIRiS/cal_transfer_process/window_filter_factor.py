import numpy as np
from scipy.integrate import quad

from read_filter_excel import read_filter_excel
from ubol_window import read_ubol_window

window_interp = read_ubol_window('../filter_functions', 'ubol_window_transmission.xlsx', 'Sheet1')
b1_spec_interp = read_filter_excel('../filter_functions', 'Band1_LV-CIRIS.xlsx', '14', 9)
b2_spec_interp = read_filter_excel('../filter_functions', 'Band2_LV-CIRIS.xlsx', '24', 9)
b3_spec_interp = read_filter_excel('../filter_functions', 'Band3_LV-CIRIS.xlsx', '26', 9)
b4_spec_interp = read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7)

b1_lambda1 = 6.5e-6 #m
b1_lambda2 = 8.0e-6 #m

b2_lambda1 = 6.8e-6 #m
b2_lambda2 = 8.2e-6 #m

b3_lambda1 = 7.0e-6 #m
b3_lambda2 = 8.6e-6 #m

b4_lambda1 = 9.0e-6 #m
b4_lambda2 = 1.5e-5 #m


def calculate_window_filter_factor(spec_interp, window_interp, lambda1, lambda2):


    def integral_func_1(wl):
    
        # Convert wl from meters → microns to match spec_interp
        wl_um = wl * 1e6
        
        return spec_interp(wl_um) * window_interp(wl_um)
    
    def integral_func_2(wl):
    
        # Convert wl from meters → microns to match spec_interp
        wl_um = wl * 1e6
        
        return spec_interp(wl_um)
    
    numerator, error = quad(integral_func_1, lambda1, lambda2, limit=5000)
    denominator, error = quad(integral_func_2, lambda1, lambda2, limit=5000)
    
    return(numerator / denominator)


b1_win_factor = calculate_window_filter_factor(b1_spec_interp, window_interp, b1_lambda1, b1_lambda2)
np.save('../npy_products/b1_win_factor.npy', b1_win_factor)
b2_win_factor = calculate_window_filter_factor(b2_spec_interp, window_interp, b2_lambda1, b2_lambda2)
np.save('../npy_products/b2_win_factor.npy', b2_win_factor)
b3_win_factor = calculate_window_filter_factor(b3_spec_interp, window_interp, b3_lambda1, b3_lambda2)
np.save('../npy_products/b3_win_factor.npy', b3_win_factor)
b4_win_factor = calculate_window_filter_factor(b4_spec_interp, window_interp, b4_lambda1, b4_lambda2)
np.save('../npy_products/b4_win_factor.npy', b4_win_factor)

print(b4_win_factor)