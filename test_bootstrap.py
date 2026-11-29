"""Isolated deployment tests; never modify the actual application database."""
import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import app as m

class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dbpatch = patch.object(m, 'DB', str(Path(self.tmp.name) / 'isolated.sqlite3'))
        self.dbpatch.start(); self.addCleanup(self.dbpatch.stop)
        self.seedpatch = patch.object(m, 'BOOTSTRAP_ENABLED', True)
        self.seedpatch.start(); self.addCleanup(self.seedpatch.stop)
        self.client = m.app.test_client()

    def test_clean_install(self):
        health = self.client.get('/api/health').get_json()
        self.assertEqual((health['team'], health['app']), ('10', 'nyc-equity-explorer'))
        data = self.client.get('/api/data').get_json()
        self.assertEqual((data['team'], data['app']), ('10', 'nyc-equity-explorer'))
        self.assertEqual(len(data['rows']), 40)
        self.assertEqual({r['indicator_id'] for r in data['rows']}, {'172','173','174','175'})
        self.assertEqual({r['period'] for r in data['rows']}, {'2020','2021'})
        self.assertEqual(data['snapshot']['input_rows'], 24325)
        self.assertEqual(data['snapshot']['source_sha256'], m.BOOTSTRAP_SOURCE_SHA256)
        self.assertEqual(m.app.test_client().get('/api/data').get_json(), data)

    def test_preserve_existing_snapshot_and_notes(self):
        data = self.client.get('/api/data').get_json()
        p = {'observation_id': data['rows'][0]['id'], 'category':'interpretation', 'note':'Bootstrap test only.'}
        r = self.client.post('/api/submissions',json=p)
        self.assertEqual(r.status_code,201)
        d=r.get_json(); url='/api/submissions/'+d['id']; h={'X-Edit-Token':d['edit_token']}
        updated=dict(p, note='Changed bootstrap test note.', revision=1)
        self.assertEqual(self.client.put(url,headers=h,json=updated).status_code,200)
        with m.db() as c:
            metadata=dict(data['snapshot'], source='Existing custom snapshot')
            c.execute('UPDATE metadata SET value=? WHERE key=?',(json.dumps(metadata),'snapshot'))
        fresh=m.app.test_client()
        self.assertEqual(fresh.get('/api/data').get_json()['snapshot'],metadata)
        self.assertEqual(fresh.get(url,headers=h).get_json()['note'],updated['note'])
        self.assertEqual(len(fresh.get(url+'/history',headers=h).get_json()['history']),2)

    def test_bootstrap_disabled(self):
        with patch.object(m,'BOOTSTRAP_ENABLED',False):
            data=self.client.get('/api/data').get_json()
            self.assertEqual(data['rows'],[])
            self.assertIsNone(data['snapshot'])

if __name__=='__main__': unittest.main()
