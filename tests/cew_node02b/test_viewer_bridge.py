import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.cew_node02b.viewer_bridge import attach_to_existing_viewer, bind_legacy_builder, PDF_SHA256, RASTER_SHA256
GRAPH=json.loads((Path(__file__).resolve().parents[2] / 'governance/cew-node01/CEW_NODE01_GRAPH_REPLAY_v1.json').read_text())
PAGE={'source_id':'TAV-02S','pdf_sha256':PDF_SHA256,'raster_pixel_sha256':RASTER_SHA256,'page_readiness_state':'READY','derived_raster_verified':True,'source_to_page_transform_validated':True,'page_width_pt':2400,'page_height_pt':3120,'raster_width_px':10000,'raster_height_px':13000}
# Actual legacy viewer B1.2 structural markers, kept exactly for the binding contract.
LEGACY='<!doctype html><html><body><main><section id="viewport"><svg id="drawingSvg"><g id="pageGroup"><image href="/api/drawing/render/TAV-02S?dpi=90"/></g></svg></section><aside><h2>Evidenze sulla tavola</h2></aside></main><script>fitPage();</script></body></html>'
class BridgeTests(unittest.TestCase):
 def test_valid_existing_viewer_injected_without_replacement(self):
  s=attach_to_existing_viewer(LEGACY,GRAPH,PAGE)
  self.assertIn('id="cewNodeOverlay"',s)
  self.assertIn('id="pageGroup"',s)
  self.assertIn('/api/drawing/render/TAV-02S?dpi=90',s)
  self.assertIn('fitPage();',s)
  self.assertIn('SG-T02-02',s)
  self.assertIn('SG-T02-01',s)
  self.assertEqual(s.count('data-pillar='),3)
 def test_other_sources_unchanged(self):
  b=bind_legacy_builder(lambda _:LEGACY,GRAPH,PAGE)
  self.assertEqual(b('TAV-01S'),LEGACY)
 def test_transform_not_validated_blocks(self):
  p=dict(PAGE,source_to_page_transform_validated=False)
  with self.assertRaisesRegex(ValueError,'PAGE_NOT_VERIFIED_READY'):attach_to_existing_viewer(LEGACY,GRAPH,p)
 def test_missing_page_ready_blocks(self):
  p=dict(PAGE,page_readiness_state='NOT_READY')
  with self.assertRaisesRegex(ValueError,'PAGE_NOT_VERIFIED_READY'):attach_to_existing_viewer(LEGACY,GRAPH,p)
 def test_wrong_document_sha_blocks(self):
  p=dict(PAGE,pdf_sha256='0'*64)
  with self.assertRaisesRegex(ValueError,'SOURCE_PROVENANCE_MISMATCH'):attach_to_existing_viewer(LEGACY,GRAPH,p)
 def test_wrong_raster_sha_blocks(self):
  p=dict(PAGE,raster_pixel_sha256='1'*64)
  with self.assertRaisesRegex(ValueError,'SOURCE_PROVENANCE_MISMATCH'):attach_to_existing_viewer(LEGACY,GRAPH,p)
 def test_unknown_legacy_viewer_contract_blocks(self):
  with self.assertRaisesRegex(ValueError,'EXISTING_VIEWER_CONTRACT_MISSING'):attach_to_existing_viewer('<html><body></body></html>',GRAPH,PAGE)
 def test_duplicate_overlay_blocks(self):
  s=attach_to_existing_viewer(LEGACY,GRAPH,PAGE)
  with self.assertRaisesRegex(ValueError,'DUPLICATE_NODE_OVERLAY'):attach_to_existing_viewer(s,GRAPH,PAGE)
 def test_promoted_xyz_blocks(self):
  g=deepcopy(GRAPH);g['gates']['xyz_nodes_qualified']=1
  with self.assertRaisesRegex(ValueError,'UNAUTHORIZED_XYZ_NODE'):attach_to_existing_viewer(LEGACY,g,PAGE)
 def test_made_up_coordinates_block(self):
  g=deepcopy(GRAPH);next(n for n in g['nodes'] if n['axis_id']=='TAV-02S:P32')['z_m']=10
  with self.assertRaisesRegex(ValueError,'NODE_METRIC_DRIFT'):attach_to_existing_viewer(LEGACY,g,PAGE)
 def test_anisotropic_scan_blocks(self):
  p=dict(PAGE,raster_width_px=10000,raster_height_px=12500)
  with self.assertRaisesRegex(ValueError,'RASTER_PDF_ANISOTROPY_UNVERIFIED'):attach_to_existing_viewer(LEGACY,GRAPH,p)
 def test_unqualified_metric_edges_block(self):
  g=deepcopy(GRAPH);next(e for e in g['edges'] if e['edge_id']=='SG-T02-02')['metric_anchor_authorized']=True
  with self.assertRaisesRegex(ValueError,'SOURCE_RELATION_MISMATCH'):attach_to_existing_viewer(LEGACY,g,PAGE)
 def test_confirmed_shared_tick(self):
  g=deepcopy(GRAPH);next(e for e in g['edges'] if e['edge_id']=='SG-T02-01')['source_tick_pair_px'][0][1]+=100
  with self.assertRaisesRegex(ValueError,'SHARED_PILLAR_TICK_MISMATCH'):attach_to_existing_viewer(LEGACY,g,PAGE)
if __name__=='__main__':unittest.main()