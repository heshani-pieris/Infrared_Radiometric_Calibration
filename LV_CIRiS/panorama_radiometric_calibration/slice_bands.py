#this function slices all image data arrays (cal and science images) into their respective bands

from lv_ciris_config import BANDS

def slice_bands(cal_imgs, sci_imgs):

    """
    Split each image into its four bands by detector column (see BANDS).

    cal_imgs, sci_imgs : lists of tuples whose first element is the image
                         (rows x columns, filters running vertically)

    Returns (cal_bands, sci_bands), each a tuple of four lists (bands 1-4)
    of tuples with the image replaced by its band slice and all other
    elements unchanged. Slices are views of the original arrays.
    """
    
    # inner function to slice and store images and metadata
    def get_slices(img_list):

        # Create a container for each band: 
        # results = [[], [], [], []]
        # Index:    0   1   2   3
        # Band:    B1  B2  B3  B4
        results = [[] for _ in BANDS]
        
        for item in img_list:
            data = item[0]  # Data is always the first element
            metadata = item[1:] # The rest of the tuple (img_id, etc.)
            
            for idx, (start, end) in enumerate(BANDS):
                band_slice = data[:, start:end]
                
                results[idx].append((band_slice, *metadata))
        
        return tuple(results) 

    return get_slices(cal_imgs), get_slices(sci_imgs)
