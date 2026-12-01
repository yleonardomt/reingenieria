import json,csv,io
from decimal import Decimal
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError,PermissionDenied
from django.db import transaction,connection,IntegrityError
from django.http import HttpResponse,JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import *
from . import services,sudoku
from .temporal import evento,serie

@login_required
def inicio(request):return render(request,'gestion/inicio.html')

@login_required
def ecoabrigo(request):
    productos=list(Producto.objects.all().order_by('codigo'))
    for p in productos:p.stock=services.stock(p);p.bajo=p.stock<=p.minimo
    pedidos=Pedido.objects.select_related('cliente','autor').order_by('-creado')
    if not request.user.is_staff:pedidos=pedidos.filter(autor=request.user)
    return render(request,'gestion/ecoabrigo.html',{'productos':productos,'pedidos':pedidos[:80],'clientes':Cliente.objects.all() if request.user.is_staff else Cliente.objects.filter(usuario=request.user),'proveedores':Proveedor.objects.all()})

@login_required
@require_POST
def pedido(request):
    try:
        lineas=[(int(k[2:]),int(v)) for k,v in request.POST.items() if k.startswith('p_') and v and int(v)>0]
        cliente=get_object_or_404(Cliente,pk=request.POST.get('cliente'))
        p=services.pedir(usuario=request.user,cliente=cliente,lineas=lineas,canal='INTERNO' if request.user.is_staff else 'WEB',descuento=request.POST.get('descuento','0'))
        messages.success(request,f'Pedido #{p.pk} registrado. Confirmar verificará el stock y cobrará una sola vez.')
    except (ValueError,ValidationError,IntegrityError) as e:messages.error(request,'Revise cantidades, cliente e importes. '+str(e)[:180])
    return redirect('ecoabrigo')

@login_required
@require_POST
def accion(request,pk):
    try:
        if request.POST.get('accion')=='confirmar':services.confirmar(usuario=request.user,pedido_id=pk,metodo=request.POST.get('metodo','FIFO'))
        else:services.cambiar_estado(usuario=request.user,pedido_id=pk,accion=request.POST.get('accion'))
        messages.success(request,'Pedido actualizado. La confirmación repetida no vuelve a descontar stock.')
    except ValidationError as e:messages.error(request,' '.join(e.messages))
    return redirect('ecoabrigo')

@login_required
@require_POST
def entrada(request):
    if not request.user.is_staff:raise PermissionDenied()
    try:
        services.entrada(usuario=request.user,producto=get_object_or_404(Producto,pk=request.POST.get('producto')),proveedor=get_object_or_404(Proveedor,pk=request.POST.get('proveedor')),factura=request.POST.get('factura','').strip(),cantidad=int(request.POST.get('cantidad','')),costo=request.POST.get('costo'))
        messages.success(request,'Compra y lote registrados.')
    except (ValueError,ValidationError,IntegrityError):messages.error(request,'Revise la cantidad, el costo y el número único de factura.')
    return redirect('ecoabrigo')

@login_required
def comprobante(request,pk):
    p=get_object_or_404(Pedido.objects.select_related('cliente'),pk=pk)
    if not request.user.is_staff and p.autor_id!=request.user.pk:raise PermissionDenied()
    if p.estado not in ['CONFIRMADO','ENTREGADO']:raise PermissionDenied('Confirme primero la venta.')
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import simpleSplit
    stream=io.BytesIO();pdf=canvas.Canvas(stream);pdf.setTitle(f'EcoAbrigo - comprobante {p.pk}')
    y=795
    for line in [f'ECOABRIGO - Comprobante interno #{p.pk}',f'Cliente: {p.cliente.nombre}',f'Canal: {p.canal} | Inventario: {p.metodo}', 'No es una factura fiscal.']+[f'{d.producto.nombre[:50]}: {d.cantidad} x Bs {d.precio}' for d in p.detalles.select_related('producto')]+[f'Descuento: Bs {p.descuento}',f'TOTAL: Bs {p.total}']:
        for wrapped in simpleSplit(line,'Helvetica',11,490):
            pdf.drawString(50,y,wrapped);y-=23
            if y<60:pdf.showPage();y=795
    pdf.save();return HttpResponse(stream.getvalue(),content_type='application/pdf')

