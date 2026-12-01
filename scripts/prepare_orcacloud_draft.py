"""Assemble an offline review kit. Does not import or invoke the publisher."""
from __future__ import annotations
import argparse
from email.parser import Parser
import hashlib
import json
from pathlib import Path,PurePosixPath
import re
import struct
import tomllib
from zipfile import ZipFile,ZIP_DEFLATED,BadZipFile

COPY_DOCS=('README.md','LISTING_PT.md','LISTING_EN.md','ORCACLOUD_BILINGUAL.md',
           'RELEASE_NOTES.md','CHECKLIST.md','PUBLISHING.md','PREVIEW.html')
REPOSITORY='victorFernande/orca-surface-studio'


def read_file(root,path):
    source=(root/path).resolve()
    if not source.is_relative_to(root) or not source.is_file():raise ValueError('Missing or out-of-scope draft input: '+str(path))
    if source.stat().st_size>100_000_000:raise ValueError('Draft input exceeds file limit: '+str(path))
    return source.read_bytes()


def read_json(root,path):
    data=read_file(root,path)
    if len(data)>65536:raise ValueError('Draft JSON input too large.')
    try:return json.loads(data)
    except (ValueError,UnicodeError) as exc:raise ValueError('Invalid draft JSON: '+str(path)) from exc


def image_dimensions(data,suffix):
    if suffix=='.png' and data.startswith(b'\x89PNG\r\n\x1a\n') and len(data)>=24:
        return struct.unpack('!II',data[16:24])
    if suffix in ('.jpg','.jpeg') and data.startswith(b'\xff\xd8'):
        offset=2
        while offset+4<len(data):
            if data[offset]!=255:offset+=1;continue
            marker=data[offset+1];offset+=2
            if marker in (0xd8,0xd9):continue
            length=int.from_bytes(data[offset:offset+2],'big')
            if length<2:break
            if marker in (0xc0,0xc1,0xc2) and offset+7<len(data):
                h,w=struct.unpack('!HH',data[offset+3:offset+7]);return w,h
            offset+=length
    if suffix=='.svg':
        import xml.etree.ElementTree as ET
        try:
            box=ET.fromstring(data).attrib['viewBox'].split()
            return int(float(box[2])),int(float(box[3]))
        except (ET.ParseError,KeyError,ValueError,IndexError):pass
    raise ValueError('Unsupported or unreadable draft image.')


