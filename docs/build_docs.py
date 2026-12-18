"""Builds the brand manual, the user manual and the application guide.

Usage (from the repository root):  python docs/build_docs.py
Needs reportlab, fontTools, Pillow and the frontend node_modules (Archivo typeface).
"""

import io
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont as FontToolsFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image as PILImage
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SHOTS = DOCS / "capturas"
FONT = ROOT / "marketplace-frontend/node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2"

COBALT, TAPE, INK, PAPER = HexColor("#2b2fd9"), HexColor("#ffc400"), HexColor("#0e1033"), HexColor("#f4f5fa")
MUTED, LINE, LILAC = HexColor("#50547a"), HexColor("#d5d8e8"), HexColor("#8a8dff")

PIECE_A = [(4, 44), (4, 4), (16, 4), (28.8, 24), (26, 24), (26, 27.5), (22, 27.5), (22, 24), (19.2, 24), (16, 19), (16, 44)]
PIECE_B = [(19.2, 24), (22, 24), (22, 27.5), (26, 27.5), (26, 24), (28.8, 24), (32, 29), (32, 4), (44, 4), (44, 44), (32, 44)]
KERF = 1.6

for name, axes in {"A": (100, 400), "AB": (100, 650), "AW": (118, 760)}.items():
    font = instantiateVariableFont(FontToolsFont(FONT), {"wdth": axes[0], "wght": axes[1]})
    font.flavor = None
    for record in font["name"].names:  # each instance needs its own name, or only one gets embedded
        if record.nameID in (1, 4, 6):
            record.string = f"Nexora-{name}"
    target = Path(tempfile.gettempdir()) / f"nexora-{name}.ttf"
    font.save(target)
    pdfmetrics.registerFont(TTFont(name, str(target)))
pdfmetrics.registerFontFamily("A", normal="A", bold="AB", italic="A", boldItalic="AB")

BODY = ParagraphStyle("body", fontName="A", fontSize=10, leading=15, textColor=INK, spaceAfter=6)
H1 = ParagraphStyle("h1", fontName="AW", fontSize=23, leading=26, textColor=INK, spaceAfter=10)
H2 = ParagraphStyle("h2", fontName="AW", fontSize=13, leading=17, textColor=COBALT, spaceBefore=8, spaceAfter=5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8.5, leading=11.5, textColor=MUTED)
STEP = ParagraphStyle("step", parent=BODY, leftIndent=18, bulletIndent=0, bulletFontName="AW", bulletFontSize=10, bulletColor=COBALT)
CODE = ParagraphStyle("code", fontName="Courier", fontSize=9, leading=13, textColor=PAPER, backColor=INK, borderPadding=7, leftIndent=7, rightIndent=7, spaceBefore=7, spaceAfter=13)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=9, leading=12, spaceAfter=0)
HEAD = ParagraphStyle("head", parent=CELL, fontName="AB", textColor=white)


def mark(canvas, x, y, size, first=COBALT, second=TAPE, apart=KERF):
    """Draws the symbol with its lower left corner at (x, y); size is the height of the 48 unit grid."""
    k = size / 48
    for points, color, shift in ((PIECE_A, first, 0), (PIECE_B, second, apart)):
        path = canvas.beginPath()
        for index, (px, py) in enumerate(points):
            method = path.moveTo if index == 0 else path.lineTo
            method(x + px * k, y + (48 - py - shift) * k)
        path.close()
        canvas.setFillColor(color)
        canvas.drawPath(path, stroke=0, fill=1)


def dimension(canvas, x, y, length, color, label=None):
    canvas.setStrokeColor(color)
    canvas.setFillColor(color)
    canvas.setLineWidth(0.8)
    canvas.line(x, y, x + length, y)
    for end in (x, x + length):
        canvas.line(end, y - 3, end, y + 3)
    if label:
        canvas.setFont("A", 8)
        canvas.drawCentredString(x + length / 2, y - 12, label)


