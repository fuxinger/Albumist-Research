import hashlib, io, unittest
from load import allowed, read_verified, check_manifest

class TestLoader(unittest.TestCase):
    def test_hash(self):
        data=b'synthetic bytes'; h=hashlib.sha256(data).hexdigest(); out=io.BytesIO()
        self.assertEqual(read_verified(io.BytesIO(data),out,len(data),h),h)
        self.assertEqual(out.getvalue(),data)
    def test_hash_wrong_and_size(self):
        for size,h in [(3,'0'*64),(1,'0'*64),(5,'0'*64)]:
            with self.assertRaises(ValueError): read_verified(io.BytesIO(b'abc'),io.BytesIO(),size,h)
    def test_urls(self):
        self.assertEqual(allowed('https://upload.wikimedia.org/a'),'https://upload.wikimedia.org/a')
        for url in ['http://upload.wikimedia.org/a','https://upload.wikimedia.org.evil.test/a','https://x@upload.wikimedia.org/a','https://127.0.0.1/a','https://upload.wikimedia.org:8443/a']:
            with self.assertRaises(ValueError): allowed(url)
    def test_manifest(self):
        x=dict(id='m-01',kind='photo_gps',original_url='https://upload.wikimedia.org/a',license='CC0-1.0',source_revision='synthetic',license_url='https://creativecommons.org/publicdomain/zero/1.0/',license_evidence='synthetic',author='synthetic',mime='image/jpeg',codec='jpeg',purpose='synthetic',provenance='real',sha256='a'*64,bytes=3,privacy_review='cleared_for_ephemeral_private_processing',person_filter=dict(status='clear',coverage='all_decoded_frames_and_images',face='none_detected',person='none_detected',model_sha256='b'*64,input_sha256='a'*64,revision='synthetic',receipt_sha256='c'*64))
        files=[dict(x,id='m-'+str(i)) for i in range(10)]
        m=dict(schema='a140-media-manifest/2',status='LAUFFAEHIG',files=files)
        self.assertEqual(len(check_manifest(m,10)),10)
        files[0]['person_filter']=dict(files[0]['person_filter'],input_sha256='d'*64)
        with self.assertRaises(ValueError):check_manifest(m,10)
        with self.assertRaises(ValueError):check_manifest(dict(m,status='NOT_RUNNABLE'),10)

if __name__=='__main__': unittest.main()
