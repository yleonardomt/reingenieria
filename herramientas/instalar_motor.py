"""Instalación local relocatable, sin sudo ni cambios al PostgreSQL del sistema."""
from pathlib import Path
import urllib.request,gzip,subprocess,shutil,hashlib,json
root=Path(__file__).resolve().parents[1];runtime=root/'.runtime';runtime.mkdir(exist_ok=True)
if (runtime/'listo').exists():raise SystemExit(0)
# Se mantiene la estructura usr para que PostgreSQL encuentre lib y share al relocalizar.
prefix=runtime/'usr/lib/postgresql/16';prefix.mkdir(parents=True,exist_ok=True)
shutil.copytree('/usr/lib/postgresql/16/bin',prefix/'bin',dirs_exist_ok=True)
shutil.copytree('/usr/lib/postgresql/16/lib',prefix/'lib',dirs_exist_ok=True)
shutil.copytree('/usr/share/postgresql/16',runtime/'usr/share/postgresql/16',dirs_exist_ok=True)
url='https://packagecloud.io/timescale/timescaledb/ubuntu'
data=gzip.decompress(urllib.request.urlopen(url+'/dists/noble/main/binary-amd64/Packages.gz').read()).decode()
records=[dict(l.split(': ',1) for l in b.splitlines() if ': ' in l) for b in data.split('\n\n')]
proof=[]
for pkg in ['timescaledb-2-loader-postgresql-16','timescaledb-2-postgresql-16']:
 choices=[r for r in records if r.get('Package')==pkg and r.get('Version','').startswith('2.22.1~')]
 if not choices:raise RuntimeError('No se encontró el paquete fijado 2.22.1')
 r=choices[0];dest=runtime/(pkg+'.deb');urllib.request.urlretrieve(url+'/'+r['Filename'],dest)
 digest=hashlib.sha256(dest.read_bytes()).hexdigest()
 if digest!=r['SHA256']:raise RuntimeError('SHA-256 incorrecto')
 subprocess.run(['dpkg-deb','-x',str(dest),str(runtime)],check=True)
 proof.append({'paquete':pkg,'version':r['Version'],'sha256':digest,'url':url+'/'+r['Filename']})
(root/'evidencias/paquetes_motor.json').write_text(json.dumps(proof,indent=2))
(runtime/'listo').touch()