def cover(title, subtitle):
    def draw(canvas, doc):
        width, height = A4
        canvas.setFillColor(INK)
        canvas.rect(0, 0, width, height, stroke=0, fill=1)
        mark(canvas, 22 * mm, height - 100 * mm, 72 * mm, LILAC, TAPE, apart=4)
        canvas.setFillColor(PAPER)
        canvas.setFont("AW", 46)
        canvas.drawString(22 * mm, 128 * mm, "nexora")
        dimension(canvas, 22 * mm, 118 * mm, width - 44 * mm, TAPE)
        canvas.setFillColor(PAPER)
        canvas.setFont("AW", 22)
        canvas.drawString(22 * mm, 98 * mm, title)
        canvas.setFont("A", 11)
        canvas.drawString(22 * mm, 89 * mm, subtitle)
        canvas.drawString(22 * mm, 26 * mm, "Universidad Nacional de Colombia")
        canvas.drawString(22 * mm, 20 * mm, "Computación Gráfica, 2026-2S. Docente: Miguel Ángel Baquero")

    return draw


def page_frame(title):
    def draw(canvas, doc):
        width, height = A4
        mark(canvas, 20 * mm, height - 15 * mm, 8 * mm)
        canvas.setFillColor(MUTED)
        canvas.setFont("A", 8)
        canvas.drawRightString(width - 20 * mm, height - 11.5 * mm, title)
        dimension(canvas, 20 * mm, 14 * mm, width - 40 * mm, LINE)
        canvas.setFillColor(INK)
        canvas.setFont("AB", 9)
        canvas.drawRightString(width - 20 * mm, 8 * mm, str(doc.page))

    return draw


def build(filename, title, subtitle, story):
    width, height = A4
    frame = Frame(20 * mm, 20 * mm, width - 40 * mm, height - 40 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc = BaseDocTemplate(str(DOCS / filename), pagesize=A4, title=f"Nexora. {title}", author="Equipo Nexora")
    doc.addPageTemplates([PageTemplate("cover", [frame], onPage=cover(title, subtitle)),
                          PageTemplate("page", [frame], onPage=page_frame(title))])
    doc.build([NextPageTemplate("page"), PageBreak(), *story])
    print("built", filename)


def p(text, style=BODY):
    return Paragraph(text, style)


def h1(text):
    return [CondPageBreak(90 * mm), p(text, H1)]


def h2(text):
    return [CondPageBreak(35 * mm), p(text, H2)]


def steps(*items):
    return [Paragraph(text, STEP, bulletText=str(number)) for number, text in enumerate(items, 1)]


def table(rows, widths):
    data = [[p(cell, HEAD if index == 0 else CELL) for cell in row] for index, row in enumerate(rows)]
    result = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    result.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), INK), ("LINEBELOW", (0, 1), (-1, -1), 0.5, LINE),
                                ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [result, Spacer(1, 8)]


def shot(name, caption, keep=1.0, width=170):
    """A screenshot; keep is the fraction kept from the top."""
    image = PILImage.open(SHOTS / f"{name}.png").convert("RGB")
    image = image.crop((0, 0, image.width, int(image.height * keep)))
    image.thumbnail((1400, 2400))
    data = io.BytesIO()
    image.save(data, "JPEG", quality=88)
    data.seek(0)
    w = width * mm
    h = w * image.height / image.width
    if h > 215 * mm:
        w, h = w * 215 * mm / h, 215 * mm
    framed = Table([[Image(data, w, h)]], colWidths=[w])
    framed.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return KeepTogether([Spacer(1, 4), framed, Spacer(1, 3), p(caption, SMALL), Spacer(1, 6)])


class Board(Flowable):
    """A drawing area for the brand manual."""

    def __init__(self, height, draw):
        super().__init__()
        self.height, self.paint = height * mm, draw

    def wrap(self, available, _):
        self.width = available
        return available, self.height

    def draw(self):
        self.paint(self.canv, self.width, self.height)


def panel(canvas, x, y, w, h, color):
    canvas.setFillColor(color)
    canvas.roundRect(x, y, w, h, 8, stroke=0, fill=1)


def lockup(canvas, x, y, size, first, second, word):
    mark(canvas, x, y, size, first, second)
    canvas.setFillColor(word)
    canvas.setFont("AW", size * 0.72)
    canvas.drawString(x + size * 1.1, y + size * 0.24, "nexora")


def logo_board(canvas, w, h):
    panel(canvas, 0, 0, w, h, PAPER)
    lockup(canvas, w / 2 - 48 * mm, h / 2 - 11 * mm, 26 * mm, COBALT, TAPE, INK)


