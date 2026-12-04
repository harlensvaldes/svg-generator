import io
import threading
import unittest
from unittest.mock import patch
from fastapi import HTTPException
from PIL import Image
from studio import professional_video as video

def png():
    result=io.BytesIO();Image.new('RGB',(32,24)).save(result,format='PNG');return result.getvalue()

def job():
    class Broken:
        def write(self,_data): raise BrokenPipeError()
    class Proc: stdin=Broken()
    return {'lock':threading.Lock(),'cancel':threading.Event(),'status':'rendering','index':0,'frames':1,'width':32,'height':24,'dir':'.','output':'not-created.mp4','proc':Proc()}

class ProfessionalVideoTests(unittest.TestCase):
    def test_unavailable_binaries(self):
        with patch.object(video,'binary',return_value=None): self.assertFalse(video.capabilities()['available'])

    def test_encoder_broken_pipe_and_disk_limit(self):
        value=job()
        with self.assertRaises(HTTPException) as error: video.append_frame(value,0,png())
        self.assertEqual(error.exception.status_code,500);self.assertEqual(value['index'],0)
        usage=type('Usage',(),{'free':0})()
        with patch.object(video.shutil,'disk_usage',return_value=usage),self.assertRaises(HTTPException) as error: video.append_frame(value,0,png())
        self.assertEqual(error.exception.status_code,507);self.assertEqual(value['index'],0)

    def test_cancelled_job_rejects_input(self):
        value=job();value['cancel'].set()
        with self.assertRaises(HTTPException) as error: video.append_frame(value,0,png())
        self.assertEqual(error.exception.status_code,409)

if __name__=='__main__': unittest.main()
