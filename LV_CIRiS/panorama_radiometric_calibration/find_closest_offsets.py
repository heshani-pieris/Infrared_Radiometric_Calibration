def find_closest_offsets(cal_imgs, sci_imgs):

    closest_offset = [[] for _ in range(4)]

    for i in range(4):

        # 1. Pre-filter the calibration list so we only look at UCS (cal_src == 1)
        # This prevents the loop from checking HCS images every time
        calibration_images = [cal for cal in cal_imgs[i] if cal[1] == 1]  # Only UCS calibrations
        science_images = sci_imgs[i]

        for sci_data, sci_id in science_images:

            # 2. Find the calibration in our UCS-only list with the smallest ID difference
            # We use a lambda to find the minimum based on the absolute ID difference
            best_cal = min(calibration_images, key=lambda x: abs(sci_id - x[2]))
        
            closest_offset[i].append((best_cal[0], best_cal[2]))

    return tuple(closest_offset)