def construction_board(canvas, w, h):
    panel(canvas, 0, 0, w, h, PAPER)
    size = 88 * mm
    x, y, k = (w - size) / 2, (h - size) / 2, size / 48
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    for step in range(0, 49, 4):
        canvas.line(x + step * k, y, x + step * k, y + size)
        canvas.line(x, y + step * k, x + size, y + step * k)
    mark(canvas, x, y, size)
    dimension(canvas, x + 4 * k, y - 3 * mm, 40 * k, COBALT, "40 módulos")
    canvas.setFillColor(COBALT)
    canvas.setFont("A", 8)
    canvas.drawString(x + size + 4 * mm, y + 24 * k, "corte de 1,6 módulos")


def space_board(canvas, w, h):
    panel(canvas, 0, 0, w, h, PAPER)
    size = 24 * mm
    total = size * 1.1 + pdfmetrics.stringWidth("nexora", "AW", size * 0.72)
    x, y, gap = (w - total) / 2, (h - size) / 2, size * 12 / 48
    lockup(canvas, x, y, size, COBALT, TAPE, INK)
    canvas.setStrokeColor(COBALT)
    canvas.setDash(3, 3)
    canvas.rect(x - gap, y - gap, total + 2 * gap, size + 2 * gap)
    canvas.setDash()
    canvas.setFillColor(COBALT)
    canvas.setFont("A", 8)
    canvas.drawString(x - gap, y - gap - 11, "Área libre: el ancho de un montante de la N (12 módulos) por cada lado")


def variants_board(canvas, w, h):
    half_w, half_h = (w - 5 * mm) / 2, (h - 5 * mm) / 2
    cases = [(0, half_h + 5 * mm, PAPER, COBALT, TAPE, INK, "Principal, sobre claro"),
             (half_w + 5 * mm, half_h + 5 * mm, INK, LILAC, TAPE, PAPER, "Sobre tinta"),
             (0, 0, COBALT, white, TAPE, white, "Sobre cobalto"),
             (half_w + 5 * mm, 0, TAPE, INK, INK, INK, "Una tinta")]
    for x, y, back, first, second, word, label in cases:
        panel(canvas, x, y, half_w, half_h, back)
        lockup(canvas, x + half_w / 2 - 25 * mm, y + half_h / 2 - 5 * mm, 14 * mm, first, second, word)
        canvas.setFillColor(word)
        canvas.setFont("A", 8)
        canvas.drawString(x + 4 * mm, y + 4 * mm, label)


def colour_board(canvas, w, h):
    colours = [(COBALT, "Cobalto", "#2B2FD9", "43 47 217", "Acciones y primera pieza", white, 0.38),
               (TAPE, "Cinta métrica", "#FFC400", "255 196 0", "Medidas y selección", INK, 0.24),
               (INK, "Tinta", "#0E1033", "14 16 51", "Texto y planos", white, 0.22),
               (PAPER, "Papel", "#F4F5FA", "244 245 250", "Fondo", INK, 0.16)]
    x = 0
    for colour, name, code, rgb, use, text, share in colours:
        width = w * share
        canvas.setFillColor(colour)
        canvas.rect(x, 0, width, h, stroke=0, fill=1)
        canvas.setFillColor(text)
        canvas.setFont("AW", 11)
        canvas.drawString(x + 3 * mm, h - 9 * mm, name)
        canvas.setFont("A", 8.5)
        canvas.drawString(x + 3 * mm, 15 * mm, code)
        canvas.drawString(x + 3 * mm, 10 * mm, f"RGB {rgb}")
        canvas.setFont("A", 7)
        canvas.drawString(x + 3 * mm, 4 * mm, use)
        x += width
    canvas.setStrokeColor(LINE)
    canvas.rect(0, 0, w, h, stroke=1, fill=0)


