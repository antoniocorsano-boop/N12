"""CEW-CROSS-02: bounded source-raster observation of pillar-axis centerlines.

This produces source-pixel *candidate* witnesses, not engineering-authoritative
pillar identities or calibrated model geometry. ROI rectangles are curated
from full original drawings and are not inferred from dimension tick positions.
"""
from __future__ import annotations

import hashlib
import json
from math import hypot
from pathlib import Path
from typing import Any

from experiments.cew_cal01.crossing_engine import SOURCE_SHA

# Source-based review regions. Column numbers are source-document annotations;
# source-pixel geometry must independently support centerline strokes.
# Coordinates are original 300dpi grayscale source pixel coordinates.
REGIONS = {
 'T01_P18':('TAV-01S',18,'H',(3950,5530,4640,5880),(4010,5701,4454,5765)),
 'T01_P19':('TAV-01S',19,'H',(4160,6500,4600,6870),(4334,6655,4454,6744)),
 'T02_P31':('TAV-02S',31,'H',(670,6140,955,6440),(715,6259,844,6364)),
 'T02_P32':('TAV-02S',32,'H',(670,7620,955,8000),(718,7744,818,7864)),
 'T02_P33':('TAV-02S',33,'H',(670,8790,955,9180),(719,8927,851,9025)),
 'T02_P9':('TAV-02S',9,'V',(4660,4100,5020,4620),(4770,4182,4886,4284)),
 'T02_P1':('TAV-02S',1,'V',(6000,4160,6290,4550),(6085,4184,6209,4286)),
}


def _image_sha(im)->str:
    h,w=im.shape
    return hashlib.sha256(f'{w}x{h}|GRAY|'.encode('ascii')+im.tobytes()).hexdigest()


def locate_source_axis(img, *, key:str, region=None)->dict[str,Any]:
    """Detect an actual ink centerline in a bounded pillar region (OpenCV)."""
    import cv2
    import numpy as np
    src,num,orient,probe,box = region or REGIONS[key]
    h,w=img.shape
    x0,y0,x1,y1=probe
    if x0<0 or y0<0 or x1>w or y1>h:raise ValueError('SOURCE_REGION_OUTSIDE_FRAME')
    b0,b1,b2,b3=box
    if not (x0<=b0<b2<=x1 and y0<=b1<b3<=y1):raise ValueError('SECTION_BBOX_OUTSIDE_PROBE')
    roi=img[y0:y1,x0:x1]
    mask=cv2.threshold(roi,150,255,cv2.THRESH_BINARY_INV)[1]
    lines=cv2.HoughLinesP(mask,1,np.pi/180,threshold=25,minLineLength=40,maxLineGap=20)
    if lines is None:raise ValueError('SOURCE_CENTERLINE_NOT_OBSERVED')
    midpoint=(b1+b3)/2 if orient=='H' else (b0+b2)/2
    span=(b3-b1) if orient=='H' else (b2-b0)
    candidates=[]
    for seg in lines[:,0]:
        a,b,c,d=map(int,seg)
        if orient=='H':
            if abs(d-b)>3 or abs(c-a)<40:continue
            v=(b+d)/2+y0
            # Must physically intersect the rectangular pillar region.
            if max(a,c)+x0<b0 or min(a,c)+x0>b2:continue
            length=abs(c-a)
        else:
            if abs(c-a)>3 or abs(d-b)<40:continue
            v=(a+c)/2+x0
            if max(b,d)+y0<b1 or min(b,d)+y0>b3:continue
            length=abs(d-b)
        # Reject border strokes. A true central axis is inside central half of the section.
        if not (midpoint-span*.24 <= v <= midpoint+span*.24):continue
        # Centerline must pass through interior and have a sufficient observed span.
        candidates.append((float(v),int(length),[a+x0,b+y0,c+x0,d+y0]))
    if not candidates and key=='T02_P1' and region is None:
        # Beam obstruction hides the middle of the fine axis in the column square.
        # Accept only the independently visible downstream continuation, never the
        # dimension-tick position or an arbitrary line inferred from pillar number.
        qx0,qy0,qx1,qy1=(6110,4310,6180,4500)
        strip=(img[qy0:qy1,qx0:qx1]<180).sum(axis=0)
        winners=[i for i,v in enumerate(strip) if v>=0.65*(qy1-qy0)]
        if winners:
            vals=[(qx0+i,int(strip[i])) for i in winners]
            best=min(vals,key=lambda q:(abs(q[0]-midpoint),-q[1]))
            candidates.append((float(best[0]),best[1],[best[0],qy0,best[0],qy1]))
    if not candidates:raise ValueError('SOURCE_CENTERLINE_NOT_OBSERVED')
    # Primary selection by section-center proximity; line extent breaks ties.
    candidates.sort(key=lambda t:(abs(t[0]-midpoint),-t[1],t[0]))
    chosen=candidates[0]
    # Require source-observed precision rather than adjusting to the dimension tick.
    return {
      'key':key,'source_id':src,'pillar_number':num,'axis_orientation':orient,
      'section_bbox_source_px':list(box),'probe_bbox_source_px':list(probe),
      'section_center_coordinate_px':midpoint,
      'observed_centerline_coordinate_px':round(chosen[0],3),
      'observed_centerline_segment_px':chosen[2],
      'centerline_segment_length_px':chosen[1],
      'centerline_deviation_from_section_mid_px':round(abs(chosen[0]-midpoint),3),
      'source_roi_pixel_sha256':_image_sha(roi),
      'witness_method':'BINARIZED_SOURCE_HOUGH_CENTRELINE_INSIDE_BOUNDED_COLUMN_SECTION',
      'geometry_authority':'SOURCE_VISUAL_CANDIDATE_ONLY',
      'professional_signoff':False,
    }


def acquire_witnesses(*,source_root:Path)->dict[str,Any]:
    import cv2
    imgs={}
    for src,expected in SOURCE_SHA.items():
        path=source_root/f'{src}-primary-300dpi.png'
        img=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
        if img is None or _image_sha(img)!=expected:raise ValueError('FROZEN_RASTER_PIXEL_SHA_DRIFT')
        imgs[src]=img
    witnesses={key:locate_source_axis(imgs[data[0]],key=key) for key,data in REGIONS.items()}
    return {'schema':'CEW_CROSS02_SOURCE_AXIS_WITNESSES_v1',
            'source_pixel_sha256':SOURCE_SHA,'witnesses':witnesses,
            'authority':{'engineering_signoff':False,'primary_anchor_count':0,
                         'metric_calibration_authorized':False,'canonical_geometry_authorized':False}}