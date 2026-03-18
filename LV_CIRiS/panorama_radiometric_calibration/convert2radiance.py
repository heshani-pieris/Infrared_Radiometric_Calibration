def radiance_calibration(calsrc_radiance, sci_imgs, offsets, gains):

    final_radiance = [[] for _ in range(4)]

    for i in range(4):

        radiance_lookup = {item[2]: item[0] for item in calsrc_radiance[i]}

        for idx, sci in enumerate(sci_imgs[i]):
    
            offset_id = offsets[i][idx][1]
            offset_dn = offsets[i][idx][0]
            offset_radiance = radiance_lookup.get(offset_id)
            
                
            science_rad = ((sci[0] - offset_dn) * gains[i]) + offset_radiance
    
            final_radiance[i].append((science_rad, sci[1]))

    return tuple(final_radiance)