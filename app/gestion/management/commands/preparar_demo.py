from django.core.management.base import BaseCommand
from django.contrib.auth.models import User,Group
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from pathlib import Path
from django.conf import settings
import json,secrets
from gestion.models import *
from gestion.services import entrada,pedir,confirmar
from gestion.temporal import evento
from gestion.sudoku import EJEMPLO

class Command(BaseCommand):
 help='Carga idempotente de datos ficticios; no cambia contraseñas existentes.'
 @transaction.atomic
 def handle(self,*args,**kwargs):
  path=settings.PRIVATE/'accesos.json';creds=json.loads(path.read_text()) if path.exists() else {}
  for name,staff,superuser in [('demo_admin',True,True),('demo_ventas',True,False),('demo_cliente',False,False)]:
   user,new=User.objects.get_or_create(username=name,defaults={'is_staff':staff,'is_superuser':superuser})
   if new:
    password=secrets.token_urlsafe(12)+'7!';user.set_password(password);user.save();creds[name]=password
  path.write_text(json.dumps(creds,indent=2));path.chmod(0o600)
  admin=User.objects.get(username='demo_admin');cliente_user=User.objects.get(username='demo_cliente')
  proveedor,_=Proveedor.objects.get_or_create(nombre='Importadora de Corea (demo)',defaults={'contacto':'Datos ficticios'})
  cliente,_=Cliente.objects.get_or_create(documento='DEMO-001',defaults={'nombre':'Wara · Cliente de demostración','usuario':cliente_user})
  mayorista,_=Cliente.objects.get_or_create(documento='DEMO-002',defaults={'nombre':'Tienda de invierno (demo)','tipo':'MAYORISTA'})
  for i,(nombre,precio) in enumerate([('Abrigo térmico',250),('Chamarra impermeable',320),('Bufanda tejida',45),('Guantes de lana',35),('Gorro de invierno',55),('Chaleco acolchado',180)],1):
   p,new=Producto.objects.get_or_create(codigo=f'ECO-{i:03}',defaults={'nombre':nombre,'talla':['M','L','Única'][i%3],'color':['Azul','Crema','Gris'][i%3],'precio':precio,'minimo':10 if i==6 else 5})
   if new:
    for j in range(2):
     lote=entrada(usuario=admin,producto=p,proveedor=proveedor,factura=f'DEMO-{i}-{j}',cantidad=4 if i==6 else 20,costo=precio*.6)
     lote.ingresado=timezone.now()-timedelta(days=20-j*10);lote.save()
  if not Pedido.objects.exists():
   for dia in range(1,15):
    p=Producto.objects.get(codigo=f'ECO-{dia%5+1:03}')
    pedido=pedir(usuario=admin,cliente=cliente if dia%2 else mayorista,lineas=[(p.pk,1)],canal='INTERNO')
    confirmar(usuario=admin,pedido_id=pedido.pk,metodo='FIFO' if dia%2 else 'LIFO')
    # Desplazar TODOS los eventos del pedido de muestra manteniendo su secuencia.
    from django.db import connection
    with connection.cursor() as c:
     c.execute("DELETE FROM eventos_tiempo WHERE referencia=%s AND accion IN ('PEDIDO','VENTA','SALIDA') RETURNING instante,id,sistema,accion,usuario_id,referencia,cantidad,importe,datos",[str(pedido.pk)])
     rows=c.fetchall()
     for row in rows:
      row=list(row);row[0]-=timedelta(days=dia);row[-1]=json.dumps(row[-1])
      c.execute('INSERT INTO eventos_tiempo VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb)',row)
   pedir(usuario=cliente_user,cliente=cliente,lineas=[(Producto.objects.first().pk,2)],canal='WEB')
  for user in User.objects.filter(username__startswith='demo_'):
   if not Partida.objects.filter(usuario=user).exists():
    p=Partida.objects.create(usuario=user,nombre='Sudoku de ejemplo',inicial=EJEMPLO,tablero=EJEMPLO)
    evento('sudoku','CREAR',user,p.pk)
  self.stdout.write(self.style.SUCCESS(f'Demo lista: {Producto.objects.count()} productos, {Pedido.objects.count()} pedidos, {Partida.objects.count()} partidas.'))
