from django.db import migrations
SQL="""
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE TABLE eventos_tiempo (
 instante timestamptz NOT NULL,
 id uuid NOT NULL,
 sistema text NOT NULL CHECK(sistema IN ('ecoabrigo','sudoku')),
 accion text NOT NULL,
 usuario_id bigint REFERENCES auth_user(id) ON DELETE SET NULL,
 referencia text NOT NULL DEFAULT '',
 cantidad bigint NOT NULL DEFAULT 0,
 importe numeric(14,2) NOT NULL DEFAULT 0,
 datos jsonb NOT NULL DEFAULT '{}',
 PRIMARY KEY(instante,id)
);
SELECT create_hypertable('eventos_tiempo',by_range('instante',INTERVAL '7 days'));
CREATE INDEX ON eventos_tiempo(sistema,instante DESC);
"""
class Migration(migrations.Migration):
 dependencies=[('gestion','0001_initial')]
 operations=[migrations.RunSQL(SQL,'DROP TABLE eventos_tiempo;')]
