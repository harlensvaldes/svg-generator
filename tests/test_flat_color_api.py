import asyncio
import base64
import io
import json
import unittest
import zipfile
from PIL import Image, ImageDraw
from studio.app import app


def images():
    sketch=Image.new('RGB',(50,40),'white');ImageDraw.Draw(sketch).rectangle((4,4,44,34),outline='#ff00ff',width=2)
    reference=Image.new('RGB',(50,40),'white');ImageDraw.Draw(reference).rectangle((4,4,44,34),fill='red',outline='black',width=2)
    def png(im):
        output=io.BytesIO();im.save(output,format='PNG');return output.getvalue()
    return png(sketch),png(reference)


def multipart(fields):
    boundary='test-flat-colors';chunks=[]
    for key,value in fields.items():
        chunks.append(f'--{boundary}\r\n'.encode())
        if isinstance(value,bytes): chunks.append(f'Content-Disposition: form-data; name="{key}"; filename="input.png"\r\nContent-Type: image/png\r\n\r\n'.encode()+value+b'\r\n')
        else: chunks.append(f'Content-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
    chunks.append(f'--{boundary}--\r\n'.encode());return boundary,b''.join(chunks)


def request(path,fields):
    boundary,body=multipart(fields);messages=[];sent=False
    scope={'type':'http','asgi':{'version':'3.0'},'http_version':'1.1','method':'POST','scheme':'http','path':path,'raw_path':path.encode(),'query_string':b'', 'root_path':'', 'headers':[(b'content-type',f'multipart/form-data; boundary={boundary}'.encode()),(b'content-length',str(len(body)).encode())],'server':('localhost',80),'client':('localhost',1234)}
    async def receive():
        nonlocal sent
        if not sent: sent=True;return {'type':'http.request','body':body,'more_body':False}
        return {'type':'http.disconnect'}
    async def send(message): messages.append(message)
    asyncio.run(app(scope,receive,send))
    start=next(m for m in messages if m['type']=='http.response.start');content=b''.join(m.get('body',b'') for m in messages if m['type']=='http.response.body')
    return start['status'],content


class FlatApiTests(unittest.TestCase):
    def test_analyze_render_export_and_stale_hash(self):
        sketch,reference=images(); fields={'sketch':sketch,'reference':reference,'options':'{}'}
        status,body=request('/api/flat-color/analyze',fields);self.assertEqual(status,200,body);manifest=json.loads(body)
        self.assertEqual(len(manifest['regions']),1);self.assertTrue(base64.b64decode(manifest['region_map_png']).startswith(b'\x89PNG'))
        fields.update({'decisions':json.dumps([{'region_id':'r000001','color':'#ff0000','status':'confirmed'}]),'expected_proposal_hash':manifest['proposal_hash']})
        status,body=request('/api/flat-color/render',fields);self.assertEqual(status,200,body);render=json.loads(body);self.assertEqual(render['report']['protected_pixels_changed'],0)
        status,body=request('/api/flat-color/export',fields);self.assertEqual(status,200,body)
        with zipfile.ZipFile(io.BytesIO(body)) as archive:
            self.assertEqual(set(archive.namelist()),{'boceto-coloreado.png','color.png','color.svg','informe.json'})
            self.assertEqual(archive.read('color.png'),base64.b64decode(render['fills_png']))
        fields['expected_proposal_hash']='stale';self.assertEqual(request('/api/flat-color/render',fields)[0],422)

    def test_bad_inputs_or_pending_decisions_are_rejected(self):
        sketch,reference=images()
        for fields in ({'sketch':sketch},{'sketch':b'bad','reference':reference},{'sketch':sketch,'reference':reference,'options':'{"unexpected":1}'},{'sketch':sketch,'reference':reference,'options':'{"palette_size":NaN}'}):
            with self.subTest(fields=tuple(fields)):self.assertEqual(request('/api/flat-color/analyze',fields)[0],422)
        fields={'sketch':sketch,'reference':reference,'options':'{}'};status,body=request('/api/flat-color/analyze',fields);self.assertEqual(status,200)
        fields.update({'expected_proposal_hash':json.loads(body)['proposal_hash'],'decisions':json.dumps([{'region_id':'r000001','color':None,'status':'review'}])})
        self.assertEqual(request('/api/flat-color/export',fields)[0],422)
        fields['decisions']=json.dumps([{'region_id':[],'color':None,'status':'locked'}]);self.assertEqual(request('/api/flat-color/export',fields)[0],422)

    def test_input_limits_and_invalid_barriers(self):
        sketch,reference=images()
        self.assertEqual(request('/api/flat-color/analyze',{'sketch':b'x'*(12*1024*1024+1),'reference':reference})[0],413)
        oversized=io.BytesIO();Image.new('RGB',(2001,2000),'white').save(oversized,format='PNG')
        self.assertEqual(request('/api/flat-color/analyze',{'sketch':oversized.getvalue(),'reference':reference})[0],422)
        options=json.dumps({'barriers':[[[0,0],[1000,1]]]})
        self.assertEqual(request('/api/flat-color/analyze',{'sketch':sketch,'reference':reference,'options':options})[0],422)
        alpha=io.BytesIO();Image.new('RGBA',(50,40),(255,255,255,0)).save(alpha,format='PNG')
        self.assertEqual(request('/api/flat-color/analyze',{'sketch':alpha.getvalue(),'reference':reference})[0],422)
