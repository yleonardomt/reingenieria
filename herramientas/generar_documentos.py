from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from PIL import Image as PIL
ROOT=Path(__file__).resolve().parents[1];EV=ROOT/'evidencias'
for name,file in [('DV','DejaVuSans.ttf'),('DVB','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DVB',italic='DV',boldItalic='DVB')
styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='BodyW',fontName='DV',fontSize=10.4,leading=16,spaceAfter=13,textColor='#183a39'));styles.add(ParagraphStyle(name='TitleW',fontName='DVB',fontSize=26,leading=32,spaceAfter=22,textColor='#163e3c'));styles.add(ParagraphStyle(name='SmallW',fontName='DV',fontSize=9,leading=14,spaceAfter=12,textColor='#5e7469'))
def para(t,style='BodyW'):return Paragraph(t,styles[style])
sections=[
('Reingeniería de EcoAbrigo y Pascal Sudoku',[
'Wara Rossy Fernandez Huanca y Ariana Yeimy Portillo Aguilar.<br/>Docente: Ing. Goyochea Hannover Eliana.<br/>Ingeniería de Sistemas · Reingeniería de Sistemas y Procesos.<br/>La Paz · 1 de diciembre de 2026.',
'Se implementó un portal con TimescaleDB como base principal, un flujo de ventas común con lotes FIFO/LIFO y un Sudoku con persistencia y solución real. También se implementó una versión Pascal de consola separada en unidades.',
'Esta entrega incluye código ejecutable, script de inicio, datos ficticios, pruebas, evidencias y presentación. Los originales se conservan como referencia. No se reemplazó ni migró una base de producción.',
'Lectura recomendada: diagnóstico → diseño → código → prueba → evidencia. Las cifras y tiempos estimados del plan son metas pendientes de piloto, no beneficios medidos.']),
('1. Diagnóstico y relación con los documentos',[
'Se revisó también Reingenieria_PascalSudoku_4_Fases (1) (2).docx, que añade el menú y la clasificación de procesos. Se revisaron tareasgoyo.docx y RESALTADO_PLAN_PROCESOS_ECOABRIGO.docx para EcoAbrigo, y pascal (1).docx y Reingenieria_PascalSudoku_4_Fases.docx para Sudoku. Se clonaron los repositorios indicados y se guardó un inventario de commits y hashes en evidencias/origenes.json.',
'EcoAbrigo: los documentos describen PHP y SQL Server con responsabilidades mezcladas, credenciales fijas, usuarios en tablas distintas, ventas duplicadas y ausencia de inventario por lote. El rediseño implementa capas, identidad única y un servicio común de ventas.',
'Sudoku: el código original es monolítico y no implementa guardado, carga ni un solucionador completo. El rediseño separa tablero, solución, persistencia y vista; añade un backtracking real y valida filas, columnas y bloques.',
'La interfaz web se reimplementó en Django. Esta decisión difiere de mantener PHP en EcoAbrigo y se declara para revisión docente. No se afirma que se hayan completado los controladores PHP originales. El Sudoku Pascal nativo también se entrega, para conservar la implementación solicitada en ese lenguaje.']),
('2. Arquitectura y base de series temporales',[
'El navegador accede a vistas Django y plantillas. Las reglas se concentran en app/gestion/services.py; los modelos en models.py; el solucionador en sudoku.py. Django mantiene un solo modelo de usuarios con hashes de contraseña y permisos por rol.',
'TimescaleDB 2.22.1, extensión de PostgreSQL 16, es el motor principal del portal. En esa misma base se almacenan usuarios, clientes, proveedores, compras, lotes, pedidos y partidas. Los maestros usan tablas relacionales ordinarias; los eventos usan una hypertable temporal real.',
'eventos_tiempo se particiona por instante en intervalos de siete días. La clave primaria incluye el instante y un UUID. Los eventos y el cambio operacional se confirman dentro de una misma transacción, de modo que un fallo no deja un ingreso o salida sin su operación.',
'Los reportes ejecutan time_bucket para agrupar por día y acción. Solo VENTA es ingreso confirmado: PEDIDO no se suma como cobro. El panel muestra la versión de la extensión y los chunks reportados por timescaledb_information.hypertables.',
'El instalador local copia PostgreSQL 16 a .runtime y descarga los paquetes TimescaleDB fijados; verifica SHA-256 del índice oficial. No requiere sudo para ejecutar el motor. El acceso habitual es un socket Unix privado; no se expone un PostgreSQL con autenticación trust por TCP.']),
('3. EcoAbrigo: flujo implementado',[
'Una cuenta cliente consulta el catálogo y crea un pedido web; una cuenta de ventas puede registrar una operación interna. Ambos canales llaman al mismo servicio pedir, que usa el precio del catálogo y guarda el precio de la línea. Solo el personal autorizado puede aplicar descuentos.',
'El pedido pendiente no reserva stock. La confirmación comprueba las existencias con bloqueo de filas y una transacción. FIFO consume primero los lotes de ingreso más antiguo; LIFO, los más recientes. Consumo conserva qué cantidad salió de cada lote.',
'Las existencias se derivan de los lotes: no hay un segundo contador que pueda desincronizarse. Ante stock insuficiente se revierte toda la confirmación. Repetir una confirmación ya realizada no vuelve a descontar ni registra otro ingreso.',
'El personal registra compras y lotes por proveedor, factura única y costo. La pantalla resalta stock bajo. Los pedidos pasan de PENDIENTE a CONFIRMADO y ENTREGADO; cancelar solo es posible antes de confirmar.',
'El comprobante PDF contiene líneas, descuento y total. Es un comprobante interno, no una factura fiscal. El panel temporal ofrece CSV y cierre por día. La muestra inicial contiene seis productos, dos lotes por producto, catorce ventas confirmadas, un pedido web pendiente y tres cuentas demo.']),
('4. Sudoku: Pascal y portal',[
'La versión Pascal se divide en tablero.pas, solucion.pas, persistencia.pas y vista.pas, con un programa principal sudoku.pas. Se compiló y ejecutó con Free Pascal 3.2.2. No utiliza Crt ni GoToXY. El menú permite editar, crear tablero vacío, guardar, cargar y resolver.',
'La versión nativa guarda una matriz de 81 enteros en un archivo de texto. Cargar valida antes de reemplazar el tablero en memoria. El solucionador trabaja sobre una copia y solo publica el resultado si encuentra solución.',
'El portal añade partidas por usuario, pistas fijas, guardado, una pista, auto-resolución y exportación/importación JSON. Su backtracking usa la celda con menos candidatos para reducir la búsqueda. Las casillas sombreadas no pueden modificarse. Un formulario antiguo se rechaza para no sobrescribir otra edición.',
'Las partidas del portal se guardan en TimescaleDB y cada acción genera un evento temporal. El ejecutable Pascal usa archivos y NO se presenta como cliente de TimescaleDB. La extensión web es una implementación adicional documentada.',
'El algoritmo devuelve una solución válida; no demuestra unicidad ni genera niveles de dificultad. Los formatos propios son explícitos: no había partidas antiguas guardadas que convertir en el programa de origen.']),
('5. Evidencia de EcoAbrigo',[
'La captura muestra el catálogo, existencias y acceso al proceso unificado de pedido. Los datos son ficticios. El inventario disponible procede de la suma de los lotes.','@ecoabrigo.png',
'Ruta: http://127.0.0.1:8010/ecoabrigo/. Las cuentas de cliente solo consultan sus pedidos. El personal confirma ventas y registra compras. El administrador mantiene maestros y usuarios en /admin/.']),
('6. Evidencia de Sudoku',[
'La captura se obtuvo después de auto-resolver el ejemplo desde el navegador y guardar la solución en la base.','@sudoku-resuelto.png',
'La ejecución de consola Pascal también produjo un tablero válido. Su salida está en evidencias/pascal-ejecucion.txt. La web fue revisada a 390 px sin desbordamiento horizontal.']),
('7. Evidencia temporal y validación',[
'La extensión y la hypertable se verificaron en una instancia real, no mediante dobles de prueba. evidencias/motor.json registra motor, versión, chunks, eventos y agrupaciones temporales.','@series.png',
'16 pruebas aprobadas: FIFO, LIFO, confirmación repetida, stock insuficiente, ambos canales, descuentos y cantidades, roles, rollback de lote y evento, sobreventa concurrente, PDF y CSV, hypertable, solucionador, entradas inválidas, importación/exportación, auto-resolver desde formulario y versión antigua.',
'La prueba concurrente crea stock total 6 y dos pedidos de 4: solo una venta se confirma y quedan 2. Las pruebas usan una base separada test_wara y no alteran la demo. La limpieza incluye explícitamente la hypertable creada mediante SQL.',
'Ingreso y cuatro pantallas respondieron HTTP 200. No se registraron errores JavaScript. Los resultados están en evidencias/pruebas.txt y navegador.json. Estas verificaciones no sustituyen una prueba de carga o auditoría de seguridad.']),
('8. Inicio, credenciales y demostración',[
'Ejecute ./iniciar.sh desde wara. Elija 1 EcoAbrigo, 2 Sudoku o 3 ambos. El script aplica migraciones, prepara la muestra idempotente y muestra las contraseñas de demo_admin, demo_ventas y demo_cliente. Los accesos se guardan localmente en .datos/accesos.json y no se publican.',
'Abra http://127.0.0.1:8010/. Mantenga la terminal activa; Ctrl+C detiene la web. En WSL, el script muestra también la dirección IP alternativa. El motor sigue activo para el próximo inicio; el README indica cómo detenerlo y respaldarlo.',
'Guion: entre como cliente y registre un pedido; como personal, confirme usando FIFO o LIFO; descargue el comprobante; revise stock y series temporales. Después cree una partida, solicite una pista, guarde, descargue, cargue y auto-resuelva. Muestre también las unidades Pascal.',
'Requisitos comprobados: Linux/WSL Ubuntu 24.04 amd64, Python 3.12, uv y PostgreSQL 16. Free Pascal es necesario solo para la consola nativa. La primera instalación descarga paquetes y requiere internet. El inicio normal no borra datos ni cambia las contraseñas.']),
('9. Migración, límites y fuentes',[
'Los originales y backups de SQL Server se conservaron sin modificaciones. NO se restauraron ni importaron los datos históricos reales. La demo es sintética. Para producción se requiere exportación controlada desde SQL Server, conciliación de cuentas y totales, política de contraseñas y lotes de apertura respaldados por conteo físico.',
'El plan propone mantener PHP/SQL Server; el portal cambia a Django/TimescaleDB. El Pascal nativo conserva persistencia de archivos; la web incorpora el motor temporal. Estos cambios deben explicarse a la docente y no presentarse como una migración automática del original.',
'Pendientes: piloto, capacitación, medición de tiempos/stock, normalización completa de clasificaciones, importación histórica, pagos externos, facturación fiscal y despliegue HTTPS. Los porcentajes del plan son objetivos pendientes, no resultados.',
'Fuentes primarias:<br/><link href="https://github.com/timescale/timescaledb">TimescaleDB: arquitectura e hypertables</link><br/><link href="https://github.com/timescale/docs/tree/latest/self-hosted/install">TimescaleDB: instalación</link><br/><link href="https://docs.djangoproject.com/en/5.2/topics/db/transactions/">Django: transacciones</link><br/><link href="https://github.com/YHONATAN-LEONARDO/servidor">EcoAbrigo original</link><br/><link href="https://github.com/ewalldinho/pascal-sudoku">Sudoku original</link>',
'El repositorio público excluye credenciales, bases, backups y clones que contienen datos heredados. El README y ALCANCE_Y_MIGRACION.md detallan las decisiones, instalación y mantenimiento.'])]
story=[]
for title,items in sections:
 if story:story.append(PageBreak())
 story.append(para(title,'TitleW'))
 for item in items:
  if item.startswith('@'):
   path=EV/item[1:];w,h=PIL.open(path).size;story.extend([Image(str(path),width=490,height=490*h/w),Spacer(1,14)])
  else:story.append(para(item))
