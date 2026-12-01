# Correspondencia, decisiones y pendientes

Fecha: 1 de diciembre de 2026. Integrantes según los documentos: Wara Rossy Fernandez Huanca y Ariana Yeimy Portillo Aguilar. Docente: Ing. Goyochea Hannover Eliana. Materia: Reingeniería de Sistemas y Procesos, Ingeniería de Sistemas.

## Diagnóstico e ingeniería inversa

Se leyeron los DOCX, incluido el documento adicional de procesos Pascal recibido durante el trabajo y se clonaron ambos repositorios. EcoAbrigo mezcla PHP, consultas SQL Server y HTML; el archivo de conexión incluye una credencial fija. El esquema contiene entidades de usuarios separadas y stock agregado, sin lotes. Sudoku contiene un archivo monolítico y un intento de solución incompleto. Los SHA-256 y commits del origen constan en `evidencias/origenes.json`.

No se modificaron ni publicaron los originales, sus backups SQL Server ni la contraseña heredada. Los clones locales quedan como punto de comparación. El repositorio nuevo incluye referencias y una reimplementación separada; no sustituye archivos de producción.

## Rediseño

EcoAbrigo se reimplementó en Django para disponer de una capa transaccional común y acceso a TimescaleDB. **Es una decisión distinta de conservar PHP/SQL Server como propone el plan inicial**, documentada aquí para revisión docente. No se afirma que se hayan rellenado los controladores PHP vacíos ni que el sistema original corra sobre este portal.

Se cubren ventas internas/web mediante un solo servicio, compras, lotes FIFO/LIFO, usuarios unificados, comprobantes y series temporales. El administrador crea y mantiene productos, clientes, proveedores y usuarios en `/admin/`. El catálogo muestra talla, color y género; no se afirma una normalización completa de esas clasificaciones en catálogos independientes.

Sudoku conserva una implementación Pascal modular de consola, además de un portal web en Python con persistencia temporal. El Pascal nativo usa archivos de texto; el portal usa TimescaleDB. El origen se conserva y la migración de partidas se realiza mediante nuevos formatos explícitos: el programa viejo no tenía partidas guardadas que convertir.

## Base y eventos

La web usa una sola base TimescaleDB principal. Los eventos están en una hypertable real y participan en la transacción de la venta. No se utiliza SQLite ni una simulación de la extensión. Los maestros usan tablas relacionales normales del mismo motor. La vista de series agrupa por fecha y acción; un evento de pedido no es un cobro.

## Migración de datos históricos: pendiente explícito

El origen EcoAbrigo contiene `base.sql` y backups `.bak` de SQL Server. **No se restauraron ni se importaron datos históricos reales**. La muestra es sintética, no una supuesta conversión de esos backups. No se promete conservar un historial que no se verificó.

Antes de producción se necesita restaurar una copia en SQL Server, exportar tablas de manera controlada, conciliar usuarios repetidos y relaciones, decidir el tratamiento de contraseñas antiguas y comparar conteos/totales. Las contraseñas de texto no deben mantenerse: hash tras identificación o restablecimiento individual. Las existencias legadas requieren conteo físico y lotes de apertura identificados como tales; no se inventan fechas reales de importación.

No debe importarse un `.bak` como texto ni ejecutarse automáticamente el SQL heredado en TimescaleDB. Se requiere un conversor versionado y una conciliación aprobada antes de reemplazar producción.

## Validación y límites

Se probaron FIFO, LIFO, sobreventa concurrente, confirmación repetida, rollback, canales compartidos, roles, PDF, consultas temporales reales, Sudoku, importación/exportación y versión antigua de formularios. Los resultados ejecutados se entregan en `evidencias/pruebas.txt`; los casos no equivalen a una auditoría de seguridad o prueba de carga.

No se midieron las reducciones de tiempo ni diferencias de inventario del plan: siguen siendo metas, no resultados. Faltan piloto en tienda, capacitación, conciliación histórica, restauración de backups y despliegue con HTTPS. El método de recuperación de cuentas por correo, pagos externos y facturación fiscal no se implementaron en este portal.

Los datos privados, credenciales y originales con registros de clientes se excluyen del repositorio público. Los DOCX solicitados se conservan como documentos académicos; deben revisarse por los integrantes antes de distribuirlos fuera de la clase.
