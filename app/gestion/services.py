from decimal import Decimal,InvalidOperation
from collections import Counter
from django.db import transaction
from django.db.models import Sum
from django.core.exceptions import ValidationError,PermissionDenied
from django.utils import timezone
from .models import *
from .temporal import evento

def dinero(n):
    try:
        d=Decimal(str(n))
        if not d.is_finite() or d<0 or d>=Decimal('100000000000'):raise ValueError()
        return d.quantize(Decimal('.01'))
    except (InvalidOperation,ValueError,TypeError):raise ValidationError('Importe inválido.')

def stock(producto):return producto.lotes.aggregate(s=Sum('disponible'))['s'] or 0

@transaction.atomic
def entrada(*,usuario,producto,proveedor,factura,cantidad,costo):
    if not usuario.is_staff:raise PermissionDenied()
    if type(cantidad)!=int or not 0<cantidad<=1000000:raise ValidationError('Cantidad inválida.')
    if not factura or len(factura)>70:raise ValidationError('La factura es obligatoria y tiene hasta 70 caracteres.')
    compra=Compra.objects.create(proveedor=proveedor,factura=factura)
    lote=Lote.objects.create(producto=producto,compra=compra,ingresado=timezone.now(),inicial=cantidad,disponible=cantidad,costo=dinero(costo))
    evento('ecoabrigo','ENTRADA',usuario,lote.pk,cantidad,datos={'producto':producto.pk})
    return lote

@transaction.atomic
def pedir(*,usuario,cliente,lineas,canal,descuento=0):
    if canal not in ['WEB','INTERNO']:raise ValidationError('Canal inválido.')
    if canal=='INTERNO' and not usuario.is_staff:raise PermissionDenied()
    if not usuario.is_staff and cliente.usuario_id!=usuario.pk:raise PermissionDenied()
    cantidades=Counter()
    for pk,n in lineas:
        if type(n)!=int or not 0<n<=1000000:raise ValidationError('Cantidad inválida.')
        cantidades[int(pk)]+=n
    if not cantidades:raise ValidationError('Agregue al menos un producto.')
    productos=list(Producto.objects.filter(pk__in=cantidades).order_by('pk'))
    if len(productos)!=len(cantidades):raise ValidationError('Producto inexistente.')
    subtotal=sum((p.precio*cantidades[p.pk] for p in productos),Decimal(0));descuento=dinero(descuento)
    if descuento>subtotal or (descuento and not usuario.is_staff):raise ValidationError('Descuento no autorizado o mayor al subtotal.')
    total=dinero(subtotal-descuento)
    pedido=Pedido.objects.create(cliente=cliente,autor=usuario,canal=canal,total=total,descuento=descuento)
    Detalle.objects.bulk_create([Detalle(pedido=pedido,producto=p,cantidad=cantidades[p.pk],precio=p.precio) for p in productos])
    evento('ecoabrigo','PEDIDO',usuario,pedido.pk,importe=total)
    return pedido

@transaction.atomic
def confirmar(*,usuario,pedido_id,metodo='FIFO'):
    if not usuario.is_staff:raise PermissionDenied()
    if metodo not in ['FIFO','LIFO']:raise ValidationError('Método inválido.')
    pedido=Pedido.objects.select_for_update().get(pk=pedido_id)
    if pedido.estado in ['CONFIRMADO','ENTREGADO']:return pedido
    if pedido.estado!='PENDIENTE':raise ValidationError('El pedido no puede confirmarse.')
    for detalle in pedido.detalles.order_by('producto_id'):
        Producto.objects.select_for_update().get(pk=detalle.producto_id)
        lotes=list(Lote.objects.select_for_update().filter(producto_id=detalle.producto_id,disponible__gt=0).order_by('ingresado','pk'))
        if metodo=='LIFO':lotes.reverse()
        if sum(l.disponible for l in lotes)<detalle.cantidad:raise ValidationError('Stock insuficiente. No se modificó la venta.')
        faltan=detalle.cantidad
        for lote in lotes:
            n=min(faltan,lote.disponible)
            if not n:break
            lote.disponible-=n;lote.save(update_fields=['disponible']);faltan-=n
            Consumo.objects.create(detalle=detalle,lote=lote,cantidad=n)
            evento('ecoabrigo','SALIDA',usuario,pedido.pk,-n,datos={'lote':lote.pk,'producto':detalle.producto_id,'metodo':metodo})
    pedido.estado='CONFIRMADO';pedido.metodo=metodo;pedido.save()
    evento('ecoabrigo','VENTA',usuario,pedido.pk,importe=pedido.total)
    return pedido

@transaction.atomic
def cambiar_estado(*,usuario,pedido_id,accion):
    if not usuario.is_staff:raise PermissionDenied()
    p=Pedido.objects.select_for_update().get(pk=pedido_id)
    estado={'entregar':('CONFIRMADO','ENTREGADO'),'cancelar':('PENDIENTE','CANCELADO')}.get(accion)
    if not estado or p.estado!=estado[0]:raise ValidationError('Transición de estado inválida.')
    p.estado=estado[1];p.save();evento('ecoabrigo',p.estado,usuario,p.pk)
