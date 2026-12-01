from django.db import models
from django.conf import settings
import uuid

class Proveedor(models.Model):
    nombre=models.CharField(max_length=120,unique=True)
    contacto=models.CharField(max_length=160,blank=True)
    def __str__(self):return self.nombre
class Cliente(models.Model):
    nombre=models.CharField(max_length=120)
    documento=models.CharField(max_length=40,unique=True)
    tipo=models.CharField(max_length=12,choices=[('MINORISTA','Minorista'),('MAYORISTA','Mayorista')],default='MINORISTA')
    usuario=models.OneToOneField(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    def __str__(self):return self.nombre
class Producto(models.Model):
    codigo=models.CharField(max_length=30,unique=True)
    nombre=models.CharField(max_length=120)
    talla=models.CharField(max_length=15)
    color=models.CharField(max_length=30)
    genero=models.CharField(max_length=30,default='Unisex')
    precio=models.DecimalField(max_digits=12,decimal_places=2)
    minimo=models.PositiveIntegerField(default=5)
    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(precio__gt=0),name='precio_positivo_wara')]
    def __str__(self):return f'{self.codigo} · {self.nombre} · {self.talla} · {self.color}'
class Compra(models.Model):
    proveedor=models.ForeignKey(Proveedor,on_delete=models.PROTECT)
    factura=models.CharField(max_length=70,unique=True)
    creado=models.DateTimeField(auto_now_add=True)
class Lote(models.Model):
    producto=models.ForeignKey(Producto,on_delete=models.PROTECT,related_name='lotes')
    compra=models.ForeignKey(Compra,on_delete=models.PROTECT)
    ingresado=models.DateTimeField()
    inicial=models.PositiveIntegerField()
    disponible=models.PositiveIntegerField()
    costo=models.DecimalField(max_digits=12,decimal_places=2)
    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(disponible__lte=models.F('inicial')),name='lote_no_excede_inicial')]
class Pedido(models.Model):
    clave=models.UUIDField(default=uuid.uuid4,unique=True)
    cliente=models.ForeignKey(Cliente,on_delete=models.PROTECT)
    autor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    canal=models.CharField(max_length=10,choices=[('WEB','Web'),('INTERNO','Interno')])
    estado=models.CharField(max_length=12,default='PENDIENTE')
    creado=models.DateTimeField(auto_now_add=True)
    total=models.DecimalField(max_digits=14,decimal_places=2)
    descuento=models.DecimalField(max_digits=14,decimal_places=2,default=0)
    metodo=models.CharField(max_length=4,default='FIFO')
class Detalle(models.Model):
    pedido=models.ForeignKey(Pedido,on_delete=models.CASCADE,related_name='detalles')
    producto=models.ForeignKey(Producto,on_delete=models.PROTECT)
    cantidad=models.PositiveIntegerField()
    precio=models.DecimalField(max_digits=12,decimal_places=2)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['pedido','producto'],name='linea_unica_wara'),models.CheckConstraint(condition=models.Q(cantidad__gt=0),name='cantidad_positiva_wara')]
class Consumo(models.Model):
    detalle=models.ForeignKey(Detalle,on_delete=models.PROTECT)
    lote=models.ForeignKey(Lote,on_delete=models.PROTECT)
    cantidad=models.PositiveIntegerField()
class Partida(models.Model):
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    nombre=models.CharField(max_length=100)
    inicial=models.JSONField()
    tablero=models.JSONField()
    creado=models.DateTimeField(auto_now_add=True)
    actualizado=models.DateTimeField(auto_now=True)
