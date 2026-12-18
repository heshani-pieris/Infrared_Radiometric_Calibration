#this function performs an interpolation between the leading and trailing UCS images of each FOC block
#so that each science image between them gets a corresponding offset image
#this function performs an interpolation between the leading and trailing UCS blocks of each science (FOC) block
#so that each science image between them gets a corresponding offset image.
#UCS frames are assigned to science blocks by position rather than by image-ID gaps:
#a UCS run shared by two science blocks (e.g. 16 UCS = 8 trailing + 8 leading) is split between them.
#Works with raw science images or averaged ones (fractional image IDs, e.g. 16.5).

import math
import bisect
import numpy as np
from matplotlib import pyplot as plt


def _sci_blocks(sci_ids, ucs_ids):
    #group science IDs into FOC blocks: a new block starts whenever a UCS frame lies between
    #two consecutive science IDs. Works for raw or averaged (fractional) IDs.
    ucs_ids = sorted(ucs_ids)
    blocks = []
    for fid in sorted(sci_ids):
        if blocks:
            j = bisect.bisect_right(ucs_ids, blocks[-1][-1])
            if not (j < len(ucs_ids) and ucs_ids[j] < fid):
                blocks[-1].append(fid)
                continue
        blocks.append([fid])
    return blocks


def _block_mean(blk):
    #average DN, frame ID, t1, t2 (indices 0, 2, 3, 4) over a block of calibration tuples
    n = len(blk)
    return tuple(sum(c[k] for c in blk) / n for k in (0, 2, 3, 4))


