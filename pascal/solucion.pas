unit Solucion;
{$mode objfpc}
interface
uses Tablero;
function Resolver(var b:TTablero):boolean;
implementation
function Buscar(var b:TTablero):boolean;
var r,c,n:integer;
begin
 for r:=1 to 9 do for c:=1 to 9 do if b[r,c]=0 then begin
  for n:=1 to 9 do if Permitido(b,r,c,n) then begin
   b[r,c]:=n;
   if Buscar(b) then exit(true);
  end;
  b[r,c]:=0;exit(false);
 end;
 Buscar:=true;
end;
function Resolver(var b:TTablero):boolean;
var copia:TTablero;
begin
 if not Valido(b) then exit(false);
 copia:=b;Resolver:=Buscar(copia);
 if Resolver then b:=copia;
end;
end.
