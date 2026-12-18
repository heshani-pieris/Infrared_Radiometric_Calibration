#this function slices all image data arrays (cal and science images) into their respective bands

def slice_bands(cal_imgs, sci_imgs):

    # Define band boundaries in one place
    # Format: (start, end)
    BANDS = [(0, 77), (77, 240), (240, 403), (403, 480)]
    
    # inner function to slice and store images and metadata
    def get_slices(img_list):

        # Create a container for each band: 
        # results = [[], [], [], []]
        # Index:    0   1   2   3
        # Band:    B1  B2  B3  B4
        results = [[] for bounds in BANDS]
        
        for item in img_list:
            data = item[0]  # Data is always the first element
            metadata = item[1:] # The rest of the tuple (img_id, etc.)
            
            for idx, (start, end) in enumerate(BANDS):
                band_slice = data[:, start:end]
                #Reconstruct the tuple with the slice + original metadata
                #* unpacks the metadata
                results[idx].append((band_slice, *metadata))
        
        return tuple(results) #immutable sequence of four mutable lists

    return get_slices(cal_imgs), get_slices(sci_imgs)
