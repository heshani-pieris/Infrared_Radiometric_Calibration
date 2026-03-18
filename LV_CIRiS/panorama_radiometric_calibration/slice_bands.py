
def slice_bands(cal_imgs, sci_imgs):

    # Define band boundaries in one place
    # Format: (start, end)
    BANDS = [(422, 470), (251, 422), (77, 251), (0, 77)]
    
    # inner function to slice and store images and metadata
    def get_slices(img_list):

        # Create a container for each band: 
        # results = [[], [], [], []]
        # Index:    0   1   2   3
        # Band:    B4  B3  B2  B1
        results = [[] for bounds in BANDS]
        
        for item in img_list:
            data = item[0]  # Data is always the first element
            metadata = item[1:] # The rest of the tuple (img_id, etc.)
            
            for idx, (start, end) in enumerate(BANDS):
                band_slice = data[:, start:end]
                # Reconstruct the tuple with the slice + original metadata
                results[idx].append((band_slice, *metadata))
        
        return tuple(results)

    return get_slices(cal_imgs), get_slices(sci_imgs)


#results[0]	B4	[(slice_img1, ...), (slice_img2, ...)]
#results[1]	B3	[(slice_img1, ...), (slice_img2, ...)]
#results[2]	B2	[(slice_img1, ...), (slice_img2, ...)]
#results[3]	B1	[(slice_img1, ...), (slice_img2, ...)]