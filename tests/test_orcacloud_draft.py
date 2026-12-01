import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import zlib

SCRIPT=Path(__file__).resolve().parents[1]/'scripts/prepare_orcacloud_draft.py'


def png(w,h):
    def chunk(kind,data):return struct.pack('!I',len(data))+kind+data+struct.pack('!I',zlib.crc32(kind+data))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0\0\0\0'*w)*h))+chunk(b'IEND',b'')


class DraftPreparationTests(unittest.TestCase):
    def setUp(self):
        spec=importlib.util.spec_from_file_location('prepare_surface_draft',SCRIPT)
        self.module=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.module)

    def fixture(self,root):
        (root/'pyproject.toml').write_text('[project]\nname="orca-wave-studio"\nversion="0.16.6"\n')
        (root/'publication-policy.json').write_text('{"orca_cloud_enabled":false}')
        docs=root/'docs/orcacloud';docs.mkdir(parents=True)
        metadata={'schema_version':1,'status':'draft','publication_allowed':False,'public_plugin':False,
                  'plugin_id':None,'name':'Orca Surface Studio','version':'0.16.6',
                  'repository_full_name':'victorFernande/orca-surface-studio',
                  'proposed_os':['windows'],'minimum_orcaslicer_version':'2.5.1',
                  'native_candidate_verification':'pending','physical_validation':False}
        (docs/'metadata.json').write_text(json.dumps(metadata))
        for name in self.module.COPY_DOCS:(docs/name).write_text('DRAFT / layer counts may be inaccurate\n')
        assets=root/'assets/orcacloud';assets.mkdir(parents=True)
        (assets/'icon.png').write_bytes(png(512,512));(assets/'thumbnail.png').write_bytes(png(1600,900))
        (assets/'media.json').write_text(json.dumps({'media':[
            {'file':'icon.png','kind':'icon','width':512,'height':512,'provenance':'Existing vector identity'},
            {'file':'thumbnail.png','kind':'cover','width':1600,'height':900,'provenance':'Labelled offline component'}]}))
        dist=root/'dist';dist.mkdir()
        (dist/'orca_wave_generator_any.py').write_text('# version = "0.16.6"\n# fixture, never execute\n')
        with ZipFile(dist/'orca_wave_studio-0.16.6-py3-none-any.whl','w') as z:
            z.writestr('orca_wave_studio-0.16.6.dist-info/METADATA','Name: orca-wave-studio\nVersion: 0.16.6\n')
        (root/'.env').write_text('PRIVATE_SENTINEL_DO_NOT_COPY')
        (root/'machine.json').write_text('PRIVATE_SENTINEL_DO_NOT_COPY')
        return metadata

    def test_prepare_is_offline_allowlisted_hashed_and_leaves_publication_disabled(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);self.fixture(root);out=root/'kit'
            policy=(root/'publication-policy.json').read_bytes()
            with patch('urllib.request.urlopen',side_effect=AssertionError('network')) as network:
                manifest=self.module.prepare(root,out);network.assert_not_called()
            self.assertFalse(manifest['publication_allowed']);self.assertEqual(manifest['status'],'draft')
            self.assertIsNone(manifest['plugin_id']);self.assertEqual(manifest['version'],'0.16.6')
            self.assertEqual((root/'publication-policy.json').read_bytes(),policy)
            self.assertEqual((out/'plugin/orca_wave_generator_win.py').read_bytes(),(root/'dist/orca_wave_generator_any.py').read_bytes())
            for record in manifest['files']:
                data=(out/record['path']).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(),record['sha256'])
                self.assertNotIn(b'PRIVATE_SENTINEL_DO_NOT_COPY',data)
            self.assertTrue((out/'SHA256SUMS.txt').is_file())
            self.assertTrue((out/'manifest.json').is_file())
            self.assertEqual(self.module.prepare(root,out),manifest,'owned unchanged drafts are reproducible')

    def test_missing_or_mismatched_input_fails_before_creating_a_ready_kit(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);self.fixture(root);source=root/'dist/orca_wave_generator_any.py'
            for content in ('# version = "0.16.5"\n',None):
                if content is None:source.unlink()
                else:source.write_text(content)
                with self.assertRaises(ValueError):self.module.prepare(root,root/'kit')
                self.assertFalse((root/'kit/manifest.json').exists())

    def test_draft_cannot_enable_publication_select_a_foreign_identity_or_claim_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);metadata=self.fixture(root);path=root/'docs/orcacloud/metadata.json'
            for field,value in [('publication_allowed',True),('public_plugin',True),('plugin_id','another-plugin'),
                                ('repository_full_name','someone/other'),('physical_validation',True),
                                ('native_candidate_verification','passed')]:
                path.write_text(json.dumps({**metadata,field:value}))
                with self.subTest(field=field),self.assertRaises(ValueError):self.module.prepare(root,root/'kit')
            path.write_text(json.dumps(metadata));(root/'publication-policy.json').write_text('{"orca_cloud_enabled":true}')
            with self.assertRaises(ValueError):self.module.prepare(root,root/'kit')

    def test_media_paths_dimensions_and_icon_size_are_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);self.fixture(root);assets=root/'assets/orcacloud';media=assets/'media.json'
            for item in [{'file':'../../machine.json','kind':'icon','width':512,'height':512,'provenance':'bad'},
                         {'file':'icon.png','kind':'icon','width':1,'height':1,'provenance':'wrong dimensions'}]:
                media.write_text(json.dumps({'media':[item]}))
                with self.assertRaises(ValueError):self.module.prepare(root,root/'kit')
            media.write_text(json.dumps({'media':[{'file':'icon.png','kind':'icon','width':512,'height':512,'provenance':'vector'}]}))
            (assets/'icon.png').write_bytes(png(512,512)+b'0'*(2*1024*1024))
            with self.assertRaises(ValueError):self.module.prepare(root,root/'kit')

    def test_existing_unrelated_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);self.fixture(root);out=root/'kit';out.mkdir();(out/'user.txt').write_text('keep')
            with self.assertRaises(ValueError):self.module.prepare(root,out)
            self.assertEqual((out/'user.txt').read_text(),'keep')

    def test_unrelated_archive_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);self.fixture(root);archive=root/'kit.zip';archive.write_bytes(b'user archive')
            with self.assertRaises(ValueError):self.module.prepare(root,root/'kit')
            self.assertEqual(archive.read_bytes(),b'user archive')

    def test_owned_kit_can_be_refreshed_when_source_copy_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);self.fixture(root);out=root/'kit';self.module.prepare(root,out)
            (root/'docs/orcacloud/LISTING_PT.md').write_text('A longer revised local draft description.')
            self.module.prepare(root,out)
            self.assertEqual((out/'docs/LISTING_PT.md').read_text(),'A longer revised local draft description.')
