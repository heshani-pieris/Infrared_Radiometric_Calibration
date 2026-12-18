#linear function to correct obtained radiance to expected radiance
#function is obtained from plotting the obtained radiance of the blackbody at 10C, 30C, 60C, 70C, 80C, 90C
#apply this to radiance that has been corrected for the atmospheric attenuation
#**ONLY use on ambient datasets**

import numpy as np

def corrected_radiance(emitted_radiance):

    cor_rad = [[] for _ in range(4)]

    m = np.array([1.2411565868809922, 1.4024308676968462, 1.7627128304542075, 0.838720358851488])
    b = np.array([-0.4006284295969993, -0.731121179775311, -2.1445328396677046, 8.955835524299289])

    for i in range(4):
        for rad_array, img_id in emitted_radiance[i]:
            corrected = m[i] * np.asarray(rad_array, dtype=float) + b[i]
            cor_rad[i].append((corrected, img_id))

    return tuple(cor_rad)