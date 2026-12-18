' GenerarPlano.vbs - Visual Basic Script que genera el plano (DWG) de un producto con AutoCAD.
'
' Uso:
'   cscript //nologo GenerarPlano.vbs <salida_sin_extension> <largo_mm> <fondo_mm> <alto_mm> "<titulo>" ["<pieza1;pieza2;...>"]
'
' Dibuja las tres vistas ortogonales (alzado, planta y perfil) de la envolvente del producto, escaladas a una
' hoja A3 a partir de las medidas relativas, con sus cotas, el cuadro de rotulacion y la lista de piezas.
' Escribe un script de comandos (.scr) y lo ejecuta con accoreconsole.exe (nucleo de AutoCAD sin interfaz).
' Variable de entorno opcional: ACCORECONSOLE (ruta de accoreconsole.exe).
Option Explicit

Const HOJA_W = 420
Const HOJA_H = 297
Const MARGEN = 15

Dim fso, sh
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")

Function Num(s)
    ' Acepta punto o coma decimal sin depender de la configuracion regional.
    Dim t, partes, entera, frac
    t = Trim(Replace(CStr(s), ",", "."))
    partes = Split(t, ".")
    entera = 0: frac = 0
    If UBound(partes) >= 0 Then
        If IsNumeric(partes(0)) Then entera = CLng(partes(0))
    End If
    If UBound(partes) >= 1 Then
        If Len(partes(1)) > 0 And IsNumeric(partes(1)) Then frac = CLng(partes(1)) / (10 ^ Len(partes(1)))
    End If
    If Left(t, 1) = "-" Then Num = entera - frac Else Num = entera + frac
End Function

Function F(x)
    ' Numero con punto decimal para los comandos de AutoCAD.
    F = Replace(CStr(Round(x, 3)), ",", ".")
End Function

Function BuscarAcCore()
    Dim p: p = sh.ExpandEnvironmentStrings("%ACCORECONSOLE%")
    If p <> "%ACCORECONSOLE%" Then
        If fso.FileExists(p) Then BuscarAcCore = p: Exit Function
    End If
    Dim raiz: raiz = sh.ExpandEnvironmentStrings("%ProgramFiles%") & "\Autodesk"
    Dim carpeta, mejor
    mejor = ""
    BuscarAcCore = ""
    If fso.FolderExists(raiz) Then
        For Each carpeta In fso.GetFolder(raiz).SubFolders
            If Left(carpeta.Name, 7) = "AutoCAD" Then
                If fso.FileExists(carpeta.Path & "\accoreconsole.exe") Then
                    If carpeta.Name > mejor Then
                        mejor = carpeta.Name
                        BuscarAcCore = carpeta.Path & "\accoreconsole.exe"
                    End If
                End If
            End If
        Next
    End If
End Function

If WScript.Arguments.Count < 5 Then
    WScript.Echo "Uso: GenerarPlano.vbs <salida> <largo_mm> <fondo_mm> <alto_mm> ""<titulo>"" [""pieza1;pieza2""]"
    WScript.Quit 2
End If

Dim salida, L, P, A, titulo, piezas
salida = fso.GetAbsolutePathName(WScript.Arguments(0))
L = Num(WScript.Arguments(1)): P = Num(WScript.Arguments(2)): A = Num(WScript.Arguments(3))
titulo = WScript.Arguments(4)
piezas = ""
If WScript.Arguments.Count >= 6 Then piezas = WScript.Arguments(5)
If L <= 0 Or P <= 0 Or A <= 0 Then
    WScript.Echo "Las medidas deben ser positivas"
    WScript.Quit 2
End If

Dim acad: acad = BuscarAcCore()
If acad = "" Then
    WScript.Echo "No se encontro accoreconsole.exe (AutoCAD no esta instalado)"
    WScript.Quit 3
End If

' ---- Escala: alzado (L x A) arriba-izquierda, planta (L x P) abajo-izquierda, perfil (P x A) arriba-derecha.
Dim util_w, util_h, esc, hueco
hueco = 50
util_w = HOJA_W - 2 * MARGEN - 110   ' deja una columna a la derecha para el rotulo y las piezas
util_h = HOJA_H - 2 * MARGEN - 30
esc = (util_w - hueco) / (L + P)
If (util_h - hueco) / (A + P) < esc Then esc = (util_h - hueco) / (A + P)
If esc > 1 Then esc = 1
Dim Ls, Ps, As_
Ls = L * esc: Ps = P * esc: As_ = A * esc

Dim x0, y0
x0 = MARGEN + 25: y0 = MARGEN + 25
Dim ax, ay: ax = x0: ay = y0 + Ps + hueco          ' alzado
Dim px, py: px = x0: py = y0                        ' planta
Dim sx, sy: sx = x0 + Ls + hueco: sy = ay           ' perfil

