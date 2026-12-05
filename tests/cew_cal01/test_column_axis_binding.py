import copy
import unittest
from experiments.cew_cal01.column_axis_binding import bind_source_column_axes


def example():
    replay = {
        "reviewed_relations": [
            {"review_id":"SG-T02-02","source":"TAV-02S","property":"STRUCTURAL_GRID_LINEAR_DIMENSION","reviewed_value_m":6.25,"binding":{"binding_status":"SOURCE_TICK_PAIR_OBSERVED","endpoint_coords_px":[[486,6308],[486,7806]]}},
            {"review_id":"SG-T02-01","source":"TAV-02S","property":"STRUCTURAL_GRID_LINEAR_DIMENSION","reviewed_value_m":4.95,"binding":{"binding_status":"SOURCE_TICK_PAIR_OBSERVED","endpoint_coords_px":[[486,7806],[486,8976]]}},
            {"review_id":"SG-T02-05","source":"TAV-02S","property":"STRUCTURAL_GRID_LINEAR_DIMENSION","reviewed_value_m":5.60,"binding":{"binding_status":"SOURCE_TICK_PAIR_OBSERVED","endpoint_coords_px":[[4828,3946],[6150,3946]]}},
            {"review_id":"SG-T01-01","source":"TAV-01S","property":"STRUCTURAL_GRID_LINEAR_DIMENSION","reviewed_value_m":4.05,"binding":{"binding_status":"SOURCE_TICK_PAIR_OBSERVED","endpoint_coords_px":[[1024,5726],[1024,6686]]}},
            {"review_id":"SG-T01-02","source":"TAV-01S","property":"STRUCTURAL_GRID_LINEAR_DIMENSION","reviewed_value_m":2.00,"binding":{"binding_status":"SOURCE_TICK_PAIR_OBSERVED","endpoint_coords_px":[[6346,11837],[6875,11837]]}},
            {"review_id":"SG-T02-03","source":"TAV-02S","property":"BALCONY_PROJECTION_LENGTH","reviewed_value":"1.5","status":"SOURCE_ENDPOINT_PENDING_NON_GRID"},
            {"review_id":"SG-T02-04","source":"TAV-02S","property":"BEAM_CROSS_SECTION_HEIGHT","reviewed_value":"70","status":"EXCLUDED_SECTION"}
        ],
        "source_pixel_digests":{"TAV-01S":"a"*64,"TAV-02S":"b"*64},
        "authority":{"primary_anchor_count":0}
    }
    semantic={"confirmed_relations": [
       {"review_id":x["review_id"],"source_id":x["source"],"documented_value_m":x["reviewed_value_m"],"source_tick_pair_px":copy.deepcopy(x["binding"]["endpoint_coords_px"])}
       for x in replay["reviewed_relations"][:5]],
       "excluded_relations":[{"review_id":"SG-T02-03"},{"review_id":"SG-T02-04"}],
       "limits":{"primary_anchor_count":0,"metric_calibration_authorized":False}}
    visual={
      "SG-T02-02":{"axis_numbers":[31,32],"evidence_crop":"TAV-02S_chain_31_32_33.png"},
      "SG-T02-01":{"axis_numbers":[32,33],"evidence_crop":"TAV-02S_chain_31_32_33.png"},
      "SG-T02-05":{"axis_numbers":[9,1],"evidence_crop":"TAV-02S_horizontal_560.png"},
      "SG-T01-01":{"axis_numbers":[18,19],"evidence_crop":"TAV-01S_interaxis_405_longstrip_2.png"},
      "SG-T01-02":{"axis_numbers":[8,None],"evidence_crop":"TAV-01S_horizontal_200.png"}
    }
    return replay,semantic,visual


