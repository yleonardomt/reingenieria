"""Eventos atómicos en la MISMA base principal TimescaleDB."""
import json,uuid
from django.db import connection
from django.utils import timezone

def evento(sistema,accion,usuario=None,referencia='',cantidad=0,importe=0,datos=None,instante=None):
    with connection.cursor() as c:
        c.execute('INSERT INTO eventos_tiempo(instante,id,sistema,accion,usuario_id,referencia,cantidad,importe,datos) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb)',[instante or timezone.now(),uuid.uuid4(),sistema,accion,getattr(usuario,'pk',None),str(referencia),cantidad,importe,json.dumps(datos or {})])

def serie(sistema,dias=30):
    with connection.cursor() as c:
        c.execute("SELECT time_bucket('1 day',instante,'America/La_Paz') AS dia,accion,count(*),sum(cantidad),sum(importe) FROM eventos_tiempo WHERE sistema=%s AND instante>=now()-(%s * interval '1 day') GROUP BY dia,accion ORDER BY dia DESC,accion",[sistema,dias])
        return c.fetchall()
