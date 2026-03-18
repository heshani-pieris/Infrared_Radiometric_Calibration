import matplotlib.pyplot as plt
import numpy as np

def plot_btemp(target_ids, final_btemp, band_idx):

    to_plot_btemp = [item for item in final_btemp[band_idx] if item[1] in target_ids]

    num_plots = len(to_plot_btemp)
    # We decrease the width and tighten the subplots
    fig, axes = plt.subplots(1, num_plots, figsize=(12, 8), sharey=True)

    if band_idx == 0:
        # Define your real band boundaries
        x_start, x_end = 422, 470

    for i, (btemp_data, img_id) in enumerate(to_plot_btemp):
        ax = axes[i]
        rows, cols = btemp_data.shape # (640, 48)
        
        # 1. Setup the X/Y coordinates to reflect the actual pixel indices
        X = np.linspace(x_start, x_end, cols + 1)
        Y = np.arange(rows + 1)
        
        # 2. Plot with pcolormesh
        mesh = ax.pcolormesh(X, Y, btemp_data, cmap='magma', shading='auto')
        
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
    fig.colorbar(mesh, cax=cbar_ax, label='Brightness Temperature (°C)')

    plt.show()