unit Tablero;
{$mode objfpc}
interface
type TTablero=array[1..9,1..9] of integer;
function Valido(const b:TTablero):boolean;
function Permitido(const b:TTablero;r,c,n:integer):boolean;
implementation
function Permitido(const b:TTablero;r,c,n:integer):boolean;
var i,j:integer;
begin
 Permitido:=false;
 for i:=1 to 9 do if ((i<>c) and (b[r,i]=n)) or ((i<>r) and (b[i,c]=n)) then exit;
 for i:=((r-1) div 3)*3+1 to ((r-1) div 3)*3+3 do
  for j:=((c-1) div 3)*3+1 to ((c-1) div 3)*3+3 do
   if ((i<>r) or (j<>c)) and (b[i,j]=n) then exit;
 Permitido:=true;
end;
function Valido(const b:TTablero):boolean;
var r,c:integer;
begin
 Valido:=false;
 for r:=1 to 9 do for c:=1 to 9 do
  if (b[r,c]<0) or (b[r,c]>9) then exit
  else if (b[r,c]<>0) and not Permitido(b,r,c,b[r,c]) then exit;
 Valido:=true;
end;
end.
