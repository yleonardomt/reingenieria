from django.contrib import admin
from .models import *
for model in [Proveedor,Cliente,Producto,Compra,Lote,Pedido,Detalle,Consumo,Partida]:admin.site.register(model)