def offset_interpolation(cal_imgs, sci_imgs, n_ucs=None, plot=True, band=0):
    #n_ucs: number of UCS frames per leading/trailing block (e.g. 8).
    #       None = split each shared UCS run in half and use all UCS before the first / after the last science block.
    #plot=True draws a validation plot for one band (band index 0-3)

    cal_img_offsets = [[] for _ in range(4)]

    #what the plot needs for the chosen band, one entry per science block
    records = []

    for i in range(4):

        #pick through each band separately
        channel_data = cal_imgs[i]

        #separate calibration types, sorted by frame ID
        ucs_imgs = sorted([c for c in channel_data if c[1] == 1], key=lambda c: c[2])
        hcs_imgs = sorted([c for c in channel_data if c[1] == 2], key=lambda c: c[2])

        #dictionary of all calibration images keyed by image ID
        offset_dict = {c[2]: c for c in ucs_imgs + hcs_imgs}

        #group science images into FOC blocks (img_id is index 1 of each science tuple)
        sci_blocks = _sci_blocks((sci[1] for sci in sci_imgs[i]), [c[2] for c in ucs_imgs])
        n_blk = len(sci_blocks)

        for k, blk in enumerate(sci_blocks):

            start, end = blk[0], blk[-1]
            prev_end = sci_blocks[k - 1][-1] if k > 0 else -math.inf
            next_start = sci_blocks[k + 1][0] if k < n_blk - 1 else math.inf

            #all UCS frames between the neighbouring science blocks
            before = [c for c in ucs_imgs if prev_end < c[2] < start]
            after = [c for c in ucs_imgs if end < c[2] < next_start]

            if n_ucs is not None:
                lead_blk, trail_blk = before[-n_ucs:], after[:n_ucs]
            else:
                lead_blk = before if k == 0 else before[len(before) // 2:]
                trail_blk = after if k == n_blk - 1 else after[:len(after) // 2]
                for name, run, shared in (("before", before, k > 0), ("after", after, k < n_blk - 1)):
                    if shared and len(run) % 2:
                        print(f"Channel {i}, sci block {k}: odd UCS run {name} ({len(run)} frames); split is uneven")

            if not lead_blk or not trail_blk:
                print(f"Channel {i}, sci block {k} (IDs {start}-{end}): missing leading or trailing UCS; skipped")
                continue

            lead_dn, lead_id, lead_t1, lead_t2 = _block_mean(lead_blk)
            trail_dn, trail_id, trail_t1, trail_t2 = _block_mean(trail_blk)

            print(f"Channel {i}, sci block {k}: IDs {start}-{end} ({len(blk)} imgs) | "
                  f"lead UCS {lead_blk[0][2]}-{lead_blk[-1][2]} ({len(lead_blk)}) | "
                  f"trail UCS {trail_blk[0][2]}-{trail_blk[-1][2]} ({len(trail_blk)})")

            span = trail_id - lead_id

            sci_dn_med, sci_T = [], []

            for fid in blk:

                #fractional distance of the science image between the leading and trailing UCS block centres
                w = (fid - lead_id) / span

                #linearly interpolate the offset DN and the two temperatures
                offset_dn = lead_dn + w * (trail_dn - lead_dn)
                t1 = lead_t1 + w * (trail_t1 - lead_t1)
                t2 = lead_t2 + w * (trail_t2 - lead_t2)

                #store the interpolated offset under the exact science image ID (no int(): averaged IDs can be fractional)
                offset_dict[fid] = (offset_dn, 1, fid, t1, t2)

                if i == band:
                    sci_dn_med.append(np.median(offset_dn))
                    sci_T.append((t1 + t2) / 2)

            if i == band:
                records.append(dict(
                    sci=blk, lead=[c[2] for c in lead_blk], trail=[c[2] for c in trail_blk],
                    lead_id=lead_id, trail_id=trail_id,
                    lead_dn=np.median(lead_dn), trail_dn=np.median(trail_dn),
                    lead_T=(lead_t1 + lead_t2) / 2, trail_T=(trail_t1 + trail_t2) / 2,
                    sci_dn=sci_dn_med, sci_T=sci_T))

        #final packaging sorted by frame ID
        cal_img_offsets[i] = [offset_dict[k] for k in sorted(offset_dict)]

        if plot and i == band:
            _plot_offset_interpolation(ucs_imgs, hcs_imgs, records, band)

    return tuple(cal_img_offsets)


def _plot_offset_interpolation(ucs_imgs, hcs_imgs, records, band):

    print({key: (type(v).__name__, np.shape(v)) for key, v in records[0].items()})
    print("UCS temps:", [(c[3], c[4]) for c in ucs_imgs[:3]])
    
    fig, (ax0, ax1, ax2) = plt.subplots(3, 1, figsize=(20, 10), sharex=True,
                                        gridspec_kw={"height_ratios": [1, 1.3, 1]})
    colors = plt.cm.tab10.colors

    ucs_ids = [c[2] for c in ucs_imgs]
    hcs_ids = [c[2] for c in hcs_imgs]

    #panel 1: which UCS frames each science block used
    ax0.scatter(ucs_ids, [1] * len(ucs_ids), s=5, color="0.75")            #unused UCS stay grey
    ax0.scatter(hcs_ids, [2] * len(hcs_ids), s=5, color="0.75")
    for k, r in enumerate(records):
        col = colors[k % 10]
        ax0.scatter(r["sci"], [0] * len(r["sci"]), s=10, color=col)
        ax0.scatter(r["lead"], [1] * len(r["lead"]), s=18, marker=">", color=col)    #leading: points toward its science block
        ax0.scatter(r["trail"], [1] * len(r["trail"]), s=18, marker="<", color=col)  #trailing: points back toward it
        ax0.plot([r["lead_id"], r["trail_id"]], [0.5, 0.5], color=col, lw=3)        #interpolation span (block centres)
    ax0.set_yticks([0, 0.5, 1, 2])
    ax0.set_yticklabels(["SCI", "interp. span", "UCS", "HCS"])
    ax0.set_ylim(-0.5, 2.5)

    #panel 2: offset DN (median over the band's pixels)
    ax1.scatter(ucs_ids, [np.median(c[0]) for c in ucs_imgs], s=6, color="0.75", label="raw UCS frames")
    for k, r in enumerate(records):
        col = colors[k % 10]
        
"""
from group_img_blocks import group_img_blocks

def offset_interpolation(cal_imgs, sci_imgs):

    cal_img_offsets = [[] for _ in range(4)]

    for i in range(4):

        #pick through each band separately
        channel_data = cal_imgs[i]

        #Separate calibration types, sorted by frame ID to guarantee block order
        ucs_imgs = sorted([cal for cal in channel_data if cal[1] == 1], key=lambda c: c[2])
        hcs_imgs = sorted([cal for cal in channel_data if cal[1] == 2], key=lambda c: c[2])

        #sort image IDs of the science images in this channel (img_id is index 1 of each tuple)
        sci_ids = sorted(sci[1] for sci in sci_imgs[i])

        #create a dictionary based on image ID of both ucs and hcs calibration images
        offset_dict = {cal[2]: cal for cal in ucs_imgs + hcs_imgs}

        #if there are multiple UCS images per scene these get seperated into blocks to be averaged later
        ucs_blocks = group_img_blocks(ucs_imgs)

        if len(ucs_blocks) % 2:
            print(f"Channel {i}: odd number of UCS blocks ({len(ucs_blocks)}); last block unpaired")
        print(f"Channel {i}: UCS block sizes = {[len(b) for b in ucs_blocks]}")

        #loop through the UCS image blocks and assign pairs as each FOC block has a leading and trailing UCS image
        for b_idx in range(0, len(ucs_blocks) - 1, 2):

            lead_blk = ucs_blocks[b_idx]        # leading UCS block
            trail_blk = ucs_blocks[b_idx + 1]   # trailing UCS block

            #Average the leading and trailing blocks in terms of DN, frame ID, t1, t2 (indices 0, 2, 3, 4)
            lead_dn, lead_id, lead_t1, lead_t2 = (sum(c[k] for c in lead_blk) / len(lead_blk) for k in (0, 2, 3, 4))
            trail_dn, trail_id, trail_t1, trail_t2 = (sum(c[k] for c in trail_blk) / len(trail_blk) for k in (0, 2, 3, 4))

            #pick out the science images that actually exist between these two UCS frames
            science_ids = [fid for fid in sci_ids if lead_id < fid < trail_id]
            print(f"Channel {i}: UCS block pair {b_idx // 2} (lead ID {lead_id}, trail ID {trail_id}) has {science_ids} science images between them")
            
            span = trail_id - lead_id

            for fid in science_ids:
                
                #get the fractional distance of the science image between the leading UCS image and the trailing UCS
                w = (fid - lead_id) / span

                #using the fractional distance, linearly interpolate the offset DN and the two temperature values
                offset_dn = lead_dn + w * (trail_dn - lead_dn)
                t1 = lead_t1 + w * (trail_t1 - lead_t1)
                t2 = lead_t2 + w * (trail_t2 - lead_t2)

                #enter each new science image offset into the dictionary with the science image ID as the key
                offset_dict[int(fid)] = (offset_dn, 1, int(fid), t1, t2)

        #Final packaging sorted by frame ID
        sorted_ids = sorted(offset_dict.keys())
        cal_img_offsets[i] = [offset_dict[k] for k in sorted_ids]

    return tuple(cal_img_offsets)
"""




