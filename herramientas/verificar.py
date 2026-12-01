import os,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'app'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django;django.setup()
from django.db import connection
from gestion.models import Producto,Pedido,Partida,Lote
with connection.cursor() as c:
 c.execute("SELECT extversion FROM pg_extension WHERE extname='timescaledb'");version=c.fetchone()[0]
 c.execute('SELECT hypertable_name,num_chunks FROM timescaledb_information.hypertables');hypertables=c.fetchall()
 c.execute('SELECT sistema,accion,count(*) FROM eventos_tiempo GROUP BY sistema,accion ORDER BY 1,2');eventos=c.fetchall()
 c.execute("SELECT time_bucket('1 day',instante),count(*) FROM eventos_tiempo GROUP BY 1 ORDER BY 1");serie=[(str(d),n) for d,n in c.fetchall()]
assert version and any(t=='eventos_tiempo' for t,n in hypertables)
assert not Lote.objects.filter(disponible__lt=0).exists()
result={'motor':'TimescaleDB','version':version,'hypertables':hypertables,'eventos':eventos,'serie_diaria':serie,'productos':Producto.objects.count(),'pedidos':Pedido.objects.count(),'partidas':Partida.objects.count()}
(ROOT/'evidencias/motor.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print('Motor y hypertable verificados; evidencia sin credenciales en evidencias/motor.json')
