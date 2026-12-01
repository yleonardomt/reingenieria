"""Lógica independiente de la interfaz: validación, backtracking con MRV y pistas."""
EJEMPLO=[[int(c) for c in row] for row in ['530070000','600195000','098000060','800060003','400803001','700020006','060000280','000419005','000080079']]
def validar(tablero):
    if not isinstance(tablero,list) or len(tablero)!=9 or any(not isinstance(r,list) or len(r)!=9 for r in tablero):raise ValueError('El tablero debe tener 9 filas de 9 celdas.')
    if any(type(n)!=int or not 0<=n<=9 for r in tablero for n in r):raise ValueError('Use enteros entre 0 y 9.')
    grupos=tablero+list(map(list,zip(*tablero)))+[[tablero[r+i][c+j] for i in range(3) for j in range(3)] for r in (0,3,6) for c in (0,3,6)]
    if any(len([x for x in g if x])!=len(set(x for x in g if x)) for g in grupos):raise ValueError('Hay números repetidos en una fila, columna o bloque.')
    return True
def resolver(tablero):
    validar(tablero);b=[r[:] for r in tablero]
    def buscar():
        mejor=None;opciones=None
        for r in range(9):
            for c in range(9):
                if b[r][c]:continue
                usados=set(b[r])|{b[i][c] for i in range(9)}|{b[i][j] for i in range(r//3*3,r//3*3+3) for j in range(c//3*3,c//3*3+3)}
                candidatos=set(range(1,10))-usados
                if not candidatos:return False
                if opciones is None or len(candidatos)<len(opciones):mejor=(r,c);opciones=candidatos
        if mejor is None:return True
        r,c=mejor
        for n in sorted(opciones):
            b[r][c]=n
            if buscar():return True
        b[r][c]=0;return False
    return b if buscar() else None