class SourceAxisBindingTests(unittest.TestCase):
    def test_tav02_verified_column_pairs_and_chain_closure(self):
        result=bind_source_column_axes(*example())
        found={r['review_id']:r for r in result['relations']}
        self.assertEqual(found['SG-T02-02']['axis_numbers'],[31,32])
        self.assertEqual(found['SG-T02-01']['axis_numbers'],[32,33])
        self.assertEqual(found['SG-T02-05']['axis_numbers'],[9,1])
        self.assertEqual(result['chain']['ordered_column_numbers'],[31,32,33])
        self.assertEqual(result['chain']['documented_total_length_m'],11.20)
        self.assertEqual(result['chain']['source_total_span_px'],2668)
        self.assertEqual(result['chain']['chain_status'],'SOURCE_VISUAL_COLUMN_LABELS_AND_TICKS_MATCH')

    def test_tav01_resolves_405_but_200_remains_partial(self):
        result=bind_source_column_axes(*example())
        found={r['review_id']:r for r in result['relations']}
        self.assertEqual(found['SG-T01-01']['axis_numbers'],[18,19])
        self.assertEqual(found['SG-T01-02']['axis_numbers'],[8,None])
        self.assertEqual(result['verified_pair_count'],4)
        self.assertEqual(result['partially_identified_count'],1)
        self.assertEqual(result['unidentified_count'],0)

    def test_conflicting_shared_column_id_fails_closed(self):
        replay,semantic,visual=example()
        visual['SG-T02-01']['axis_numbers']=[34,33]
        with self.assertRaisesRegex(ValueError,'SHARED_TICK_COLUMN_CONFLICT'):
            bind_source_column_axes(replay,semantic,visual)

    def test_tick_drift_fails_closed(self):
        replay,semantic,visual=example()
        semantic['confirmed_relations'][0]['source_tick_pair_px'][0][1]=6309
        with self.assertRaisesRegex(ValueError,'SOURCE_TICK_DRIFT'):
            bind_source_column_axes(replay,semantic,visual)

    def test_other_measure_types_not_promoted(self):
        result=bind_source_column_axes(*example())
        self.assertEqual({x['review_id'] for x in result['excluded']},{'SG-T02-03','SG-T02-04'})
        self.assertTrue(all(x['calibration_authorized'] is False for x in result['relations']))
        self.assertEqual(result['authority']['primary_anchor_count'],0)
        self.assertFalse(result['authority']['canonical_geometry_authorized'])
        self.assertFalse(result['authority']['cross_sheet_equivalence_authorized'])

    def test_undocumented_visual_pair_rejected(self):
        replay,semantic,visual=example()
        visual['SG-T02-03']={'axis_numbers':[2,3], 'evidence_crop':'anything.png'}
        with self.assertRaisesRegex(ValueError,'UNEXPECTED_VISUAL_ID'):
            bind_source_column_axes(replay,semantic,visual)

    def test_governed_source_replay_matches_consolidated_mapping(self):
        import json
        from pathlib import Path
        root=Path(__file__).resolve().parents[2]
        gov=root/'governance/cew-cal01'
        replay=json.loads((gov/'CEW_CAL01_STRUCTURAL_ENDPOINT_SOURCE_REPLAY_v1.json').read_text(encoding='utf-8'))
        semantic=json.loads((gov/'CEW_CAL01_COLUMN_INTERAXIS_HUMAN_CONFIRMATION_v1.json').read_text(encoding='utf-8'))
        witness=json.loads((gov/'CEW_CAL01_COLUMN_AXIS_VISUAL_WITNESSES_v1.json').read_text(encoding='utf-8'))
        expected=json.loads((gov/'CEW_CAL01_COLUMN_AXIS_SOURCE_BINDING_v1.json').read_text(encoding='utf-8'))
        self.assertEqual(replay['source_pixel_digests'],witness['source_pixel_sha256'])
        actual=bind_source_column_axes(replay,semantic,witness['visual_axis_records'])
        for field in ('relations','chain','verified_pair_count','partially_identified_count','unidentified_count','excluded'):
            self.assertEqual(actual[field],expected[field])
        self.assertEqual(expected['evidence_witness_path'],'governance/cew-cal01/CEW_CAL01_COLUMN_AXIS_VISUAL_WITNESSES_v1.json')
        self.assertFalse(expected['authority']['canonical_write_authorized'])


if __name__=='__main__':
    unittest.main()