Dim s: s = ""
s = s & "_FILEDIA 0" & vbCrLf
s = s & "_CMDECHO 0" & vbCrLf
s = s & "_-LAYER _N CONTORNO,COTAS,TEXTO,MARCO _C 7 CONTORNO _C 3 COTAS _C 2 TEXTO _C 5 MARCO " & vbCrLf
' Marco de la hoja
s = s & "_-LAYER _S MARCO " & vbCrLf
s = s & "_RECTANG 0,0 " & HOJA_W & "," & HOJA_H & vbCrLf
s = s & "_RECTANG " & MARGEN & "," & MARGEN & " " & (HOJA_W - MARGEN) & "," & (HOJA_H - MARGEN) & vbCrLf
' Vistas
s = s & "_-LAYER _S CONTORNO " & vbCrLf
s = s & "_RECTANG " & F(ax) & "," & F(ay) & " " & F(ax + Ls) & "," & F(ay + As_) & vbCrLf
s = s & "_RECTANG " & F(px) & "," & F(py) & " " & F(px + Ls) & "," & F(py + Ps) & vbCrLf
s = s & "_RECTANG " & F(sx) & "," & F(sy) & " " & F(sx + Ps) & "," & F(sy + As_) & vbCrLf
' Cotas: el texto muestra la medida real (DIMLFAC = 1/escala)
s = s & "_-LAYER _S COTAS " & vbCrLf
s = s & "_DIMTXT 4" & vbCrLf & "_DIMASZ 3" & vbCrLf & "_DIMLFAC " & F(1 / esc) & vbCrLf & "_DIMDEC 1" & vbCrLf
s = s & "_DIMLINEAR " & F(ax) & "," & F(ay) & " " & F(ax + Ls) & "," & F(ay) & " " & F(ax + Ls / 2) & "," & F(ay - 12) & vbCrLf
s = s & "_DIMLINEAR " & F(ax) & "," & F(ay) & " " & F(ax) & "," & F(ay + As_) & " " & F(ax - 12) & "," & F(ay + As_ / 2) & vbCrLf
s = s & "_DIMLINEAR " & F(px) & "," & F(py) & " " & F(px) & "," & F(py + Ps) & " " & F(px - 12) & "," & F(py + Ps / 2) & vbCrLf
s = s & "_DIMLINEAR " & F(sx) & "," & F(sy) & " " & F(sx + Ps) & "," & F(sy) & " " & F(sx + Ps / 2) & "," & F(sy - 12) & vbCrLf
' Textos
s = s & "_-LAYER _S TEXTO " & vbCrLf
s = s & "_TEXT " & F(ax) & "," & F(ay + As_ + 6) & " 5 0 ALZADO" & vbCrLf
s = s & "_TEXT " & F(px) & "," & F(py + Ps + 6) & " 5 0 PLANTA" & vbCrLf
s = s & "_TEXT " & F(sx) & "," & F(sy + As_ + 6) & " 5 0 PERFIL" & vbCrLf
Dim rx: rx = HOJA_W - MARGEN - 100
s = s & "_TEXT " & rx & "," & (HOJA_H - MARGEN - 12) & " 6 0 " & titulo & vbCrLf
s = s & "_TEXT " & rx & "," & (HOJA_H - MARGEN - 24) & " 4 0 Medidas generales (mm): " & F(L) & " x " & F(P) & " x " & F(A) & vbCrLf
s = s & "_TEXT " & rx & "," & (HOJA_H - MARGEN - 32) & " 4 0 Escala: 1:" & F(Round(1 / esc, 1)) & vbCrLf
If piezas <> "" Then
    Dim lista, i, y
    lista = Split(piezas, ";")
    y = HOJA_H - MARGEN - 46
    s = s & "_TEXT " & rx & "," & y & " 4 0 Lista de piezas:" & vbCrLf
    For i = 0 To UBound(lista)
        y = y - 7
        If y < MARGEN + 8 Then Exit For
        s = s & "_TEXT " & rx & "," & y & " 3 0 " & (i + 1) & ". " & lista(i) & vbCrLf
    Next
End If
s = s & "_ZOOM _E" & vbCrLf
s = s & "_SAVEAS 2018 """ & salida & ".dwg""" & vbCrLf
s = s & "_QUIT _Y" & vbCrLf

Dim scr: scr = salida & ".scr"
Dim ts: Set ts = fso.CreateTextFile(scr, True, False)
ts.Write s
ts.Close

Dim cmd: cmd = """" & acad & """ /s """ & scr & """ /l en-US"
Dim ret: ret = sh.Run(cmd, 0, True)
If fso.FileExists(scr) Then fso.DeleteFile scr
If Not fso.FileExists(salida & ".dwg") Then
    WScript.Echo "AutoCAD no genero " & salida & ".dwg (codigo " & ret & ")"
    WScript.Quit 1
End If
WScript.Echo "ok: " & salida & ".dwg"

WScript.Quit 0
