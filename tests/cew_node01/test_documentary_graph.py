import copy
import json
import unittest
from pathlib import Path
from experiments.cew_node01.documentary_graph import assemble_documentary_graph

FIXTURE=Path(__file__).parents[2]/'governance'/'cew-node01'/'CEW_NODE01_SOURCE_RECONCILIATION_v1.json'

class DocumentaryGraphTests(unittest.TestCase):
    def setUp(self):
        self.source=json.loads(FIXTURE.read_text())
    def test_graph_node_and_edge_count(self):
        v=assemble_documentary_graph(self.source)
        self.assertEqual(len(v['nodes']),9)
        self.assertEqual(len(v['edges']),5)
        self.assertEqual(len(v['connected_components']),4)
    def test_pillar32_has_two_real_edges(self):
        v=assemble_documentary_graph(self.source)
        self.assertEqual(v['featured_candidate']['adjacent_relation_ids'],['SG-T02-01','SG-T02-02'])
        self.assertEqual(v['featured_candidate']['node_xyz_status'],'ND')
        self.assertIsNone(v['featured_candidate']['z_m'])
    def test_no_fabricated_coordinates(self):
        v=assemble_documentary_graph(self.source)
        self.assertTrue(all(n['x_m'] is None and n['y_m'] is None and n['z_m'] is None for n in v['nodes']))
        self.assertEqual(v['gates']['xyz_nodes_qualified'],0)
        self.assertFalse(v['authority']['canonical_write_authorized'])
    def test_determinism(self):
        self.assertEqual(assemble_documentary_graph(self.source),assemble_documentary_graph(copy.deepcopy(self.source)))
    def test_duplicate_edge_rejected(self):
        self.source['interaxes'][1]['review_id']=self.source['interaxes'][0]['review_id']
        with self.assertRaisesRegex(ValueError,'RELATION_ID_DRIFT'): assemble_documentary_graph(self.source)
    def test_fabricated_pillar_rejected(self):
        self.source['interaxes'][0]['column_axis_numbers_in_tick_order']=[31,99]
        with self.assertRaisesRegex(ValueError,'NETWORK_RELATION_CONFLICT'): assemble_documentary_graph(self.source)
    def test_reject_auto_anchor(self):
        self.source['interaxes'][0]['primary_anchor_authorized']=True
        with self.assertRaisesRegex(ValueError,'RELATION_AUTHORITY_DRIFT'): assemble_documentary_graph(self.source)
    def test_reject_auto_cross_sheet(self):
        self.source['cross_sheet_equivalence_authorized']=True
        with self.assertRaisesRegex(ValueError,'CROSS_SHEET_PROMOTION_FORBIDDEN'): assemble_documentary_graph(self.source)
    def test_reject_nonfinite_distance(self):
        self.source['interaxes'][0]['value_m']=float('nan')
        with self.assertRaisesRegex(ValueError,'DISTANCE_INVALID'): assemble_documentary_graph(self.source)
    def test_reject_source_schema_change(self):
        self.source['schema']='FAKE'
        with self.assertRaisesRegex(ValueError,'SOURCE_RECONCILIATION_SCHEMA_DRIFT'): assemble_documentary_graph(self.source)
    def test_reject_source_network_conflict(self):
        self.source['documented_column_networks']['TAV-02S']['edges'][0]['value_m']=100
        with self.assertRaisesRegex(ValueError,'NETWORK_RELATION_CONFLICT'): assemble_documentary_graph(self.source)
    def test_no_merging_across_sheets(self):
        v=assemble_documentary_graph(self.source)
        self.assertTrue(all(node['identity_scope']=='WITHIN_SOURCE_SHEET_ONLY' for node in v['nodes']))
        self.assertFalse(v['gates']['same_pillar_across_sheets_verified'])

if __name__=='__main__': unittest.main()