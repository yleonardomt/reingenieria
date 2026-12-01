unit Persistencia;
{$mode objfpc}
interface
uses Tablero;
function Guardar(const ruta:string;const b:TTablero):boolean;
function Cargar(const ruta:string;var b:TTablero):boolean;
implementation
uses SysUtils;
function Guardar(const ruta:string;const b:TTablero):boolean;
var f:text;r,c:integer;
begin
 Guardar:=false;
 if not Valido(b) then exit;
 try
  Assign(f,ruta);Rewrite(f);
  for r:=1 to 9 do begin
   for c:=1 to 9 do Write(f,b[r,c],' ');
   Writeln(f);
  end;
  Close(f);Guardar:=true;
 except Guardar:=false;end;
end;
function Cargar(const ruta:string;var b:TTablero):boolean;
var f:text;copia:TTablero;r,c:integer;abierto:boolean;
begin
 Cargar:=false;abierto:=false;
 try
  Assign(f,ruta);Reset(f);abierto:=true;
  for r:=1 to 9 do for c:=1 to 9 do Read(f,copia[r,c]);
  if Valido(copia) then begin b:=copia;Cargar:=true;end;
 except Cargar:=false;
 end;
 if abierto then Close(f);
end;
end.
