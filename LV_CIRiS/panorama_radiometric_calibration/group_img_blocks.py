#this function will be useful if the panorama sequence has multiple images of the same scene 
#this function will then group the images into blocks and average them together to reduce noise

#for the lunar panoramas, there should only be one image per scene so this scene should not be included 
#in the final pipeline

#this only works for the calibration type images because an example sequence looks like: 8 UCS, 8 HCS, 8 science, 8 science, 
#8 science, 8 science, 8 UCS, 8 HCS, where calibration blocks of the same source are separated by more than one
#image ID

#it would not work for the science images unless they were separated by VIC images

#this will NOT WORK if the sequence is UCS, SCI, SCI, SCI, SCI, UCS, [FOC], UCS,..., because the UCS blocks 
#before and after the FOC will have consecutive image IDs and will be grouped together into one block

def group_img_blocks(frames, max_gap=1):

    #If frames has anything in it, put down the first frame to start the first block 
    #If frames is empty, blocks is just an empty list
    blocks = [[frames[0]]] if frames else []

    #line up two lists so that one starts with the first frame and the other starts with the second frame
    #and pick the top frames from each list simultaneously
    for prev, cur in zip(frames, frames[1:]):

        #[2] is the index of the frame ID in the tuple (DN, cal_src, img_id, t1, t2)
        #if the image ID jumps by more than one, then a new block is started with the current frame
        if cur[2] - prev[2] > max_gap:
            blocks.append([cur])      

        #else the current frame is added to the last block
        else:
            blocks[-1].append(cur)    
            
    return blocks

