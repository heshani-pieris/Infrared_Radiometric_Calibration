import matplotlib.pyplot as plt
import numpy as np

def plot_radiance(target_ids, final_radiance, band_idx):

    to_plot_rad = [item for item in final_radiance[band_idx] if item[1] in target_ids]

    num_plots = len(to_plot_rad)
    # We decrease the width and tighten the subplots
    fig, axes = plt.subplots(1, num_plots, figsize=(12, 8), sharey=True)

    if band_idx == 0:
        # Define your real band boundaries
        x_start, x_end = 403, 480

    elif band_idx == 1:
        x_start, x_end = 240, 403

    elif band_idx == 2:
        x_start, x_end = 77, 240

    elif band_idx == 3:
        x_start, x_end = 0, 77

    for i, (rad_data, img_id) in enumerate(to_plot_rad):
        ax = axes[i]
        rows, cols = rad_data.shape # (640, 48)
        
        # 1. Setup the X/Y coordinates to reflect the actual pixel indices
        X = np.linspace(x_start, x_end, cols + 1)
        Y = np.arange(rows + 1)
        
        # 2. Plot with pcolormesh
        mesh = ax.pcolormesh(X, Y, rad_data, cmap='magma', shading='auto')
        
        ax.set_title(f"ID: {img_id}")
        ax.set_aspect('equal')
        
        # 3. Labeling
        ax.set_xticks([x_start, x_end]) # Explicit ticks to avoid clutter
        if i > 0:
            ax.tick_params(labelleft=False)

    # 4. Move subplots closer together (wspace)
    # Setting this to a very small number pulls them tight
    plt.subplots_adjust(wspace=0.05, right=0.85) 

    # 5. Position the colorbar at the far right
    # cax defines a specific area for the colorbar: [left, bottom, width, height]
    cbar_ax = fig.add_axes([0.88, 0.15, 0.02, 0.7]) 
    fig.colorbar(mesh, cax=cbar_ax, label='Radiance (W/m$^2$/sr)')

    plt.show()

    #for rad_data, img_id in to_plot_rad:
        #print(img_id, np.nanmax(rad_data), np.nanmean(rad_data))