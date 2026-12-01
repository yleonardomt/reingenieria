# Validación ejecutada · 01/12/2026

- Motor real: PostgreSQL 16.15 y TimescaleDB 2.22.1. Ver `motor.json` y `paquetes_motor.json`.
- Hypertable `eventos_tiempo` con partición de siete días. Eventos de operaciones y datos se confirman en una misma transacción.
- 16 pruebas Django aprobadas, sin omisiones, en base temporal independiente. Ver `pruebas.txt`.
- Concurrencia: dos pedidos de 4 frente a stock 6 producen una sola confirmación y stock final 2.
- FIFO/LIFO, rollback de eventos/stock, confirmación idempotente, canales compartidos, roles, PDF/CSV, persistencia de Sudoku y versiones antiguas cubiertos.
- Navegador Chromium: inicio, EcoAbrigo, series y Sudoku HTTP 200, sin errores JavaScript. Auto-resolver ejecutado y guardado. Vista Sudoku de 390px sin desbordamiento horizontal. Ver `navegador.json` y capturas.
- Free Pascal 3.2.2: compilación de cuatro unidades y programa principal, carga del ejemplo, solución y escritura de 81 números válidos. Ver `pascal-ejecucion.txt`. El ejecutable Pascal guarda archivos; la web guarda en TimescaleDB.
- Scripts Bash comprobados con `bash -n`; migraciones de Django sin cambios pendientes.
- Respaldo de la muestra generado localmente con pg_dump formato custom. Restauración no ejecutada; seguir procedimiento TimescaleDB pre/post restore antes de usar un respaldo.

No se restauraron datos históricos reales SQL Server, no se ejecutó piloto, no se midieron metas de tiempo y no se efectuó despliegue de producción. Los DOCX describen algunas metas más amplias; revisar `ALCANCE_Y_MIGRACION.md` para evitar presentarlas como realizadas.