def prepare(root:Path,output:Path)->dict:
    root=Path(root).resolve();output=Path(output).resolve()
    policy=read_json(root,Path('publication-policy.json'))
    if not isinstance(policy,dict) or policy.get('orca_cloud_enabled') is not False:
        raise ValueError('Prepare only while Orca Cloud publication remains explicitly disabled.')
    metadata=read_json(root,Path('docs/orcacloud/metadata.json'))
    if (not isinstance(metadata,dict) or metadata.get('status')!='draft'
            or metadata.get('publication_allowed') is not False or metadata.get('public_plugin') is not False
            or metadata.get('plugin_id') is not None or metadata.get('repository_full_name')!=REPOSITORY
            or metadata.get('physical_validation') is not False
            or metadata.get('native_candidate_verification')!='pending'
            or metadata.get('proposed_os')!=['windows']):
        raise ValueError('Draft metadata cannot claim publication, validation, another identity or unverified platforms.')
    project=tomllib.loads(read_file(root,Path('pyproject.toml')).decode())['project'];version=project['version']
    if metadata.get('version')!=version:raise ValueError('Draft/project version mismatch.')
    bundle=read_file(root,Path('dist/orca_wave_generator_any.py'))
    if not re.search(rb'(?m)^# version = "'+re.escape(version.encode())+rb'"\s*$',bundle[:1500]):
        raise ValueError('Bundle/project version mismatch; build the current candidate first.')
    wheel_name=f'orca_wave_studio-{version}-py3-none-any.whl'
    wheel=read_file(root,Path('dist')/wheel_name)
    import io
    with ZipFile(io.BytesIO(wheel)) as z:
        names=[n for n in z.namelist() if n.endswith('.dist-info/METADATA')]
        if len(names)!=1:raise ValueError('Ambiguous wheel metadata.')
        info=Parser().parsestr(z.read(names[0]).decode())
        if info['Version']!=version or info['Name']!=project['name']:raise ValueError('Wheel/project version or identity mismatch.')
    payload={'plugin/orca_wave_generator_win.py':bundle,
             'engineering-candidates/orca_wave_generator_any.py':bundle,
             'engineering-candidates/'+wheel_name:wheel,
             'docs/metadata.json':read_file(root,Path('docs/orcacloud/metadata.json'))}
    for name in COPY_DOCS:
        data=read_file(root,Path('docs/orcacloud')/name)
        if name=='PREVIEW.html':data=data.replace(b'../../assets/orcacloud/',b'../assets/')
        payload['docs/'+name]=data
    media=read_json(root,Path('assets/orcacloud/media.json'))
    entries=media.get('media') if isinstance(media,dict) else None
    if not isinstance(entries,list) or not 1<=len(entries)<=30:raise ValueError('Draft media list is missing or invalid.')
    for entry in entries:
        if not isinstance(entry,dict):raise ValueError('Invalid media entry.')
        name=entry.get('file');p=PurePosixPath(str(name))
        if not isinstance(name,str) or p.is_absolute() or len(p.parts)!=1 or p.name!=name or p.suffix.lower() not in ('.png','.jpg','.jpeg','.svg'):
            raise ValueError('Media must be a named image inside assets/orcacloud.')
        if not entry.get('provenance'):raise ValueError('Media provenance is required.')
        data=read_file(root,Path('assets/orcacloud')/name)
        if entry.get('kind')=='icon' and len(data)>2_000_000:raise ValueError('Cloud icon must be below 2 MB.')
        if image_dimensions(data,p.suffix.lower())!=(entry.get('width'),entry.get('height')):
            raise ValueError('Media dimensions differ: '+name)
        if 'assets/'+name in payload:raise ValueError('Duplicate draft media filename.')
        payload['assets/'+name]=data
    payload['assets/media.json']=read_file(root,Path('assets/orcacloud/media.json'))
    previous=None
    if output.exists() and any(output.iterdir()):
        try:previous=json.loads((output/'manifest.json').read_bytes())
        except (OSError,ValueError) as exc:raise ValueError('Preserve unrelated output; choose an empty directory.') from exc
        owned={r['path']:r['sha256'] for r in previous.get('files',[]) if isinstance(r,dict)}
        actual={p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
        if (previous.get('status')!='draft' or previous.get('version')!=version or set(owned)!=set(payload)
                or actual!=set(owned)|{'manifest.json','SHA256SUMS.txt'}
                or any(hashlib.sha256((output/n).read_bytes()).hexdigest()!=sha for n,sha in owned.items())):
            raise ValueError('Existing draft changed; preserve it and choose a new directory.')
    archive=output.parent/(output.name+'.zip')
    if archive.exists():
        if previous is None:raise ValueError('Preserve unrelated archive; choose a new output name.')
        try:
            with ZipFile(archive) as z:
                if set(z.namelist())!=set(payload)|{'SHA256SUMS.txt','manifest.json'}:
                    raise ValueError('Existing draft archive changed.')
                for record in previous['files']:
                    name=record['path']
                    if z.getinfo(name).file_size!=record['bytes'] or hashlib.sha256(z.read(name)).hexdigest()!=record['sha256']:
                        raise ValueError('Existing draft archive changed.')
        except (BadZipFile,KeyError) as exc:raise ValueError('Preserve unreadable archive; choose a new output name.') from exc
    records=[{'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()} for name,data in sorted(payload.items())]
    manifest={'schema_version':1,'status':'draft','publication_allowed':False,'plugin_id':None,
              'repository_full_name':REPOSITORY,'version':version,'native_candidate_verification':'pending',
              'physical_validation':False,'prepared_from':'local candidate; not an approved release',
              'recommended_cloud_file':'plugin/orca_wave_generator_win.py','proposed_os':['windows'],
              'engineering_candidates_not_platform_qualification':True,'files':records}
    output.mkdir(parents=True,exist_ok=True)
    for name,data in payload.items():
        target=output/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    (output/'SHA256SUMS.txt').write_text(''.join(r['sha256']+'  '+r['path']+'\n' for r in records),encoding='utf8')
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with ZipFile(archive,'w',ZIP_DEFLATED) as z:
        for name in [*sorted(payload),'SHA256SUMS.txt','manifest.json']:z.write(output/name,name)
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path)
    args=parser.parse_args();root=Path(__file__).resolve().parents[1]
    version=tomllib.loads((root/'pyproject.toml').read_text())['project']['version']
    output=args.output or root/'dist'/('orcacloud-draft-'+version)
    result=prepare(root,output)
    print(json.dumps({'status':result['status'],'publication_allowed':False,'version':version,
                      'files':len(result['files']),'folder':str(output.resolve()),'archive':str(output.parent/(output.name+'.zip'))}))
