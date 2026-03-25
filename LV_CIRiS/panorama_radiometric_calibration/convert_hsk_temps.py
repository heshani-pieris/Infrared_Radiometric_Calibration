#this function converts the raw temperature sensor bits in the hsk to actual temperatures 
#in degrees Celsius using the reference temperatures and their corresponding bits from the header. 

#The band IDs are defined as follows
#0./0x0  - IR science port
#1./0x1  - IR unheated cal
#2./0x2  - IR heated cal
#3./0x3  - IR sky view cal

#TEMPSENSE_2	float	degC	Unheated Cal Source
#TEMPSENSE_3	float	degC	Heated Cal Source
#TEMPSENSE_10	float	degC	Unheated Cal Source (backup)
#TEMPSENSE_11	float	degC	Heated Cal Source (backup)

#TS_REF_0	float	degC	Reference temperature -50°C	
#TS_REF_1	float	degC	Reference temperature +50°C

#TS_REF_2	float	degC	Reference temperature 0°C
#TS_REF_3	float	degC	Reference temperature +20°C

import numpy as np

def convert_temps(header, cal_src):
    
    ref_temps = [-50, 50, 0, 20]

    #extract reference bits from header
    ref_keys = ['TS_REF_0', 'TS_REF_1', 'TS_REF_2', 'TS_REF_3']
    ref_bits = [header.get(k) for k in ref_keys]
    
    #fit a linear model to convert raw bits to actual temperatures
    m, c = np.polyfit(ref_bits, ref_temps, 1)

    #convert UCS Sensors (TEMPSENSE_2 and TEMPSENSE_10) and HCS Sensors (TEMPSENSE_3 and TEMPSENSE_11) to actual temperatures
    if cal_src == 1:
        
        # UCS Sensors
        t1_raw = header.get('HIERARCH TEMPSENSE_2')
        t2_raw = header.get('HIERARCH TEMPSENSE_10')
        t1, t2 = m * t1_raw + c, m * t2_raw + c
        
    elif cal_src == 2:
        
        # HCS Sensors
        t1_raw = header.get('HIERARCH TEMPSENSE_3')
        t2_raw = header.get('HIERARCH TEMPSENSE_11')
        t1, t2 = m * t1_raw + c, m * t2_raw + c
    
    else:
        return None
    
    return t1, t2