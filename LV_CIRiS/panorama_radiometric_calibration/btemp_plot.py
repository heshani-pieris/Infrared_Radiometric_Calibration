import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.axes_grid1 import make_axes_locatable

def plot_btemp(target_ids, final_btemp, band_idx):
    # Filter the data
    to_plot_btemp = [item for item in final_btemp[band_idx] if item[1] in target_ids]
    num_plots = len(to_plot_btemp)

    # Create the figure
    fig, axes = plt.subplots(1, num_plots, figsize=(15, 8), sharey=True)
    
    # Handle the case where there is only 1 plot (axes is not a list)
    if num_plots == 1:
        axes = [axes]

    # Set band boundaries
    band_bounds = {0: (403, 480), 1: (240, 403), 2: (77, 240), 3: (0, 77)}
    x_start, x_end = band_bounds[band_idx]

    for i, (btemp_data, img_id) in enumerate(to_plot_btemp):
        ax = axes[i]
        rows, cols = btemp_data.shape
        
        X = np.linspace(x_start, x_end, cols + 1)
        Y = np.arange(rows + 1)
        
        # Plot the data
        mesh = ax.pcolormesh(X, Y, btemp_data, cmap='magma', shading='auto')
        
        ax.set_title(f"ID: {img_id}")
        ax.set_aspect('equal')
        ax.set_xticks([x_start, x_end])
        
        # --- ADD INDIVIDUAL COLORBAR ---
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="10%", pad=0.1)
        fig.colorbar(mesh, cax=cax, label='°C')
        # -------------------------------

        if i > 0:
            ax.tick_params(labelleft=False)

    plt.tight_layout()
    plt.show()
