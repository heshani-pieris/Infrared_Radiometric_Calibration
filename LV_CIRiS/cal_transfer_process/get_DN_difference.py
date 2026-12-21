#sorts the external and onboard source DN images in image array to calculate the DN difference between external and onboard sources
#the onboard sources before and after LEIF are averaged to avoid choosing one over the other
#1CS and 2CS can be asssigned HCS or UCS as necessary depending on the TVAC test being analyzed
#arguments:
#- image_array: the return of open_FITS_cube.py
#- edge1 and edge2: the left and right edges of the filter region to be analyzed
#- TVAC: the TVAC test being analyzed, which determines the assignment of 1CS and 2CS to HCS and UCS
#returns:
#- diff1_DN_1CS: the DN difference between the onboard source and the external source at temp T1 for 1CS
#- diff2_DN_1CS: the DN difference between the onboard source and the external source at temp T2 for 1CS
#- diff1_DN_2CS: the DN difference between the onboard source and the external source at temp T1 for 2CS
#- diff2_DN_2CS: the DN difference between the onboard source and the external source at temp T2 for 2CS

#%%
def get_DN_difference(image_array, edge1, edge2, TVAC):

    if TVAC == 'hot' or TVAC == 'cold' or TVAC == 'ambient':
        #assign corresponding band 4 image array for the two onboard sources and external NIST-traceable source

        lab1_DN_1CS = image_array[2][:, edge1:edge2] #science image DN for HCS at temp T1

        onb1_DN_1CSa = image_array[1][:, edge1:edge2] #HCS image DN at temp T1 taken immediately before the science image
        onb1_DN_1CSb = image_array[4][:, edge1:edge2] #HCS image DN at temp T1 taken immediately after the science image
        onb1_DN_1CS = (onb1_DN_1CSa + onb1_DN_1CSb) / 2 #average of the two HCS images taken at temp T1

        lab2_DN_1CS = image_array[12][:, edge1:edge2] #science image DN for HCS after temp change to T2 

        onb2_DN_1CSa = image_array[11][:, edge1:edge2] #HCS image DN at temp T2 taken immediately before the science image
        onb2_DN_1CSb = image_array[14][:, edge1:edge2] #HCS image DN at temp T2 taken immediately after the science image
        onb2_DN_1CS = (onb2_DN_1CSa + onb2_DN_1CSb) / 2 #average of the two HCS images taken at temp T2

        lab1_DN_2CS = image_array[7][:, edge1:edge2] #science image DN for UCS at temp T1

        onb1_DN_2CSa = image_array[6][:, edge1:edge2] #UCS image DN at temp T1 taken immediately before the science image
        onb1_DN_2CSb = image_array[9][:, edge1:edge2] #UCS image DN at temp T1 taken immediately after the science image
        onb1_DN_2CS = (onb1_DN_2CSa + onb1_DN_2CSb) / 2 #average of the two UCS images taken at temp T1

        lab2_DN_2CS = image_array[17][:, edge1:edge2] #science image DN for UCS after temp change to T2

        onb2_DN_2CSa = image_array[16][:, edge1:edge2] #UCS image DN at temp T2 taken immediately before the science image
        onb2_DN_2CSb = image_array[19][:, edge1:edge2] #UCS image DN at temp T2 taken immediately after the science image
        onb2_DN_2CS = (onb2_DN_2CSa + onb2_DN_2CSb) / 2 #average of the two UCS images taken at temp T2

        #define x1 = x1a - x1b and x2 = x2a - x2b according to David's presentation:
        #x1a = first onboard image's DN
        #x1b = first external image's DN
        #x2a = second onboard image's DN 
        #x2b = second external image's DN 

        diff1_DN_1CS = (onb1_DN_1CS) - (lab1_DN_1CS) #HCS DN - LEIF DN at temp T1
        diff2_DN_1CS = (onb2_DN_1CS) - (lab2_DN_1CS) #HCS DN - LEIF DN at temp T2

        diff1_DN_2CS = (onb1_DN_2CS) - (lab1_DN_2CS) #UCS DN - LEIF DN at temp T1
        diff2_DN_2CS = (onb2_DN_2CS) - (lab2_DN_2CS) #UCS DN - LEIF DN at temp T2

        return diff1_DN_1CS, diff2_DN_1CS, diff1_DN_2CS, diff2_DN_2CS
    
    else:

        lab1_DN_1CS = image_array[2][:, edge1:edge2] #science image DN for HCS at temp T1

        onb1_DN_1CSa = image_array[1][:, edge1:edge2] #HCS image DN at temp T1 taken immediately before the science image
        onb1_DN_1CSb = image_array[4][:, edge1:edge2] #HCS image DN at temp T1 taken immediately after the science image
        onb1_DN_1CS = (onb1_DN_1CSa + onb1_DN_1CSb) / 2 #average of the two HCS images taken at temp T1

        lab2_DN_1CS = image_array[7][:, edge1:edge2] #science image DN for HCS after temp change to T2 

        onb2_DN_1CSa = image_array[6][:, edge1:edge2] #HCS image DN at temp T2 taken immediately before the science image
        onb2_DN_1CSb = image_array[9][:, edge1:edge2] #HCS image DN at temp T2 taken immediately after the science image
        onb2_DN_1CS = (onb2_DN_1CSa + onb2_DN_1CSb) / 2 #average of the two HCS images taken at temp T2

        diff1_DN_1CS = (onb1_DN_1CS) - (lab1_DN_1CS) #HCS DN - LEIF DN at temp T1
        diff2_DN_1CS = (onb2_DN_1CS) - (lab2_DN_1CS) #HCS DN - LEIF DN at temp T2

        return diff1_DN_1CS, diff2_DN_1CS
# %%