def footer(c,doc):
 c.setFont('DV',8);c.setFillColor(colors.HexColor('#5e7469'));c.drawString(45,28,'Wara + Ariana · Reingeniería · 01/12/2026');c.drawRightString(A4[0]-45,28,str(doc.page))
SimpleDocTemplate(str(ROOT/'INFORME_WARA.pdf'),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=48,bottomMargin=55,title='Reingeniería Wara · EcoAbrigo y Sudoku').build(story,onFirstPage=footer,onLaterPages=footer)
slides=[
('Reingeniería: EcoAbrigo + Sudoku',['Wara Rossy Fernandez Huanca','Ariana Yeimy Portillo Aguilar','TimescaleDB · implementación y evidencia'],None,'Presentar materia y docente. Se entrega código local y demostración; las mejoras de impacto aún no se midieron.'),
('Del documento al código',['EcoAbrigo: capas, usuarios únicos y venta común.','Inventario por lotes con FIFO/LIFO.','Sudoku: módulos, persistencia y backtracking.'],None,'Documentos DOCX revisados. El portal cambia PHP por Django: es una decisión explícita, no una afirmación de que el PHP original ya fue migrado.'),
('Base principal: TimescaleDB',['PostgreSQL 16 + TimescaleDB 2.22.1.','Maestros y operaciones en la misma base.','Eventos en una hypertable de siete días.'],None,'No se simula una serie temporal con una fecha. eventos_tiempo es hypertable real y el panel muestra chunks. Las tablas maestras son PostgreSQL ordinarias dentro del motor.'),
('Una transacción, una venta',['Web e interno usan el mismo servicio.','Confirmar valida y descuenta lotes.','Repetir no vuelve a descontar stock.'],None,'El pedido pendiente no reserva stock. Confirmar vuelve a verificarlo. Solo VENTA cuenta como ingreso. Los eventos se confirman en la misma transacción.'),
('FIFO y LIFO trazables',['FIFO: primero el lote más antiguo.','LIFO: primero el más reciente.','Consumo registra cada lote utilizado.'],None,'La prueba concurrente dispone de 6 unidades y enfrenta dos pedidos de 4. Solo uno se confirma; quedan 2. Un error revierte la venta y sus eventos.'),
('EcoAbrigo funcionando',[], 'ecoabrigo.png','Captura real del navegador. Mostrar cuenta cliente y personal, compra, pedido, confirmación y PDF. Es un comprobante interno; no factura fiscal.'),
('Sudoku en Pascal y en la web',['Pascal: cuatro unidades y menú de consola.','Web: partidas por usuario, pistas y JSON.','Ambos resuelven con backtracking.'],None,'El Pascal nativo se compiló con Free Pascal 3.2.2 y usa archivos de texto. Solo la versión web guarda partidas en TimescaleDB. No se afirma que el ejecutable nativo conecte al motor.'),
('Una solución real y guardada',[],'sudoku-resuelto.png','Captura tras pulsar Auto-resolver. Las pistas originales se respetan. El algoritmo busca una solución, no demuestra que sea única.'),
('Series temporales verificables',[],'series.png','time_bucket agrupa eventos por día y acción. El panel muestra extensión e hypertable reales. La muestra sintética tiene catorce días de ventas; no es historia de producción.'),
('Validación ejecutada',['16 pruebas aprobadas en TimescaleDB.','FIFO/LIFO, concurrencia y rollback.','PDF, permisos, persistencia y solución.'],None,'Navegador: cuatro pantallas HTTP 200 sin errores JavaScript; Sudoku sin desbordamiento horizontal a 390px. Ver logs y evidencias. No equivale a auditoría o prueba de carga.'),
('Abrir y presentar',['./iniciar.sh → EcoAbrigo, Sudoku o ambos.','URL: http://127.0.0.1:8010/','Credenciales y muestra al iniciar.'],None,'Mantener la terminal abierta; Ctrl+C detiene la web. demo_admin, demo_ventas y demo_cliente tienen contraseñas locales privadas. No se publican en estas diapositivas.'),
('Límites y próximos pasos',['Datos reales SQL Server: importación pendiente.','Piloto y metas de impacto: sin medir.','README + informe + evidencias para revisión.'],None,'Se conservaron backups originales. No se afirma migración histórica ni un despliegue de producción. Fuentes: github.com/timescale/timescaledb, documentación Django y repositorios originales. Se entregan decisiones tecnológicas explícitas.')]
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
c=canvas.Canvas(str(ROOT/'DIAPOSITIVAS_WARA.pdf'),pagesize=(960,540))
for num,(title,lines,picture,notes) in enumerate(slides,1):
 s=prs.slides.add_slide(prs.slide_layouts[6])
 def txt(text,x,y,w,h,size=24,bold=False):
  shape=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=shape.text_frame;tf.word_wrap=True;tf.margin_left=0;tf.margin_top=0;p=tf.paragraphs[0];p.text=text;p.font.name='DejaVu Sans';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=RGBColor.from_string('163E3C')
  par=Paragraph(escape(text),ParagraphStyle(name='slide',fontName='DVB' if bold else 'DV',fontSize=size,leading=size*1.3,textColor='#163e3c'));pw,ph=par.wrap(w*72,h*72)
  if ph>h*72+2:raise ValueError(text)
  par.drawOn(c,x*72,540-y*72-ph)
 c.setFillColor(colors.HexColor('#f6f4ef'));c.rect(0,0,960,540,fill=1,stroke=0)
 bg=s.background.fill;bg.solid();bg.fore_color.rgb=RGBColor.from_string('F6F4EF')
 txt('WARA + ARIANA / REINGENIERÍA',.65,.35,11,.4,12,True)
 txt(title,.65,1.05,12,1.2,32,True)
 if picture:
  path=EV/picture;iw,ih=PIL.open(path).size;w=8.5;h=w*ih/iw
  s.shapes.add_picture(str(path),Inches(.8),Inches(2.15),width=Inches(w),height=Inches(h));c.drawImage(str(path),.8*72,540-(2.15+h)*72,width=w*72,height=h*72)
  txt('Captura real\nDemostración local',9.7,3.0,2.8,2.0,23)
 else:
  for i,line in enumerate(lines):txt('• '+line,.85,2.65+i*1.02,11.6,.9,24)
 txt(f'EcoAbrigo + Sudoku · 01/12/2026 · {num:02d}',.65,7.05,12,.3,10)
 s.notes_slide.notes_text_frame.text=notes;c.showPage()
c.save();prs.save(ROOT/'DIAPOSITIVAS_WARA.pptx')
print('Informe y presentación de 12 diapositivas generados.')
