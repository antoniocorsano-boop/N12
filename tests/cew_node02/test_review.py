import json,unittest,copy
from pathlib import Path
from build_review import build
ROOT=Path('/mnt/data')
class Check(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.graph=json.loads((ROOT/'cew_node01/governance/cew-node01/CEW_NODE01_GRAPH_REPLAY_v1.json').read_text())
  cls.preview=ROOT/'CEW_vista_TAV02_interassi.png'
 def test_valid(self):
  result=build(self.graph,self.preview)
  for text in ['Pilastro 32','SG-T02-02','SG-T02-01','data-node="31"','data-node="32"','data-node="33"','Coordinate X/Y/Z: ND','data:image/png;base64','application/json','Nessuna modifica']:
   self.assertIn(text,result)
 def test_graph_digest(self):
  x=copy.deepcopy(self.graph);x['result_digest']='sha256:wrong'
  with self.assertRaisesRegex(ValueError,'GRAPH_IDENTITY_MISMATCH'):build(x,self.preview)
 def test_pillar_identity(self):
  x=copy.deepcopy(self.graph);x['nodes']=[n for n in x['nodes'] if n['axis_id']!='TAV-02S:P32']
  with self.assertRaises(KeyError):build(x,self.preview)
 def test_no_fake_z(self):
  x=copy.deepcopy(self.graph);next(n for n in x['nodes'] if n['axis_id']=='TAV-02S:P32')['z_m']=3.2
  with self.assertRaisesRegex(ValueError,'NODE_COORDINATE_DRIFT'):build(x,self.preview)
 def test_no_xyz_promotion(self):
  x=copy.deepcopy(self.graph);x['gates']['xyz_nodes_qualified']=1
  with self.assertRaisesRegex(ValueError,'UNAUTHORIZED_XYZ_PROMOTION'):build(x,self.preview)
 def test_no_canonical_promotion(self):
  x=copy.deepcopy(self.graph);x['authority']['canonical_geometry_authorized']=True
  with self.assertRaisesRegex(ValueError,'UNAUTHORIZED_GEOMETRY_PROMOTION'):build(x,self.preview)
 def test_relation_drift(self):
  x=copy.deepcopy(self.graph);next(e for e in x['edges'] if e['edge_id']=='SG-T02-02')['documented_interaxis_m']=6.4
  with self.assertRaisesRegex(ValueError,'RELATION_CONTRACT_DRIFT'):build(x,self.preview)
 def test_no_automatic_approval(self):
  x=build(self.graph,self.preview)
  self.assertIn('"engineering_approval": false',x)
  self.assertIn('"canonical_geometry_authorized": false',x)
if __name__=='__main__':unittest.main()