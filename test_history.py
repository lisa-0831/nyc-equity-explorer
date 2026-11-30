"""Decade series and source-linked note regression tests (isolated SQLite)."""
import csv, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import app as m

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.object(m,'DB',str(Path(self.tmp.name)/'test.sqlite3')); p.start(); self.addCleanup(p.stop)
        self.client=m.app.test_client()

    def test_report_coverage_and_reconciliation(self):
        self.assertTrue(self.client.get('/api/health').get_json()['dof_history'])
        data=self.client.get('/api/exemptions').get_json()['rows']
        self.assertEqual(len(data),120)
        self.assertEqual(len({r['id'] for r in data}),120)
        self.assertEqual({r['fiscal_year'] for r in data},set(range(2016,2026)))
        for y in range(2016,2026):
            for program in ('SCHE','DHE'):
                rows=[r for r in data if r['fiscal_year']==y and r['program']==program]
                self.assertEqual(len(rows),6)
                city=next(r for r in rows if r['borough']=='Citywide')
                others=[r for r in rows if r['borough']!='Citywide']
                self.assertEqual(sum(r['exemption_count'] for r in others),city['exemption_count'])
                self.assertLessEqual(abs(sum(r['tax_value_millions'] for r in others)-city['tax_value_millions']),.31)
        csv_path=Path(__file__).with_name('dof_exemptions_2016_2025.csv')
        with csv_path.open(newline='') as f: file_rows=list(csv.DictReader(f))
        for r in file_rows:
            for k in ('fiscal_year','exemption_count','pdf_page'):r[k]=int(r[k])
            r['tax_value_millions']=float(r['tax_value_millions'])
        self.assertEqual(file_rows,data)
        html=Path(__file__).with_name('index.html').read_text()
        embedded=html.split('<script id="decade-data" type="application/json">',1)[1].split('</script>',1)[0]
        self.assertEqual(json.loads(embedded),data)

    def test_history_note_lifecycle(self):
        row=m.DOF_HISTORY[0]
        body={'observation_id':row['id'],'category':'interpretation','note':'Historical report observation; test only.'}
        response=self.client.post('/api/submissions',json=body)
        self.assertEqual(response.status_code,201)
        record=response.get_json(); url='/api/submissions/'+record['id']; headers={'X-Edit-Token':record['edit_token']}
        self.assertEqual(self.client.get(url,headers=headers).get_json()['observation_id'],row['id'])
        self.assertEqual(self.client.put(url,headers=headers,json=dict(body,revision=1,note='Updated historical observation; test only.')).status_code,200)
        self.assertEqual(len(m.app.test_client().get(url+'/history',headers=headers).get_json()['history']),2)
        self.assertEqual(self.client.post('/api/submissions',json=dict(body,observation_id='not-a-source')).status_code,400)