@login_required
def temporal(request):
    if not request.user.is_staff:raise PermissionDenied()
    sistema=request.GET.get('sistema','ecoabrigo')
    if sistema not in ['ecoabrigo','sudoku']:sistema='ecoabrigo'
    rows=serie(sistema)
    with connection.cursor() as c:
        c.execute("SELECT extversion FROM pg_extension WHERE extname='timescaledb'");version=c.fetchone()[0]
        c.execute('SELECT hypertable_name,num_chunks FROM timescaledb_information.hypertables');hypertables=c.fetchall()
    if request.GET.get('csv'):
        out=io.StringIO();w=csv.writer(out);w.writerow(['dia','accion','eventos','cantidad','importe']);w.writerows(rows)
        response=HttpResponse(out.getvalue(),content_type='text/csv; charset=utf-8');response['Content-Disposition']='attachment; filename=serie-temporal.csv';return response
    return render(request,'gestion/temporal.html',{'rows':rows,'sistema':sistema,'version':version,'hypertables':hypertables})

@login_required
def partidas(request):return render(request,'gestion/partidas.html',{'partidas':Partida.objects.filter(usuario=request.user).order_by('-actualizado')})

@login_required
@require_POST
def nueva(request):
    with transaction.atomic():
        p=Partida.objects.create(usuario=request.user,nombre='Partida '+timezone.localtime().strftime('%d/%m %H:%M'),inicial=sudoku.EJEMPLO,tablero=sudoku.EJEMPLO)
        evento('sudoku','CREAR',request.user,p.pk)
    return redirect('juego',pk=p.pk)

@login_required
def juego(request,pk):
    p=get_object_or_404(Partida,pk=pk,usuario=request.user)
    if request.method=='POST':
        try:
            with transaction.atomic():
                p=Partida.objects.select_for_update().get(pk=p.pk)
                if request.POST.get('version')!=p.actualizado.isoformat():raise ValueError('La partida cambió en otra pestaña. Recargue antes de guardar.')
                b=[[int(request.POST.get(f'c_{r}_{c}','0') or 0) for c in range(9)] for r in range(9)]
                sudoku.validar(b)
                if any(p.inicial[r][c] and b[r][c]!=p.inicial[r][c] for r in range(9) for c in range(9)):raise ValueError('No cambie las pistas originales.')
                accion=request.POST.get('accion','guardar')
                if accion in ['resolver','pista']:
                    sol=sudoku.resolver(b)
                    if sol is None:raise ValueError('Este tablero no tiene solución.')
                    if accion=='resolver':b=sol
                    else:
                        vacias=[(r,c) for r in range(9) for c in range(9) if b[r][c]==0]
                        if vacias:r,c=vacias[0];b[r][c]=sol[r][c]
                elif accion not in ['guardar','validar']:raise ValueError('Acción inválida.')
                p.tablero=b;p.save();evento('sudoku',accion.upper(),request.user,p.pk,cantidad=sum(bool(n) for row in b for n in row))
                messages.success(request,'Tablero válido y guardado.' if accion!='resolver' else 'Sudoku resuelto con backtracking.')
            return redirect('juego',pk=p.pk)
        except (ValueError,TypeError) as e:messages.error(request,str(e))
    filas=[[(r,c,p.tablero[r][c],bool(p.inicial[r][c])) for c in range(9)] for r in range(9)]
    return render(request,'gestion/juego.html',{'partida':p,'filas':filas})

@login_required
def exportar(request,pk):
    p=get_object_or_404(Partida,pk=pk,usuario=request.user)
    response=JsonResponse({'formato':'wara-sudoku-v1','nombre':p.nombre,'inicial':p.inicial,'tablero':p.tablero})
    response['Content-Disposition']='attachment; filename=sudoku.json';return response

@login_required
@require_POST
def importar(request):
    try:
        archivo=request.FILES.get('archivo')
        if not archivo or archivo.size>20000:raise ValueError('Adjunte un JSON de hasta 20 KB.')
        data=json.loads(archivo.read());sudoku.validar(data['inicial']);sudoku.validar(data['tablero'])
        if data.get('formato')!='wara-sudoku-v1':raise ValueError('Formato desconocido.')
        if any(data['inicial'][r][c] and data['inicial'][r][c]!=data['tablero'][r][c] for r in range(9) for c in range(9)):raise ValueError('Las pistas no coinciden.')
        if sudoku.resolver(data['tablero']) is None:raise ValueError('El tablero no tiene solución.')
        with transaction.atomic():
            p=Partida.objects.create(usuario=request.user,nombre=str(data.get('nombre','Importada'))[:100],inicial=data['inicial'],tablero=data['tablero'])
            evento('sudoku','CARGAR',request.user,p.pk)
        return redirect('juego',pk=p.pk)
    except (ValueError,KeyError,TypeError):messages.error(request,'Archivo inválido: revise formato, pistas y solución.');return redirect('partidas')
