unit Vista;
{$mode objfpc}
interface
uses Tablero;
procedure Dibujar(const b:TTablero);
implementation
procedure Dibujar(const b:TTablero);
var r,c:integer;
begin
 for r:=1 to 9 do begin
  for c:=1 to 9 do begin
   Write(b[r,c],' ');if c mod 3=0 then Write('| ');
  end;
  Writeln;if r mod 3=0 then Writeln('------+-------+-------');
 end;
end;
end.
