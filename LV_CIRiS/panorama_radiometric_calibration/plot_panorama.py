#this function removes the stripes in the full panorama, smoothes with a spatial filter and plots the original
#and denoised versions

import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import median_filter
from matplotlib.patches import Rectangle
#x0, y0: bottom-left corner (pixel column, pixel row) of the region to average; size: region width/height in pixels
def plot_panorama(band_pans, band_pans_clean, band_idx, measurement, x0, y0, size=10):

    #pick data arrays of required band
    data = np.asarray(band_pans[band_idx])
    data_clean = np.asarray(band_pans_clean[band_idx])

    #get median row profile by compressing all columns vertically;
    #apply a median filter to preserve actual features over row profile;
    #subtract smoothed profile to isolate stripes;
    #subtract isolated stripes from each row 
    row_median = np.nanmedian(data_clean, axis=0)
    row_off = row_median - median_filter(row_median, size=21, mode="nearest")
    data_seamless = data_clean - row_off[None, :]

    #apply a 3x3 median spatial filter to reduce std
    data_smooth_median = median_filter(data_seamless, size=3, mode="nearest")

    #average of the size x size region (rows y0:y0+size, columns x0:x0+size) in each version of the panorama
    region = (slice(y0, y0 + size), slice(x0, x0 + size))
    avg_data = np.nanmean(data[region])
    avg_clean = np.nanmean(data_clean[region])
    avg_seamless = np.nanmean(data_seamless[region])
    avg_smooth = np.nanmean(data_smooth_median[region])

    #label and title units for each measurement type
    labels = {
        'radiance': ('Radiance (W/m$^2$/sr)'),
        'btemp':    ('Brightness Temperature (C)'),
        'DN':       ('DN'),
    }
    cbar_label = labels.get(measurement, (None, ''))

    #plot the original panorama
    fig, ax = plt.subplots(4, 1, figsize=(15, 12), sharex=True, constrained_layout=True)

    im = ax[0].imshow(data, cmap='magma', origin='lower',
                       aspect='auto', interpolation='nearest',
                       vmin=np.nanpercentile(data, 2), vmax=np.nanpercentile(data, 98))

    fig.colorbar(im, ax=ax[0], label=cbar_label)

    ax[0].set_title(f'Band {band_idx + 1} Original {cbar_label} | {size}x{size} region mean = {avg_data:.3f}')
    ax[0].set_ylabel('Pixel Row')
    ax[0].set_xlabel('Pixel Column')


    #plot the slice denoised panorama
    im_clean = ax[1].imshow(data_clean, cmap='magma', origin='lower',
                            aspect='auto', interpolation='nearest',
                            vmin=np.nanpercentile(data_clean, 2), vmax=np.nanpercentile(data_clean, 98))

    fig.colorbar(im_clean, ax=ax[1], label=cbar_label)

    ax[1].set_title(f'Band {band_idx + 1} Cleaned {cbar_label} | {size}x{size} region mean = {avg_clean:.3f}')
    ax[1].set_ylabel('Pixel Row')
    ax[1].set_xlabel('Pixel Column')


    # Plot the fully destriped panorama
    im_seamless = ax[2].imshow(data_seamless, cmap='magma', origin='lower',
                               aspect='auto', interpolation='nearest',
                               vmin=np.nanpercentile(data_seamless, 2), vmax=np.nanpercentile(data_seamless, 98))

    fig.colorbar(im_seamless, ax=ax[2], label=cbar_label)

    ax[2].set_title(f'Band {band_idx + 1} Seamless {cbar_label} | {size}x{size} region mean = {avg_seamless:.3f}')
    ax[2].set_ylabel('Pixel Row')
    ax[2].set_xlabel('Pixel Column')


    # Plot the fully smoothed panorama
    im_smooth = ax[3].imshow(data_smooth_median, cmap='magma', origin='lower',
                             aspect='auto', interpolation='nearest',
                             vmin=np.nanpercentile(data_smooth_median, 2), vmax=np.nanpercentile(data_smooth_median, 98))

    fig.colorbar(im_smooth, ax=ax[3], label=cbar_label)

    ax[3].set_title(f'Band {band_idx + 1} Smoothed {cbar_label} | {size}x{size} region mean = {avg_smooth:.3f}')
    ax[3].set_ylabel('Pixel Row')
    ax[3].set_xlabel('Pixel Column')

        #outline the averaged region on every panel (pixel edges sit at ±0.5 around the pixel centres)
    for a in ax:
        a.add_patch(Rectangle((x0 - 0.5, y0 - 0.5), size, size,
                              fill=False, edgecolor='cyan', linewidth=1.5))

    plt.show()


"""# --- Analysis region (for checking the outlined region average; not part of the final pipeline) ---
    b4_start, b4_end = 1289, 1295
    bb_cols = [(b4_start - 157 - 173 - 160 + 33, b4_end - 157 - 173 - 160 + 33),
               (b4_start - 157 - 173 + 20,       b4_end - 157 - 173 + 20),
               (b4_start - 157 + 10,             b4_end - 157 + 10),
               (b4_start + 5,                    b4_end + 5)]
    y_min, y_max = 281, 286
    x_min, x_max = bb_cols[band_idx]

    # Plot the original data
        im_difference = ax[4].imshow(data - data_seamless, cmap='magma', origin='lower',
                                    aspect='auto', interpolation='nearest',
                                    vmin=np.nanpercentile(data - data_seamless, 2), vmax=np.nanpercentile(data - data_seamless, 98))
    
        if cbar_label is not None:
            fig.colorbar(im_difference, ax=ax[4], label=cbar_label)
    
        ax[4].set_title(f'Band {band_idx + 1} Difference {cbar_label}')
        ax[4].set_ylabel('Pixel Row')
        ax[4].set_xlabel('Pixel Column')
"""