def type_board(canvas, w, h):
    panel(canvas, 0, 0, w, h, PAPER)
    canvas.setFillColor(INK)
    canvas.setFont("AW", 40)
    canvas.drawString(8 * mm, h - 20 * mm, "Archivo expandida")
    canvas.setFont("A", 9)
    canvas.drawString(8 * mm, h - 27 * mm, "Títulos y precios. Ancho 118, peso 760.")
    canvas.setFont("A", 26)
    canvas.drawString(8 * mm, h - 45 * mm, "Archivo normal para leer")
    canvas.setFont("A", 9)
    canvas.drawString(8 * mm, h - 52 * mm, "Texto, formularios y tablas. Ancho 100, peso 400; botones y etiquetas, peso 650.")
    canvas.setFont("A", 13)
    canvas.drawString(8 * mm, h - 64 * mm, "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ  abcdefghijklmnñopqrstuvwxyz  0123456789")


def applications_board(canvas, w, h):
    # Application icon.
    panel(canvas, 0, h - 45 * mm, 45 * mm, 45 * mm, INK)
    mark(canvas, 8 * mm, h - 37 * mm, 29 * mm, LILAC, TAPE)
    # Business card.
    panel(canvas, 52 * mm, h - 45 * mm, w - 52 * mm, 45 * mm, COBALT)
    lockup(canvas, 60 * mm, h - 25 * mm, 13 * mm, white, TAPE, white)
    dimension(canvas, 60 * mm, h - 31 * mm, w - 68 * mm, TAPE)
    canvas.setFillColor(white)
    canvas.setFont("A", 9)
    canvas.drawString(60 * mm, h - 39 * mm, "Productos a tu medida, fabricados con calidad.")
    # Packaging label.
    panel(canvas, 0, 0, w, h - 52 * mm, TAPE)
    mark(canvas, 6 * mm, 7 * mm, 30 * mm, INK, INK, apart=5)
    canvas.setFillColor(INK)
    canvas.setFont("AW", 24)
    canvas.drawString(46 * mm, 25 * mm, "Armado a tu medida")
    canvas.setFont("A", 9)
    canvas.drawString(46 * mm, 17 * mm, "Etiqueta de empaque: nombre del producto, medidas y referencia del pedido.")
    dimension(canvas, 46 * mm, 11 * mm, w - 56 * mm, INK)


def brand_manual():
    story = [
        *h1("La medida es la marca"),
        p("Nexora cotiza productos que no existen hasta que alguien fija sus medidas. La identidad parte de ese hecho: "
          "lo que la distingue es el lenguaje del taller y del plano, con piezas que ensamblan, líneas de cota y el "
          "amarillo de la cinta métrica."),
        p("El símbolo es una N formada por dos piezas que encajan mediante una espiga. Al separarse reproducen un "
          "despiece, la misma operación que el visor 3D ofrece sobre cada producto."),
        Board(65, logo_board),
        *h2("Construcción"),
        p("La N se dibuja sobre una retícula de 48 módulos. Los montantes miden 12 módulos de ancho y las dos piezas "
          "se separan 1,6 módulos, lo que permite leerlas como piezas distintas aun en tamaños pequeños."),
        Board(108, construction_board),
        *h2("Área de protección y tamaño mínimo"),
        Board(55, space_board),
        p("Tamaño mínimo del símbolo: 16 px en pantalla y 6 mm impreso. Con la palabra: 90 px y 25 mm de ancho."),
        PageBreak(),
        *h1("Versiones y usos"),
        Board(80, variants_board),
        p("No se debe deformar el símbolo, rotarlo, cerrar el corte entre las piezas, añadirle sombras o degradados, "
          "ni escribir la palabra «nexora» con otra tipografía o en mayúsculas."),
        *h2("Color"),
        Board(48, colour_board),
        p("El amarillo señala lo que se mide o lo que está seleccionado; no se usa como color de texto sobre fondos "
          "claros porque no alcanza contraste suficiente. En el tema oscuro el cobalto se aclara a #8A8DFF."),
        PageBreak(),
        *h2("Tipografía"),
        Board(72, type_board),
        p("Se usa una sola familia, Archivo (licencia SIL Open Font), y la jerarquía se construye con su eje de ancho."),
        Spacer(1, 14),
        *h1("Elementos gráficos y aplicaciones"),
        p("<b>Línea de cota.</b> Separa secciones y marca la opción activa del menú. Es el único ornamento de la marca "
          "y siempre está alineado con aquello que mide."),
        p("<b>Retícula de plano.</b> Fondo cuadriculado sobre tinta, reservado para la portada y las piezas de presentación."),
        p("<b>Dibujo isométrico.</b> Los productos se muestran en volumen, con caras planas y sin fotografía de archivo."),
        Spacer(1, 6),
        Board(100, applications_board),
        *h2("Voz"),
        *table([["La marca dice", "La marca evita"],
                ["Mueve las medidas: el plano se redibuja contigo.", "Descubre soluciones innovadoras."],
                ["Pedir cotización", "Enviar"],
                ["No se pudo cargar la vista 3D. Inténtalo de nuevo en unos minutos.", "¡Ups! Algo salió mal."]], [95, 75]),
        p("Se tutea, se nombra cada acción por lo que hace y no se promete lo que la plataforma no calcula."),
    ]
    build("marca/Nexora_Manual_de_Marca.pdf", "Manual de marca", "Identidad gráfica", story)


