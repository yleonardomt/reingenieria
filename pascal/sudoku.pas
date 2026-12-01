program SudokuReingenieria;
{$mode objfpc}
uses SysUtils,Tablero,Solucion,Persistencia,Vista;
var b:TTablero;r,c,n,op:integer;linea,ruta:string;
begin
 FillChar(b,SizeOf(b),0);
 if ParamCount=2 then begin
  if not Cargar(ParamStr(1),b) then Halt(2);
  if not Resolver(b) then Halt(3);
  if not Guardar(ParamStr(2),b) then Halt(4);
  Dibujar(b);Halt(0);
 end;
 repeat
  Dibujar(b);Writeln('1 Editar  2 Guardar  3 Cargar  4 Resolver  5 Nuevo  0 Salir');
  Readln(linea);if not TryStrToInt(linea,op) then op:=-1;
  case op of
   1:begin
    Writeln('Fila, columna, numero (0 borra), una cifra por linea:');
    Readln(linea);if not TryStrToInt(linea,r) then continue;
    Readln(linea);if not TryStrToInt(linea,c) then continue;
    Readln(linea);if not TryStrToInt(linea,n) then continue;
    if (r<1) or (r>9) or (c<1) or (c>9) or (n<0) or (n>9) then Writeln('Entrada invalida')
    else if (n=0) or Permitido(b,r,c,n) then b[r,c]:=n else Writeln('Conflicto de Sudoku');
   end;
   2:begin Writeln('Archivo de destino:');Readln(ruta);if not Guardar(ruta,b) then Writeln('No se pudo guardar');end;
   3:begin Writeln('Archivo de origen:');Readln(ruta);if not Cargar(ruta,b) then Writeln('No se pudo cargar');end;
   4:if not Resolver(b) then Writeln('Tablero invalido o sin solucion');
   5:FillChar(b,SizeOf(b),0);
  end;
 until op=0;
end.
