"""Synthetic fixtures only; never use as research results."""
import os, tempfile, unittest, io
from pathlib import Path
from unittest.mock import patch
import app as m
class Lifecycle(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(); m.DB=str(Path(self.temp.name)/'test.sqlite'); os.environ['EQUITY_ADMIN_TOKEN']='test-only'; self.c=m.app.test_client(); self.h={'X-Admin-Token':'test-only'}
  self.row=dict(indicator_id='FIXTURE-1',indicator_name='DHE Approval %',domain='Housing',agency_name='DOF',dimension_category='Income',dimension='Q1',industry='',interval='Calendar Year',period='2022',unit='Percent',value='40')
 def tearDown(self): self.temp.cleanup()
 def test_lifecycle(self):
  self.assertEqual(self.c.get('/api/data').json['rows'],[])
  self.assertEqual(self.c.post('/api/refresh').status_code,403)
  with patch.object(m,'fetch_source',return_value=[self.row,dict(self.row,dimension='Q2',value='70'),self.row,dict(self.row,dimension='Q3',value='N/A')]):
   r=self.c.post('/api/refresh',headers=self.h); self.assertEqual(r.status_code,200); self.assertEqual(r.json['retained'],2); self.assertEqual(r.json['duplicates'],1); self.assertEqual(r.json['invalid'],1)
  data=self.c.get('/api/data').json; self.assertEqual(len(data['rows']),2)
  p={'observation_id':data['rows'][0]['id'],'category':'interpretation','note':'Synthetic testing note only.'}
  r=self.c.post('/api/submissions',json=p); self.assertEqual(r.status_code,201); d=r.json; url='/api/submissions/'+d['id']; h={'X-Edit-Token':d['edit_token']}
  self.assertEqual(self.c.get(url).status_code,404); self.assertEqual(self.c.get(url,headers=h).json['note'],p['note'])
  self.assertEqual(self.c.put(url,headers=h,json=dict(p,note='Updated fixture note.',revision=1)).json['revision'],2)
  self.assertEqual(self.c.put(url,headers=h,json=dict(p,revision=1)).status_code,409)
  self.assertEqual(len(self.c.get(url+'/history',headers=h).json['history']),2)
  self.assertEqual(m.app.test_client().get(url,headers=h).json['revision'],2)
  with patch.object(m,'fetch_source',side_effect=OSError): self.assertEqual(self.c.post('/api/refresh',headers=self.h).status_code,502)
  self.assertEqual(len(self.c.get('/api/data').json['rows']),2)
 def test_csv_and_conflicts(self):
  import csv
  s=io.StringIO(); w=csv.DictWriter(s,fieldnames=m.FIELDS); w.writeheader(); w.writerow(self.row); w.writerow(dict(self.row,value='80')); w.writerow(dict(self.row,dimension='Q2',value='30'))
  r=self.c.post('/api/import',headers=self.h,data={'file':(io.BytesIO(s.getvalue().encode()),'fixture.csv')});self.assertEqual(r.status_code,200);self.assertEqual(r.json['retained'],1);self.assertEqual(r.json['conflicting_rows_excluded'],2)
 def test_static(self):
  with self.c.get('/') as response:
   self.assertEqual(response.status_code, 200)
  with self.c.get('/about.html') as response:
   self.assertEqual(response.status_code, 200)
if __name__=='__main__': unittest.main(verbosity=2)