def user_manual():
    story = [
        *h1("Qué se puede hacer en Nexora"),
        p("La plataforma está en <b>https://nexora-five-vert.vercel.app</b>. Si lleva rato sin visitas, la primera carga tarda cerca de un minuto."),
        p("Nexora permite escoger un producto, ajustar sus medidas y opciones, verlo en 3D y recibir una cotización "
          "con precio, plazo y plano técnico. Hay tres tipos de cuenta."),
        *table([["Cuenta", "Puede"],
                ["Cliente", "Configurar productos, pedir cotizaciones, descargar planos y confirmar pedidos."],
                ["Vendedor", "Todo lo anterior y proponer productos propios."],
                ["Administrador", "Gestionar materiales, precios, productos, cotizaciones, pedidos y trabajos."]], [35, 135]),
        shot("01-inicio", "Portada. Los controles de largo, ancho y despiece redibujan la mesa; son ilustrativos y no cotizan."),
        *h1("Crear una cuenta e ingresar"),
        *steps("Pulsa <b>Registrarse</b> en la barra superior.",
               "Escribe nombre, correo y una contraseña de al menos 12 caracteres, dos veces.",
               "Si vas a publicar productos, marca la casilla de vendedor.",
               "Pulsa <b>Registrarse</b> y después ingresa con <b>Iniciar sesión</b>."),
        shot("03-registro", "Formulario de registro.", width=120),
        *h1("Buscar un producto"),
        p("La portada muestra cuatro categorías: mueble interior, mueble exterior, caja musical y chasis de dron. "
          "Puedes escribir en <b>Buscar productos</b> o abrir una categoría."),
        shot("02-catalogo", "Catálogo por categorías.", keep=0.75),
        *h1("Ver el modelo en 3D"),
        *table([["Para", "Con ratón o pantalla táctil", "Con teclado"],
                ["Girar", "Arrastrar", "Flechas"],
                ["Acercar o alejar", "Rueda o dos dedos", "+ y -"],
                ["Desplazar", "Botón derecho o dos dedos", ""],
                ["Cambiar de vista", "Isométrica, Frontal, Superior, Lateral", "1 a 4"],
                ["Volver al inicio", "Restablecer vista", "Inicio o 0"]], [40, 90, 40]),
        p("El control <b>Despiece explosionado</b> separa las piezas. La lista <b>Piezas</b> permite ocultarlas una a una."),
        shot("09-dron", "Ficha del chasis de dron con su visor y la lista de piezas.", keep=0.62),
        *h1("Personalizar y pedir la cotización"),
        *steps("En la ficha del producto, pulsa <b>Personalizar</b>. Si quieres el modelo estándar, omite este paso.",
               "Ajusta medidas y opciones. El modelo 3D se actualiza y la página avisa si la combinación no es válida.",
               "En <b>Destino</b> escribe el código de país de dos letras, la ciudad, el código postal y la dirección. La región es opcional.",
               "Pulsa <b>Pedir cotización</b> (o <b>Pedir este modelo</b>).",
               "Espera en la página de progreso y abre <b>Ver detalle de la cotización</b>."),
        *table([["Producto", "Qué se puede elegir"],
                ["Escritorio de estudio con silla", "Ancho, fondo, pasillo disponible, tipo de mueble, cajón, acabado y accesorios electrónicos."],
                ["Mesa con bancas y sombrilla", "Forma, capacidad, sombrilla, acabado, largo y ancho."],
                ["Caja musical", "Diseño de la tapa y tamaño."],
                ["Chasis de dron", "Configuración de brazos (incluye hexacóptero), hélice, brazos fijos o plegables y bahía de carga."]], [55, 115]),
        shot("06-escritorio", "Ficha del escritorio antes de personalizar.", keep=0.55),
        *h2("Diseñar la melodía de la caja musical"),
        p("Debajo de la caja musical está <b>Tu melodía en el cilindro</b>. Escribe las notas separadas por espacios "
          "(por ejemplo C4 D4 E4); <b>:2</b> alarga una nota y <b>-</b> es un silencio. El peine tiene 18 láminas en "
          "Do mayor, de C4 a F6. Ajusta el tempo y el diámetro, y descarga la tabla de pines en CSV."),
        shot("08-caja-musical", "Diseñador de melodía, bajo la ficha de la caja.", width=110),
        *h1("Revisar la cotización y confirmar el pedido"),
        p("La cotización muestra el modelo, la configuración, el precio desglosado, la entrega estimada en días "
          "hábiles y la fecha de vencimiento. <b>Descargar plano (PDF)</b> entrega las vistas acotadas del producto."),
        shot("11-cotizacion", "Detalle de una cotización enviada.", keep=0.72, width=130),
        *steps("Pulsa <b>Confirmar pedido</b> y revisa el resumen.",
               "Pulsa <b>Sí, confirmar pedido</b>.",
               "Consulta el pedido en <b>Mis pedidos</b>."),
        p("La cotización también llega por correo, con sus documentos adjuntos y un botón para confirmarla. El enlace "
          "abre una página donde se revisa el resumen antes de confirmar; abrir el correo no crea ningún pedido. "
          "El modelo 3D incrustado en el PDF se ve con Adobe Acrobat Reader en un computador."),
        shot("10-mis-cotizaciones", "Mis cotizaciones, con el estado de cada una.", keep=0.8),
        *h1("Cuenta de vendedor"),
        *steps("Abre <b>Mis productos</b>.",
               "Completa código, nombre, descripción, categoría y la plantilla del modelo 3D con su versión.",
               "Pulsa <b>Publicar</b>. El producto queda pendiente de revisión hasta que un administrador lo active."),
        shot("15-vendedor", "Publicación de productos."),
        *h1("Administración"),
        *table([["Sección", "Para qué sirve"],
                ["Resumen", "Cotizaciones pendientes de revisión, trabajos fallidos y conciliación de inventario."],
                ["Materiales e inventario", "Crear materiales, registrar precios y ajustar existencias."],
                ["Tarifas y precios", "Parámetros de cálculo y tarifas de transporte. Los valores se agregan con fecha de vigencia."],
                ["Productos", "Crear y activar productos y definir sus parámetros y estructura."],
                ["Cotizaciones", "Revisar las que requieren intervención."],
                ["Pedidos", "Seguimiento de los pedidos confirmados."],
                ["Trabajos y auditoría", "Monitor de trabajos en segundo plano y registro de cambios."]], [45, 125]),
        shot("16-admin", "Resumen de administración.", keep=0.7),
        shot("18-admin-materiales", "Materiales e inventario."),
        shot("20-admin-precios", "Tarifas y parámetros. El aviso indica que hay valores provisionales en cero."),
        *h1("Problemas frecuentes"),
        *table([["Mensaje o síntoma", "Qué hacer"],
                ["No se pudo cargar la vista 3D", "Pulsa Reintentar. Si persiste, el administrador debe revisar el almacenamiento y el servicio de modelos."],
                ["La cotización sigue en Calculando", "Espera unos minutos; si no cambia, revisa Trabajos y auditoría."],
                ["Cotización vencida", "Pide una nueva: el precio anterior ya no se puede confirmar."],
                ["No llega el correo", "En la instalación local los correos quedan en el buzón de pruebas y no salen a internet."]], [60, 110]),
    ]
    build("Nexora_Manual_de_Usuario.pdf", "Manual de usuario", "Paso a paso para clientes, vendedores y administradores", story)


