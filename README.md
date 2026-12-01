# Wara y Ariana · Reingeniería de EcoAbrigo y Pascal Sudoku

Implementación académica a partir de los documentos de esta carpeta y de los repositorios [EcoAbrigo](https://github.com/YHONATAN-LEONARDO/servidor) y [Pascal Sudoku](https://github.com/ewalldinho/pascal-sudoku). Los originales clonados permanecen intactos en `ecoabrigo-original/` y `sudoku-original/` en el equipo de trabajo; no se incluyen sus bases ni credenciales en la publicación.

## Abrir y mostrar

En Linux/WSL Ubuntu 24.04 amd64, con Python 3.12, `uv`, `dpkg-deb` y los binarios PostgreSQL 16 instalados:

```bash
cd /home/yhonatan/goyochea/goyochea/wara
./iniciar.sh
```

Opciones: 1 EcoAbrigo, 2 Sudoku, 3 ambos. Las dos opciones usan el mismo portal, en **http://127.0.0.1:8010/**. El script prepara TimescaleDB, aplica migraciones, carga datos ficticios sin duplicarlos y muestra las credenciales. Mantenga la terminal abierta. Ctrl+C detiene la web; el motor sigue disponible para el próximo inicio. No se detienen procesos ajenos.

Requisitos de sistema, si faltan: `sudo apt install postgresql-16 postgresql-client-16`. La instalación local copia esos binarios a `.runtime/`, descarga **TimescaleDB 2.22.1** de Packagecloud oficial y comprueba el SHA-256 del índice. No usa sudo ni modifica la instalación PostgreSQL del sistema. Primera ejecución requiere internet. El instalador está limitado a Ubuntu 24.04 amd64 y PostgreSQL 16; no se promete compatibilidad con otras plataformas.

La base se llama `wara`; el puerto interno es 5548. El inicio normal del motor escucha solo por socket Unix dentro de `.datos/`, carpeta privada. No expone una base sin contraseña por TCP. La web escucha en las interfaces para acceso desde Windows/WSL y muestra la IP alternativa. Es un servidor académico de desarrollo, no un despliegue institucional.

## Cuentas y muestra

- `demo_admin`: administración completa, ventas, compras, reportes y Sudoku.
- `demo_ventas`: operación interna de ventas, compras, lotes y reportes; no administra cuentas.
- `demo_cliente`: catálogo, pedido web, seguimiento de sus pedidos y sus partidas.

Contraseñas aleatorias en `.datos/accesos.json`, mostradas al iniciar y excluidas de Git. No hay que registrar cuentas para exponer. Nunca se restablecen contraseñas existentes en el arranque normal. Use ventanas privadas para mostrar dos roles.

La carga inicial contiene **6 productos**, dos lotes por producto, **14 ventas confirmadas**, un pedido web pendiente, dos clientes, un proveedor y una partida por cuenta. Son datos sintéticos. El historial de ventas de ejemplo abarca 14 días. Las operaciones nuevas se conservan al reiniciar.

## Qué cambió en EcoAbrigo

Los documentos `tareasgoyo.docx` y `RESALTADO_PLAN_PROCESOS_ECOABRIGO.docx` piden capas reales, una cuenta por persona, seguridad, ventas unificadas, lotes e indicadores. Se implementaron:

| Propuesta | Código y comportamiento |
|---|---|
| Separar lógica, datos y vista | `app/gestion/services.py`, `models.py`, `views.py`, plantillas |
| Unificar usuarios | `auth_user` de Django; roles por permisos staff/superuser y cliente asociado |
| Proteger credenciales | Hashes de Django, clave generada privada, variables de entorno; CSRF y permisos del servidor |
| Unificar venta interna y web | Ambos llaman `pedir`; `confirmar` usa los precios guardados del pedido, descuenta lotes y registra ingreso una sola vez |
| FIFO y LIFO | Lotes ordenados por ingreso e ID; `Consumo` identifica cada lote utilizado |
| Stock confiable | Derivado de lotes, sin segundo contador; confirmación atómica y bloqueo de filas |
| Compras y reposición | Entrada crea compra y lote; proveedor y número de factura únicos |
| Comprobante y cierre | PDF interno y series de ventas agrupadas por día; CSV |
| Pedidos trazables | PENDIENTE → CONFIRMADO → ENTREGADO; cancelación solo antes de confirmar |
| Alertas | Productos con existencias menores o iguales al mínimo resaltados |

Un pedido pendiente no reserva stock. La confirmación vuelve a comprobarlo. Si hay insuficiencia, se revierte toda la operación, incluidos eventos. Repetir una confirmación no descuenta otra vez. FIFO/LIFO son criterios de salida de lotes para esta demostración; no constituyen asesoramiento contable. El comprobante es interno, no una factura fiscal.

## Qué cambió en Sudoku

`pascal/` contiene **un programa Pascal real**, compilado y ejecutado con Free Pascal 3.2.2, dividido en `tablero`, `solucion`, `persistencia` y `vista`. Ofrece menú, edición, tablero nuevo, validación, backtracking y guardado/carga de texto; no usa Crt ni GoToXY.

```bash
# Requiere Free Pascal (sudo apt install fp-compiler).
./pascal/iniciar.sh
# También permite resolver un archivo sin menú:
./pascal/iniciar.sh ejemplo.txt /tmp/solucion.txt
```

La interfaz web añade partidas por usuario, pistas, auto-resolución, exportación/importación JSON y control de formularios antiguos. Está en `app/gestion/sudoku.py` y las vistas de partidas. **La versión web usa TimescaleDB; el ejecutable Pascal usa archivos de texto y no se presenta como cliente directo de TimescaleDB.** Esta distinción mantiene el programa Pascal solicitado y permite demostrar la nueva base desde el portal.

El algoritmo busca una solución válida; no certifica unicidad ni genera dificultad. Las pistas originales no se pueden editar. Para introducir un tablero propio, cargue un JSON con `formato: wara-sudoku-v1`, `nombre`, `inicial` y `tablero`, ambos matrices 9×9 de enteros 0–9. Se rechazan duplicados, pistas alteradas y tableros sin solución. Puede descargar una partida como plantilla de formato.

## Base principal de series temporales

**TimescaleDB 2.22.1 sobre PostgreSQL 16** es la base principal de la web. Usuarios, lotes, pedidos y partidas están en esta misma base. La tabla `eventos_tiempo` es una **hypertable real**, particionada en intervalos de siete días por `instante`, no una tabla de fechas presentada como motor temporal.

Los eventos de negocio y el cambio operacional se confirman en una misma transacción. Se registran ENTRADA, PEDIDO, SALIDA, VENTA, entregas, cancelaciones y acciones Sudoku. Los informes utilizan `time_bucket`. Solo VENTA cuenta como ingreso confirmado; no se suma PEDIDO al ingreso. No se aplica retención destructiva automática.

```bash
../.venv/bin/python herramientas/verificar.py
../.venv/bin/python app/manage.py test gestion --noinput
```

Si instaló un entorno independiente use `.venv/bin/python`. `evidencias/motor.json` identifica extensión, hypertable, chunks y agregaciones reales. Las tablas maestras siguen siendo tablas PostgreSQL ordinarias dentro de TimescaleDB: no se afirma que cada usuario sea una serie temporal.

## Documentos y evidencias

- [Informe PDF](INFORME_WARA.pdf).
- [Presentación editable con notas](DIAPOSITIVAS_WARA.pptx).
- [Presentación PDF](DIAPOSITIVAS_WARA.pdf).
- [Correspondencia y límites](ALCANCE_Y_MIGRACION.md).
- `evidencias/`: resultados, capturas, inventario de originales y ejecución Pascal.

## Respaldo y mantenimiento

```bash
# Copia consistente; guarda datos privados localmente, nunca en Git.
mkdir -p .datos/respaldos
.runtime/usr/lib/postgresql/16/bin/pg_dump -h "$PWD/.datos/socket" -p 5548 -Fc wara > .datos/respaldos/wara.dump
# Detener motor cuando la web ya esté cerrada:
.runtime/usr/lib/postgresql/16/bin/pg_ctl -D .datos/pg stop -m fast
```

Antes de restaurar, haga otro respaldo. Restaure en una base nueva con TimescaleDB instalado y su procedimiento pre/post restore oficial; no sobrescriba la muestra o producción sin verificarla. No borre `.datos/` para resolver puertos ocupados. Si 8010 está ocupado, detenga su instancia desde la terminal que la inició o use esa instancia. No arranque dos preparaciones simultáneas.

## Fuentes primarias

- [TimescaleDB: arquitectura y hypertables](https://github.com/timescale/timescaledb).
- [Instalación oficial desde paquetes y fuentes](https://github.com/timescale/docs/tree/latest/self-hosted/install).
- [Django 5.2: transacciones](https://docs.djangoproject.com/en/5.2/topics/db/transactions/).
- Repositorios originales y licencias MIT, registrados en `evidencias/origenes.json`.
