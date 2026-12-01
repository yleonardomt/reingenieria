from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from django.test import TransactionTestCase,override_settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError,PermissionDenied
from django.db import connection,close_old_connections,transaction
from django.urls import reverse
from .models import *
from .services import *
from . import sudoku

@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class FlujoTests(TransactionTestCase):
 def _fixture_teardown(self):
  # La hypertable creada por SQL no está en el registro de modelos Django.
  # TRUNCATE CASCADE incluye sus chunks y permite limpiar la base de prueba.
  from django.core.management import call_command
  call_command('flush',verbosity=0,interactive=False,allow_cascade=True)
 def setUp(self):
  # Tabla SQL fuera del estado ORM: limpiar explícitamente antes de cada caso.
  with connection.cursor() as c:c.execute('DELETE FROM eventos_tiempo')
  self.admin=User.objects.create_user('admin',is_staff=True)
  self.user=User.objects.create_user('cliente')
  self.cliente=Cliente.objects.create(nombre='Cliente',documento='1',usuario=self.user)
  self.proveedor=Proveedor.objects.create(nombre='Proveedor')
  self.producto=Producto.objects.create(codigo='AB',nombre='Abrigo',talla='M',color='Gris',precio=100)
  self.l1=entrada(usuario=self.admin,producto=self.producto,proveedor=self.proveedor,factura='F1',cantidad=3,costo=50)
  self.l2=entrada(usuario=self.admin,producto=self.producto,proveedor=self.proveedor,factura='F2',cantidad=3,costo=60)
 def nuevo(self,n=2):return pedir(usuario=self.admin,cliente=self.cliente,lineas=[(self.producto.pk,n)],canal='INTERNO')
 def test_fifo_consumo_y_total(self):
  p=self.nuevo(4);confirmar(usuario=self.admin,pedido_id=p.pk)
  self.l1.refresh_from_db();self.l2.refresh_from_db()
  self.assertEqual((self.l1.disponible,self.l2.disponible),(0,2));self.assertEqual(p.total,Decimal('400'))
 def test_lifo(self):
  p=self.nuevo();confirmar(usuario=self.admin,pedido_id=p.pk,metodo='LIFO')
  self.l1.refresh_from_db();self.l2.refresh_from_db();self.assertEqual((self.l1.disponible,self.l2.disponible),(3,1))
 def test_confirmar_repetido_no_duplica(self):
  p=self.nuevo();confirmar(usuario=self.admin,pedido_id=p.pk);confirmar(usuario=self.admin,pedido_id=p.pk)
  self.assertEqual(stock(self.producto),4)
  with connection.cursor() as c:c.execute("SELECT count(*) FROM eventos_tiempo WHERE accion='VENTA'");self.assertEqual(c.fetchone()[0],1)
 def test_stock_insuficiente_revierte(self):
  p=self.nuevo(7)
  with self.assertRaises(ValidationError):confirmar(usuario=self.admin,pedido_id=p.pk)
  self.assertEqual(stock(self.producto),6);self.assertFalse(Consumo.objects.exists())
 def test_canales_comparten_precio(self):
  interno=self.nuevo()
  web=pedir(usuario=self.user,cliente=self.cliente,lineas=[(self.producto.pk,2)],canal='WEB')
  self.assertEqual(interno.total,web.total)
 def test_descuentos_y_cantidades_invalidos(self):
  for n in [0,-1,True]:
   with self.assertRaises(ValidationError):self.nuevo(n)
  for d in ['NaN','Infinity','-1','99999']:
   with self.assertRaises(ValidationError):pedir(usuario=self.admin,cliente=self.cliente,lineas=[(self.producto.pk,1)],canal='INTERNO',descuento=d)
 def test_cliente_no_confirma(self):
  with self.assertRaises(PermissionDenied):confirmar(usuario=self.user,pedido_id=self.nuevo().pk)
 def test_rollback_evento_y_lote(self):
  with self.assertRaises(RuntimeError):
   with transaction.atomic():
    entrada(usuario=self.admin,producto=self.producto,proveedor=self.proveedor,factura='ROLL',cantidad=10,costo=5)
    raise RuntimeError()
  self.assertEqual(stock(self.producto),6)
  with connection.cursor() as c:c.execute("SELECT count(*) FROM eventos_tiempo WHERE accion='ENTRADA'");self.assertEqual(c.fetchone()[0],2)
 def test_concurrencia_no_sobrevende(self):
  pedidos=[self.nuevo(4),self.nuevo(4)];pk=self.admin.pk
  def confirmar_hilo(pid):
   close_old_connections()
   try:confirmar(usuario=User.objects.get(pk=pk),pedido_id=pid);return True
   except ValidationError:return False
   finally:close_old_connections()
  with ThreadPoolExecutor(max_workers=2) as pool:r=list(pool.map(confirmar_hilo,[p.pk for p in pedidos]))
  self.assertEqual(sum(r),1);self.assertEqual(stock(self.producto),2)
 def test_series_y_pdf(self):
  p=self.nuevo();confirmar(usuario=self.admin,pedido_id=p.pk)
  self.client.force_login(self.admin)
  self.assertEqual(self.client.get('/series/').status_code,200)
  self.assertTrue(self.client.get(reverse('comprobante',args=[p.pk])).content.startswith(b'%PDF'))
  self.assertEqual(self.client.get('/series/?csv=1').status_code,200)
  self.client.force_login(self.user);self.assertEqual(self.client.get('/series/').status_code,403)
 def test_hypertable_real(self):
  with connection.cursor() as c:c.execute("SELECT count(*) FROM timescaledb_information.hypertables WHERE hypertable_name='eventos_tiempo'");self.assertEqual(c.fetchone()[0],1)
 def test_sudoku_solucion_y_no_muta_original(self):
  original=[r[:] for r in sudoku.EJEMPLO];sol=sudoku.resolver(original)
  self.assertTrue(all(all(r) for r in sol));self.assertTrue(sudoku.validar(sol));self.assertEqual(original,sudoku.EJEMPLO)
 def test_sudoku_duplicado_y_tipo_invalido(self):
  for b in [[],[[True]*9]*9,[[1]*9]*9]:
   with self.assertRaises(ValueError):sudoku.validar(b)
 def test_guardar_cargar_y_aislamiento(self):
  self.client.force_login(self.user);self.client.post('/sudoku/nueva/')
  p=Partida.objects.get(usuario=self.user);r=self.client.get(reverse('exportar',args=[p.pk]));self.assertEqual(r.status_code,200)
  from django.core.files.uploadedfile import SimpleUploadedFile
  self.assertEqual(self.client.post('/sudoku/importar/',{'archivo':SimpleUploadedFile('s.json',r.content)}).status_code,302)
  self.assertEqual(Partida.objects.filter(usuario=self.user).count(),2)
  self.client.force_login(self.admin);self.assertEqual(self.client.get(reverse('juego',args=[p.pk])).status_code,404)
 def test_auto_resolver_por_formulario(self):
  self.client.force_login(self.user);self.client.post('/sudoku/nueva/');p=Partida.objects.get(usuario=self.user)
  data={f'c_{r}_{c}':str(p.tablero[r][c]) for r in range(9) for c in range(9)};data.update(accion='resolver',version=p.actualizado.isoformat())
  self.assertEqual(self.client.post(reverse('juego',args=[p.pk]),data).status_code,302)
  p.refresh_from_db();self.assertTrue(all(all(r) for r in p.tablero))
 def test_version_antigua_no_sobrescribe(self):
  self.client.force_login(self.user);self.client.post('/sudoku/nueva/');p=Partida.objects.get(usuario=self.user)
  self.client.post(reverse('juego',args=[p.pk]),{'version':'antigua','accion':'resolver'})
  p.refresh_from_db();self.assertEqual(p.tablero,sudoku.EJEMPLO)