def app_guide():
    story = [
        *h1("Qué es la aplicación"),
        p("Nexora es una plataforma de cotización de productos paramétricos. A partir de las medidas y opciones que "
          "elige una persona, genera el modelo 3D, calcula materiales, costo y plazo, produce los documentos y envía "
          "la cotización por correo."),
        *table([["Componente", "Función", "Tecnología"],
                ["Web", "Catálogo, configurador, visor 3D, cuentas y administración.", "Next.js, React, TypeScript, Three.js"],
                ["API", "Reglas de negocio, precios, inventario, pedidos y permisos.", "FastAPI, PostgreSQL, Alembic"],
                ["Workers", "Procesan cotizaciones y correos en segundo plano.", "Python"],
                ["Generador CAD", "Construye el catálogo de modelos y atiende medidas libres.", "Python, build123d, VTK"],
                ["Almacenamiento", "Guarda modelos, planos y documentos.", "Compatible con S3 (MinIO en local)"],
                ["Correo de prueba", "Recibe los correos en local.", "Mailpit"]], [35, 85, 50]),
        *h2("Recorrido de una cotización"),
        *steps("La web envía producto, configuración y destino a la API.",
               "La API valida la configuración contra los parámetros del producto y registra un trabajo.",
               "El worker obtiene el modelo (del catálogo o generado para esas medidas), calcula el costo y la fecha de entrega.",
               "Se producen el plano y el PDF, se guardan y se envían por correo.",
               "Al confirmar, se crea el pedido y se reserva el inventario."),
        p("El precio suma materiales, fabricación, ensamble, empaque y transporte, más los porcentajes de costos "
          "indirectos, margen e impuestos que defina el administrador."),
        *h1("Instalar desde cero"),
        p("Requisitos: Windows con Docker Desktop abierto, Git, unos 15 GB libres e internet la primera vez."),
        p("Desde la carpeta del proyecto, en PowerShell:"),
        p(".\\setup.ps1", CODE),
        p("Si los puertos 3000 o 9000 están ocupados:"),
        p(".\\setup.ps1 -FrontendPort 3100 -MinioPort 9300", CODE),
        p("El instalador crea claves locales, levanta los servicios, carga los datos iniciales y genera los modelos 3D. "
          "La primera ejecución tarda varios minutos, sobre todo por la generación del catálogo. Al terminar muestra la "
          "dirección de la web, la del buzón y el correo del administrador. La contraseña del administrador queda en "
          "<b>marketplace-platform/compose/.env</b>, variable SEED_ADMIN_PASSWORD."),
        *h2("Apagar y volver a encender"),
        p("docker compose -p nexora stop", CODE),
        p("docker compose -p nexora start", CODE),
        *h2("Regenerar documentos y videos"),
        p("python docs/build_docs.py", CODE),
        p("Los videos se graban con <b>docs/video/record.mjs</b> (modos demo y completo). Necesita Google Chrome, "
          "ffmpeg, la aplicación encendida y un archivo de cuentas de prueba indicado en NEXORA_CREDS."),
        p("El video de venta está hecho con Remotion en <b>docs/video/promo</b>: npm install y npm run render."),
        *h1("Alcance y limitaciones"),
        *table([["Tema", "Estado actual"],
                ["Publicación en internet", "Publicada en https://nexora-five-vert.vercel.app con planes gratuitos: Vercel (web), Render (API y generador), Neon (base de datos), Supabase (archivos) y Brevo (correo). Pasos en deploy/README.md. Los servicios gratuitos se duermen tras 15 minutos sin visitas."],
                ["Precios y proveedores", "Son datos de referencia. La publicación carga en pesos los del informe de manufactura y costos; la instalación local arranca sin costos indirectos, margen ni impuestos."],
                ["Plano DWG", "Se genera aparte, en un equipo Windows con AutoCAD."],
                ["Autodesk Inventor", "La integración no está incluida; los modelos se generan con código."],
                ["Integración continua", "Los flujos de CI de cada carpeta no se ejecutan en el repositorio único."],
                ["Indicador de salud de los workers", "Docker los marca como no saludables porque heredan la comprobación de la API, aunque procesan los trabajos."]], [50, 120]),
    ]
    build("Nexora_Guia_de_la_Aplicacion.pdf", "Guía de la aplicación", "Explicación, instalación y operación", story)


if __name__ == "__main__":
    brand_manual()
    user_manual()
    app_guide()
