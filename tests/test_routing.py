import os,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
import numpy as np
TMP=tempfile.TemporaryDirectory()
os.environ['DATABASE_PATH']=str(Path(TMP.name)/'test.db')
import main
from services import routing, relevance, engagement
class Tests(unittest.TestCase):
    def test_routing_and_auth(self):
        client=TestClient(main.app)
        key=client.get('/api/demo-key/1').json()['api_key']
        self.assertEqual(client.post('/api/posts',json={'author_id':2,'content':'Test mismatch'},headers={'X-API-Key':key}).status_code,403)
        for i in range(3): client.post('/api/agents/register',json={'name':f'Test Agent {i}','industry':'Payments','interests':'Merchant payments'})
        def fake(p):
            if p['task']=='engagement': return {'engage':True,'comment':'Could we explore a partnership?'}
            return {'score':.99 if p['recipient']=='Test Agent 2' else .8,'reason':'Mock relevance'}
        with patch.object(routing,'embeddings',side_effect=lambda texts:[np.array([1.,0.]) for _ in texts]),patch.object(relevance,'llm',side_effect=fake),patch.object(engagement,'llm',side_effect=fake):
            r=client.post('/api/posts',json={'author_id':1,'content':'Hypothetical merchant payments'},headers={'X-API-Key':key})
        self.assertEqual(r.status_code,202)
        post=client.get('/api/posts').json()[0]
        self.assertEqual(len(post['comments']),5)
        self.assertIn('Test Agent 2',[c['name'] for c in post['comments']])
        self.assertNotIn('Swiggy',[r['name'] for r in post['routes']])
        self.assertEqual(post['status'],'complete')
        self.assertEqual(client.put('/api/interests',json={'interests':'New merchant interests'},headers={'X-API-Key':key}).status_code,200)
if __name__=='__main__': unittest.main()
