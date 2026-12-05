import copy
import unittest
from pathlib import Path

from experiments.cew_cal01.crossing_engine import SOURCE_SHA
from experiments.cew_cal01.multi_stroke_axis import (
    read_separated_strokes, assess_multistroke_projections,
    STROKE_WINDOWS,
)

ROOT = Path('/mnt/data/cew_work/primary')

class MultiStrokeAxisContract(unittest.TestCase):
    def test_reject_duplicated_windows(self):
        self.assertRaises(ValueError, read_separated_strokes, None, pillar='T01_P18', windows=[(2200,2700),(2200,2700)])

    def test_reject_mismatched_source(self):
        self.assertRaises(ValueError, assess_multistroke_projections, {}, {})

    def test_two_independent_arms_required(self):
        self.assertRaises(ValueError, read_separated_strokes, None, pillar='T01_P18', windows=[(2200,2700)])

    def test_router_holds_when_evidence_missing(self):
        from experiments.cew_cal01.workflow_router import route
        out=route({'stage':'INDEPENDENT_REMOTE_STROKE_DIRECTION'})
        self.assertEqual(out['status'],'EVIDENCE_REQUIRED')
        self.assertFalse(out['metric_calibration_authorized'])

    def test_stroke_windows_are_spatially_separated(self):
        for key, windows in STROKE_WINDOWS.items():
            self.assertGreaterEqual(len(windows), 3)
            self.assertTrue(all(b>a for a,b in windows))
            self.assertTrue(all(windows[i][1] <= windows[i+1][0] for i in range(len(windows)-1)))

@unittest.skipUnless((ROOT/'TAV-01S-primary-300dpi.png').exists(), 'frozen raster absent')
class MultiStrokeRasterTests(unittest.TestCase):
    def test_real_source_multistroke_is_not_tick_driven(self):
        import cv2
        im=cv2.imread(str(ROOT/'TAV-01S-primary-300dpi.png'),0)
        a=read_separated_strokes(im,pillar='T01_P18')
        b=read_separated_strokes(im,pillar='T01_P19')
        self.assertGreaterEqual(len(a['observations']),3)
        self.assertGreaterEqual(len(b['observations']),3)
        self.assertEqual(a['selection_basis'],'SOURCE_STROKE_NEAR_COLUMN_CENTER_NOT_DIMENSION_TICK')
        self.assertFalse(a['authority']['primary_anchor_authorized'])

    def test_replay_preserves_hold_and_rejects_bad_source(self):
        import cv2, json
        image=cv2.imread(str(ROOT/'TAV-01S-primary-300dpi.png'),0)
        witnesses={k:read_separated_strokes(image,pillar=k) for k in STROKE_WINDOWS}
        replay=json.loads((Path(__file__).resolve().parents[2]/'governance/cew-cal01/CEW_CROSS02_REPLAY_v1.json').read_text())
        result=assess_multistroke_projections(replay,witnesses)
        self.assertFalse(result['source_based_orientation_clearance'])
        self.assertFalse(result['metric_calibration_authorized'])
        self.assertGreater(witnesses['T01_P18']['tick_discrepancy_px'],10)
        damaged=copy.deepcopy(replay); damaged['source_pixel_sha256']['TAV-01S']='0'*64
        self.assertRaises(ValueError,assess_multistroke_projections,damaged,witnesses)

    def test_corrupted_raster_rejected(self):
        import cv2
        im=cv2.imread(str(ROOT/'TAV-01S-primary-300dpi.png'),0)
        im[50,50]^=255
        self.assertRaises(ValueError,read_separated_strokes,im,pillar='T01_P18')

if __name__=='__main__':unittest.main()