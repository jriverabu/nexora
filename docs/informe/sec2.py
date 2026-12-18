# -*- coding: utf-8 -*-
from lib import *
from lib import _box, _txt, _arrow
from dg import *
from sec1 import c, G

from pathlib import Path
IMG = str(Path(__file__).resolve().parents[2] / "marketplace-frontend/public/categorias") + "/"


def sec6():
    s = []
    s += H("7. Desarrollo del sistema")
    s += [P("El desarrollo se presenta por áreas de conocimiento: diseño geométrico (7.1), datos y reglas de negocio (7.2), aplicación web (7.3), generación de modelos, planos y documentación de manufactura (7.4) e infraestructura, automatización y seguridad (7.5). "
            "La subsección 7.6 describe el recorrido completo de una solicitud.")]

    # ----------------------------------------------------------------- 6.1
    s += H("7.1 Diseño geométrico de las familias de producto", 1)
    s += [P(f"El catálogo quedó formado por cuatro categorías: mobiliario de estudio para pasillo, muebles de exterior, cajas musicales y chasis de dron. La {ref('t_params')} muestra los parámetros que controla el cliente en cada una, "
            f"según los declaran el catálogo del constructor y los datos iniciales del servicio {c('a', 'b', loc='seed.py; catalog_domains.json')}. "
            "Los parámetros son de tres tipos: opciones cerradas (ENUM), indicadores de sí o no (BOOLEAN) y medidas numéricas con rango y paso (NUMBER). Las cuatro familias suman 111 combinaciones precalculadas.")]
    s += table([["Producto", "Opciones", "Medidas libres", "Modelos precalculados"],
                ["Mobiliario de estudio para pasillo (interior-study)", "Tipo: escritorio compacto con silla o mesa abatible de pared. Cajón: sin o con. Acabado: roble, nogal o blanco. Accesorios: ninguno o luz LED y carga USB-C", "Largo de 80 a 200 cm (por defecto 160); fondo de 40 a 100 cm (por defecto 60); ancho del pasillo de 120 a 300 cm (por defecto 200); paso de 1 cm", "24"],
                ["Mesa de estudio exterior (exterior-study)", "Forma: rectangular o hexagonal. Capacidad: 4, 6 u 8. Sombrilla: ninguna, abierta o cerrada. Acabado: madera o acero", "Largo de 120 a 300 cm y ancho de 90 a 200 cm, solo en la forma rectangular", "36"],
                ["Caja musical (music-box)", "Diseño: abanico, floral, llamas, mandala o rombos. Tamaño: pequeña (110 × 80 × 65 mm), mediana (150 × 110 × 85 mm) o grande (200 × 140 × 105 mm)", "Ninguna; el diseñador de pines acepta una melodía, el tempo y el diámetro del cilindro", "15"],
                ["Chasis de dron (drone-frame)", "Configuración: True X, Dead cat o hexacóptero. Hélice: 3, 4 o 5 pulgadas. Brazos: fijos o plegables con pivote y seguro. Bahía de carga útil: sin o con", "Ninguna", "36"]],
               [100, 150, 150, CW - 400], "Parámetros controlados por el cliente en cada familia de producto", "t_params",
               note=f"Fuente: {G} (2026a, 2026b).")
    s += H("7.1.1 Mobiliario de estudio para pasillo", 2)
    s += [P(f"El equipo de interior diseñó el mobiliario de estudio como una familia con dos tipos de pieza que se eligen según el espacio disponible {c('b', loc='tools/model-generators/interior')}. "
            "El escritorio compacto tiene el tablero a 740 mm de altura, con esquinas redondeadas, sobre cuatro patas de 50 × 50 × 715 mm unidas por largueros, una cajonera opcional de 300 mm con tirador y una silla con el asiento a 450 mm que puede guardarse bajo el tablero. "
            "La mesa abatible de pared se compone de un panel de anclaje, un tablero que se pliega, dos bisagras industriales, dos brazos plegables y dos amortiguadores de gas; con las medidas por defecto ocupa 1.600 × 600 mm en planta cuando está desplegada. "
            "Ambos tipos admiten un cajón de pared y accesorios de iluminación LED y carga USB-C. El comprador declara además el ancho del pasillo, y el generador limita el fondo del mueble para dejar libres 90 cm de circulación "
            "(y 40 cm adicionales para la silla en el escritorio compacto), con un fondo mínimo de 30 cm. De este modo la geometría que se muestra siempre cabe en el espacio informado.")]
    s += H("7.1.2 Muebles de estudio, exterior", 2)
    s += [P(f"El equipo de exterior portó a Python la geometría que producía el macro de Autodesk Inventor <i>MacroMuebleYPlanos</i> {c('b', loc='tools/model-generators/exterior')}. "
            "El generador produce una mesa rectangular o hexagonal para cuatro, seis u ocho personas, con bancas, tornillería, plato de base y sombrilla abierta o cerrada, y la mesa rectangular admite largo y ancho paramétricos. "
            "Los planos de despiece y de armado del macro se reescribieron como parte del plano normalizado que produce el constructor de catálogo, y los colores de la biblioteca de materiales de Inventor se sustituyeron por valores RGB equivalentes. "
            "El generador se incorporó el 7 de diciembre, y el 14 de diciembre se añadió el largo y ancho paramétricos.")]
    s += H("7.1.3 Cajas de música", 2)
    s += [P(f"El equipo de cajas de música definió cinco diseños de tapa en tres tamaños, con pared de 3 mm, caja, tapa con bisagra y pasador. Partió de 15 archivos STEP de entre 2 y 14 MB y hasta 44 piezas, que también sirvieron como banco de pruebas del estudio previo del PDF tridimensional {c('b', loc='spikes/pdf3d')}. "
            "El modelo pasó después a generarse por código (módulo <i>caja_parametrica</i>), convertido a build123d desde el código CadQuery del equipo, y dejó de depender de los archivos de origen."),
          P(f"La página de cada caja incorpora además un diseñador de pines, que cumple el requisito de convertir una melodía en posiciones paramétricas de pines sobre el cilindro {c('c', loc='src/lib/music')}. La persona escribe la melodía con letras o con nombres en español (Do, Re, Mi, Fa, Sol, La, Si), "
            "con duraciones en pasos y silencios, o elige un ejemplo (<i>Himno a la alegría</i>, <i>Estrellita</i> o <i>Para Elisa</i>). El algoritmo asigna cada nota a uno de los 18 dientes de un peine afinado en Do mayor (de Do4 a Fa6), calcula para cada pin su ángulo, su posición axial y su longitud de arco según el diámetro del cilindro (26 mm por defecto), "
            "el largo útil (60 mm), el margen y el diámetro del pin, y estima el tiempo de una vuelta según el tempo. Advierte cuando dos pines quedan demasiado próximos. El resultado se muestra en un tambor tridimensional que gira, en el desarrollo plano del cilindro y en una tabla, y se descarga como archivo CSV para el micromecanizado.")]
    s += H("7.1.4 Chasis de dron", 2)
    s += [P(f"El producto de dron parte de los seis ensamblajes que el equipo de drones modeló con CadQuery (True X y Dead cat, en hélices de 3, 4 y 5 pulgadas), cada uno con 18 piezas con nombre: cuatro brazos, placas de núcleo inferior y superior, tapa, placas laterales para la cámara y separadores {c('b', loc='tools/model-generators/drones-cadquery')}. "
            "El constructor importa esos archivos STEP y les añade por código dos opciones que definió la gerencia: brazos plegables, con un pivote y un seguro por cada brazo, y una bahía de carga útil, una bandeja colgada bajo la placa inferior con cuatro separadores. "
            "El hexacóptero no tiene archivos de origen: el constructor lo genera por código, con dos placas de núcleo, seis brazos a 60 grados, soportes de motor y separadores, y el radio de los brazos crece con la hélice para que las hélices vecinas no se crucen. Las combinaciones de configuración, hélice, tipo de brazo y bahía dan 36 modelos, con la diagonal definida por el tamaño de la hélice. "
            f"El producto reemplazó a los tres chasis genéricos iniciales y su procedimiento de fabricación contempla el corte por control numérico de las placas, el ajuste de brazos Dead cat, el corte y la fijación de los seis brazos del hexacóptero, el montaje de los pivotes plegables, la fabricación de la bahía, el ensamble, el empaque y el transporte {c('a', loc='seed.py')}. "
            f"El equipo de desarrollo entregó al de drones una guía de modelos: formato STEP AP214 o AP242, unidades en milímetros, hasta 100 piezas, nombres y colores por pieza, origen en el centro de la base y eje Z hacia arriba {c('d', loc='docs/phase5/03')}.")]
    imgs = [Image(IMG + "mueble-interior.png", 36 * mm, 26 * mm), Image(IMG + "mueble-exterior.png", 36 * mm, 29 * mm),
            Image(IMG + "caja-musical.png", 41 * mm, 26 * mm), Image(IMG + "chasis-dron.png", 39 * mm, 27 * mm)]
    t = Table([imgs, [P("a) Interior", "body0"), P("b) Exterior", "body0"), P("c) Caja musical", "body0"), P("d) Dron", "body0")]], colWidths=[CW / 4] * 4)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, 0), "MIDDLE")]))
    s += figure(t, "Imágenes de categoría de la interfaz web", "f_cat", note=f"Archivos de <i>public/categorias</i>. Fuente: {G} (2026c).")

    # ----------------------------------------------------------------- 6.2
    s += H("7.2 Datos y reglas de negocio", 1)
    s += H("7.2.1 Modelo de datos", 2)
    s += [P(f"La base de datos es PostgreSQL y tiene 21 tablas, definidas en una migración inicial con 3 funciones, 9 disparadores y 67 índices, que reproduce el esquema de diseño sentencia por sentencia {c('a', 'd', loc='0001_initial_schema; schema.sql')}. Dos migraciones posteriores añadieron los datos de proveedor de cada material (0002) y el rol de vendedor con la propiedad de los productos (0003). "
            "Muchas reglas se aplican en la propia base: estados válidos mediante restricciones, cantidades no negativas, la condición <i>reservado ≤ existente</i> sobre el inventario, un solo pedido por cotización y disparadores que impiden modificar las copias congeladas de una cotización. "
            "El dinero y las cantidades se guardan como NUMERIC, las fechas como TIMESTAMPTZ y los identificadores como UUID. El Anexo B lista las 21 tablas.")]
    s += H("7.2.2 Ciclo de vida de una cotización", 2)
    s += [P(f"Una cotización pasa por diez estados: PENDING, CALCULATING, GENERATING_CAD, GENERATING_PDF, SENDING_EMAIL, SENT, ACCEPTED, EXPIRED, FAILED y REQUIRES_REVIEW. ACCEPTED, EXPIRED y FAILED son estados terminales {c('d', loc='docs/phase1/04-state-machines.md')}. "
            f"La {ref('f_estados')} muestra el flujo principal y las salidas. Al crearse la cotización se crea, en la misma transacción, el trabajo que la procesará.")]
    s += figure(Diagram(112, state_machine), "Estados de una cotización", "f_estados", note=f"Los estados terminales no tienen transiciones de salida. Adaptado de {G} (2026d, docs/phase1/04-state-machines.md).")
    s += H("7.2.3 Cola de trabajos", 2)
    s += [P(f"La cola es la tabla <i>jobs</i> de PostgreSQL. Un proceso consumidor reclama un trabajo con <i>FOR UPDATE SKIP LOCKED</i> (PostgreSQL Global Development Group, 2024), lo ejecuta fuera de la transacción de reclamo y registra el resultado en otra. "
            f"El sistema reintenta con retroceso exponencial y recupera los trabajos atascados {c('a', loc='app/modules')}. La {ref('t_reintentos')} resume la política de reintentos.")]
    s += table([["Tipo de trabajo", "Intentos", "Retroceso (base; tope)", "Al agotar los intentos"],
                ["CALCULATE_QUOTATION", "3", "30 s; 5 min", "Cotización FAILED; los errores de datos no se reintentan"],
                ["GENERATE_CAD_PDF", "3", "1 min; 10 min", "Cotización FAILED con mensaje seguro"],
                ["SEND_QUOTATION_EMAIL", "6", "1 min; 1 h", "Cotización FAILED; el PDF se conserva hasta su retención"],
                ["SEND_ORDER_CONFIRMATION_EMAIL", "6", "1 min; 1 h", "El pedido sigue CONFIRMED; se avisa a los administradores"]],
               [140, 50, 100, CW - 290], "Política de reintentos de la cola de trabajos", "t_reintentos",
               note=f"Valores iniciales configurables. Fuente: {G} (2026d, docs/phase3/04-reliability-and-security-policy.md).")
    s += H("7.2.4 Planificación de la producción", 2)
    s += [P(f"El motor de planificación modela las operaciones como un grafo acíclico dirigido y aplica el método de la ruta crítica de la sección 3.3 sobre un calendario de días hábiles, de lunes a viernes y sin festivos {c('d', loc='docs/phase2/02-scheduling-engine.md')}. "
            "El empaque y el transporte se modelaron como operaciones que dependen del ensamblaje. Cuando falta un material, el motor genera una operación de compra por cotización, dimensionada al faltante agregado, que precede a toda operación que lo consume. "
            "La cantidad de un componente multiplica el consumo de material, pero no la duración de su operación."),
          P(f"Las {ref('f_g1')} y {ref('f_g2')} reproducen dos de los quince escenarios de prueba del motor. En el primero todo el material está disponible. La mesa (5 días) y la silla (3 días) se fabrican en paralelo, el ensamblaje comienza el día 5 "
            "y el total es de 10 días hábiles, y no los 13 que resultarían de sumar las cinco duraciones. En el segundo la madera de la silla tarda 6 días en llegar, el ensamblaje espera y el total asciende a 14 días.")]
    g1 = gantt([("Fabricar mesa (T1)", 0, 5, SLATE), ("Fabricar silla (C1)", 0, 3, SLATE), ("Ensamblaje (F1)", 5, 6, ACCENT), ("Empaque (F2)", 6, 7, GOLD), ("Transporte (F3)", 7, 10, MOSS)], 10, "")
    g2 = gantt([("Compra de madera (P)", 0, 6, FAINT), ("Fabricar mesa (T1)", 0, 5, SLATE), ("Fabricar silla (C1)", 6, 9, SLATE), ("Ensamblaje (F1)", 9, 10, ACCENT), ("Empaque (F2)", 10, 11, GOLD), ("Transporte (F3)", 11, 14, MOSS)], 14, "")
    s += figure(g1, "Escenario 1: todo el material disponible (10 días hábiles)", "f_g1", note=f"Duraciones de ejemplo, marcadas como valores provisionales en la fuente. Fuente: {G} (2026d, docs/phase2/02-scheduling-engine.md).")
    s += figure(g2, "Escenario 6: la madera de la silla tarda 6 días (14 días hábiles)", "f_g2", note="Mismas duraciones del escenario 1, con una operación de compra previa a la fabricación de la silla.")
    s += [P("Si falta un dato necesario, por ejemplo el tiempo de compra de un material sin valor de respaldo, el motor no lo toma como cero. El resultado se marca como no disponible, "
            "la cotización pasa a revisión y la cota inferior calculada se presenta como tal.")]
    s += H("7.2.5 Cálculo del precio", 2)
    s += [P("El precio total se compone de materiales, ensamblaje, fabricación y adicionales. El costo de materiales es la suma, sobre cada material, de la cantidad por el precio unitario. "
            f"Los precios, tarifas, márgenes e impuestos son datos administrados en tablas con vigencia y trazabilidad {c('d', loc='docs/phase2')}. "
            "Si un precio no existe o es cero, el indicador <i>pricing_configured</i> queda en falso y el sistema lo advierte. La cotización guarda una copia del precio, de las reglas aplicadas y de los supuestos, "
            "de modo que un cambio posterior de precios no altera lo ofrecido.")]
    s += H("7.2.6 Confirmación y reserva de inventario", 2)
    s += [P(f"El enlace del correo contiene un token de 256 bits, del que solo se guarda el resumen SHA-256. La solicitud GET únicamente muestra la cotización, para que un analizador automático de enlaces no reserve inventario. "
            f"La confirmación es una solicitud POST que además exige la sesión del dueño de la cotización {c('d', loc='docs/phase2/03-confirmation-and-reservation.md')}. "
            f"La transacción usa el nivel READ COMMITTED con bloqueos de fila siempre en el mismo orden, para evitar interbloqueos. La {ref('t_confirmacion')} enumera sus pasos.")]
    s += table([["Paso", "Acción"],
                ["1", "Bloquear el token por su resumen"],
                ["2", "Bloquear la cotización y verificar que pertenece a quien confirma"],
                ["3", "Si ya existe un pedido para la cotización, devolverlo (idempotencia)"],
                ["4", "Rechazar si el token fue revocado, venció o la cotización no está en estado SENT"],
                ["5", "Bloquear los materiales en orden de identificador y comprobar el inventario vigente"],
                ["6", "Si algo falta, no reservar nada y rechazar (política REJECT)"],
                ["7", "Reservar, crear el pedido y sus filas de reserva, marcar la cotización ACCEPTED y programar el correo de confirmación"]],
               [30, CW - 30], "Pasos de la transacción de confirmación", "t_confirmacion", note=f"Fuente: {G} (2026d, docs/phase2/03-confirmation-and-reservation.md).")
    s += [P("El diseño cubre dos situaciones. Si dos pedidos compiten por el último material, el orden fijo de bloqueos hace que solo uno lo reserve, y la restricción <i>reservado ≤ existente</i> actúa como defensa final. "
            "Si una persona confirma dos veces, o el navegador reintenta, recibe el mismo pedido, porque <i>orders.quotation_id</i> es único. El documento de diseño define trece pruebas de concurrencia (C1 a C13) para estos casos.")]

    s += H("7.2.7 Proveedores, rol de vendedor e informe de manufactura", 2)
    s += [P(f"Cada material admite un proveedor con nombre, teléfono, dirección y enlace de compra, que el administrador captura en el formulario de materiales {c('a', loc='migración 0002')}. "
            f"Con esos datos, el servicio produce para cada cotización un informe de manufactura y costos {c('a', loc='GET /admin/quotations/{id}/manufacturing-report')} que reúne tres elementos: "
            "la matriz de costos de materia prima, con cantidad requerida, precio unitario, subtotal y proveedor de cada material; la hoja de tiempos de proceso, con la duración, el día de inicio y de fin de cada operación y su pertenencia a la ruta crítica, "
            "calculada con el motor de planificación; y el precio final con su desglose y la fecha estimada de entrega. Los precios cargados hasta ahora son valores de referencia que el equipo industrial reemplaza con sus cotizaciones y enlaces reales mediante el mismo formulario."),
          P(f"Un tercer perfil de usuario, el vendedor, puede registrar sus propios productos y los parámetros de medidas relativas desde un panel propio {c('a', loc='migración 0003; app/modules/admin/seller_api.py')}. "
            "El producto de un vendedor se crea inactivo y solo llega a los clientes cuando un administrador lo revisa y lo activa, y el vendedor únicamente ve y modifica sus propios productos mientras estén inactivos.")]

    # ----------------------------------------------------------------- 6.3
    s += H("7.3 Aplicación web", 1)
    s += [P(f"El equipo de desarrollo construyó la interfaz con Next.js y TypeScript. Tiene 21 páginas {c('c')}: inicio y catálogo públicos, autenticación, configurador, cotizaciones con seguimiento de progreso, historial y detalle, confirmación, pedidos, cuenta, el panel del vendedor y las pantallas de administración. "
            "El catálogo, el detalle de producto y su modelo tridimensional son públicos, y solo cotizar exige sesión. El catálogo incluye un buscador por nombre y categoría. El configurador se arma con las definiciones de parámetros que entrega el servicio: lista desplegable para las opciones, casilla para los indicadores, campo numérico con deslizador para las medidas "
            "y muestras de color para los acabados, que cambian el color del modelo en el visor. El frontend valida para responder de inmediato, y la validación definitiva la hace el servidor."),
          P("El visor tridimensional usa Three.js y se carga solo en las páginas que muestran un modelo. Incluye un control de despiece que separa las piezas a lo largo de ejes para ver el ensamble y recomponerlo. "
            "El detalle de la cotización muestra los parámetros elegidos con su unidad y las dimensiones generales del modelo (largo, fondo y alto), ofrece la descarga del plano y presenta, para el administrador, el informe de manufactura y costos. "
            "Un proxy de mismo origen reenvía las solicitudes <i>/api/v1/*</i> al servicio, con lo que la cookie de sesión se conserva al recargar la página. La interfaz está en español y usa la marca Nexora.")]

    # ----------------------------------------------------------------- 6.4
    s += H("7.4 Generación de modelos y planos", 1)
    s += H("7.4.1 Del macro de Inventor al catálogo precalculado", 2)
    s += [P(f"El diseño original suponía un servidor Windows con Autodesk Inventor que actualizara un modelo parametrizado y exportara un PDF por cada cotización. Ese componente era el riesgo técnico más alto del registro, con probabilidad e impacto altos {c('d', loc='docs/99-review-risks-roadmap.md, R1')}. "
            f"El 7 de diciembre el equipo realizó un estudio previo que demostró que es posible producir un PDF con modelo tridimensional en Linux, sin Inventor, a partir de archivos STEP o de geometría escrita en código {c('b', loc='spikes/pdf3d/INFORME.md')}. "
            f"Con esos resultados, el 8 de diciembre se aceptó el ADR-004, que reemplaza la generación por solicitud con un catálogo precalculado en un bucket de almacenamiento {c('d', loc='ADR-004')}. La {ref('t_spike')} recoge las mediciones del estudio.")]
    s += table([["Medida", "Resultado"],
                ["Modelos probados", "15 cajas musicales (STEP de 2 a 14 MB, hasta 44 piezas) y una mesa procedural"],
                ["PDF más pesado (tolerancia de 0,1 mm)", "271 KB con U3D; 574 KB con PRC; el límite de adjunto es de 3,5 MB"],
                ["Tiempo del modelo más pesado", "Cerca de 11,5 s y 0,9 GB de memoria por proceso"],
                ["Reproducción limpia", "Contenedor Ubuntu 24.04 sin GPU ni red"],
                ["Verificación en Acrobat Reader de escritorio", "Una persona confirmó el 3D, las vistas con nombre y el árbol de piezas; U3D y PRC se vieron igual"]],
               [170, CW - 170], "Mediciones del estudio previo del PDF tridimensional", "t_spike", note=f"Medidas por el equipo, no repetidas al elaborar este informe. Fuente: {G} (2026b, spikes/pdf3d/INFORME.md; 2026d, ADR-004).")
    s += H("7.4.2 Constructor de catálogo", 2)
    s += [P(f"El constructor genera, para cada combinación de cada grupo, un PDF (plano técnico y modelo en U3D), un GLB y un póster JPEG. Sube los archivos a un bucket privado bajo un prefijo versionado y escribe un manifiesto; el archivo <i>current.json</i> se escribe al final, de modo que una subida fallida deja vigente la versión anterior {c('b', loc='tools/catalog-builder')}. "
            "El servicio busca cada cotización en el manifiesto por la pareja (plantilla, parámetros). Si la combinación no existe, devuelve un error explícito y no un valor por defecto. "
            f"La {ref('t_catalogo')} resume las mediciones de construcción del catálogo.")]
    s += table([["Medida", "Valor"],
                ["15 cajas musicales (un proceso)", "80 s dentro del proceso; 90,7 s de reloj; de 2 a 9 s por caja"],
                ["Catálogo completo (15 cajas y 36 mesas exteriores)", "144,7 s dentro del proceso; 150,7 s de reloj"],
                ["Tamaño de un GLB", "de 152 KB a 1,03 MB (el contrato exige menos de 3 MB)"],
                ["Subida simulada a S3 (153 archivos)", "Correcta; una segunda subida de la misma versión aborta sin escribir"]],
               [190, CW - 190], "Mediciones del constructor de catálogo", "t_catalogo", note=f"Portátil de 8 núcleos con carga ajena alta. Fuente: {G} (2026b, tools/catalog-builder/README).")
    s += H("7.4.3 Plano técnico", 2)
    s += [P(f"El PDF que recibe el cliente es un plano normalizado. Su primera hoja, en formato A4 apaisado, contiene las vistas frontal, superior y lateral izquierda en primer diedro a una escala normalizada elegida para que quepan, "
            "las cotas generales de largo, fondo y alto, una vista isométrica, notas y el cuadro de rotulación. Siguen una lista de piezas con cantidad, envolvente y color, un despiece con ocho tipos de pieza por hoja, la vista de despiece del ensamble, "
            "la ficha de datos mecatrónicos y, como última página, el modelo tridimensional en U3D con vistas predefinidas "
            f"{c('b', loc='drawing.py; mechatronics.py')}. Las vistas se generan con VTK en proyección paralela, a 4 píxeles por punto, de modo que cada píxel equivale a una medida exacta y las cotas se dibujan encima. "
            "Cada dimensión es la envolvente, alineada con los ejes, de las mismas mallas que alimentan el visor y el GLB, y por eso el plano y el modelo coinciden. "
            "El backend extrae las dimensiones generales del manifiesto y las incorpora a la cotización, a la pantalla de detalle y al correo.")]
    s += H("7.4.4 Generación bajo demanda de medidas libres", 2)
    s += [P(f"Cuando la medida elegida no pertenece al catálogo precalculado, el backend llama a <i>POST /ondemand/model</i> del servicio de generación {c('b', loc='service/app.py')}. El servicio resuelve el grupo y la clave canónica sin construir nada, consulta la caché de S3 y solo construye si no hay acierto. "
            "Una sola construcción produce el GLB y el plano a partir de la misma malla, y ambos se guardan bajo <i>catalog/ondemand/&lt;grupo&gt;/&lt;clave&gt;</i>. La interfaz exige una credencial de portador, comparada en tiempo constante, y una lista de plantillas permitidas. "
            "")]

    s += H("7.4.5 Plano en DWG con AutoCAD", 2)
    s += [P(f"Además del PDF, el constructor produce el plano en DWG, el formato nativo de AutoCAD. Un script de Visual Basic (<i>GenerarPlano.vbs</i>) escribe una secuencia de órdenes y ejecuta <i>accoreconsole.exe</i>, el motor de AutoCAD sin interfaz gráfica, que dibuja las vistas acotadas del modelo {c('b', loc='autocad.py; tools/autocad')}. "
            "La función se activa en equipos Windows con AutoCAD instalado y, en cualquier otro entorno, el constructor omite el DWG y conserva el PDF.")]
    s += H("7.4.6 Ficha mecatrónica y exportación a carpeta", 2)
    s += [P(f"Para cada familia, el constructor añade al PDF una ficha de datos mecatrónicos con los componentes electrónicos comerciales asociados {c('b', loc='mechatronics.py')}. En las mesas de exterior incluye panel solar, controlador de carga, batería, cargadores USB con protección IP65 e iluminación LED. "
            "En el mobiliario de pasillo, la tira LED, el módulo USB-C, la fuente y el sensor de presencia, y, en la mesa abatible, las bisagras industriales, los amortiguadores de gas y la cerradura electromagnética opcional. "
            "En el chasis de dron, los motores, el variador, el controlador de vuelo, la batería y la cámara según el tamaño de hélice, y en las variantes con bahía, el gimbal o sensor de carga. "
            f"El comando <i>catalog-builder export</i> convierte la salida del constructor en una carpeta ordenada con un subdirectorio por combinación, que contiene el modelo (<i>modelo.glb</i>), el plano (<i>plano.pdf</i>), la vista (<i>vista.jpg</i>) y los parámetros (<i>parametros.json</i>), junto con un índice <i>indice.csv</i> de todas las combinaciones con su tamaño general {c('b', loc='export.py')}.")]

    # ----------------------------------------------------------------- 6.5
    s += H("7.5 Infraestructura, automatización y seguridad", 1)
    s += H("7.5.1 Arquitectura de ejecución", 2)
    s += [P(f"La {ref('f_arq')} muestra los componentes en ejecución. El archivo de Compose levanta ocho servicios: <i>postgres</i>, <i>mailpit</i>, <i>migrate</i>, <i>backend</i>, <i>quotation-worker</i>, <i>email-worker</i>, <i>mock-cad-worker</i> y <i>frontend</i>. "
            f"Un archivo adicional añade MinIO como bucket local {c('d', loc='docker-compose')}. Con los cuatro repositorios clonados como hermanos y las variables de entorno copiadas de los ejemplos, un solo comando levanta la plataforma.")]
    s += figure(Diagram(244, arch_map), "Componentes de la plataforma en ejecución", "f_arq", note=f"Los colores de la leyenda identifican el repositorio de origen. Fuente: {G} (2026d, README y guía de despliegue en Railway).")
    s += H("7.5.2 Integración continua", 2)
    s += [P(f"Cada repositorio tiene su propio flujo de GitHub Actions. La {ref('t_ci')} resume lo que verifica cada uno.")]
    s += table([["Repositorio", "Verificaciones"],
                ["platform", "Enlaces relativos; renderizado de diagramas Mermaid; aplicación de <i>schema.sql</i> sobre PostgreSQL 16 (21 tablas y 9 disparadores); contratos OpenAPI y esquemas JSON con 11 ejemplos; <i>docker compose config</i>; ausencia de archivos <i>.env</i> y claves privadas"],
                ["backend", "Formato y análisis estático (ruff), tipos (mypy), límites entre módulos (import-linter), <i>alembic upgrade</i> y <i>alembic check</i> sobre una base vacía, pruebas con PostgreSQL y construcción de la imagen"],
                ["frontend", "ESLint, Prettier, <i>tsc</i>, pruebas unitarias, <i>api:check</i> (tipos generados contra OpenAPI), compilación y una prueba de humo de extremo a extremo con Playwright contra una API simulada"],
                ["cad-worker", "Tres flujos: el del worker simulado, el del constructor de catálogo (pruebas, tipos y construcción de la imagen de producción con generación de un grupo de demostración) y el de publicación del catálogo en el bucket"]],
               [70, CW - 70], "Verificaciones de la integración continua por repositorio", "t_ci", note=f"Fuente: archivos <i>.github/workflows</i> de {G} (2026a–2026d).")
    s += H("7.5.3 Despliegue", 2)
    s += [P(f"La primera ejecución real fue el 9 de diciembre de 2026 en Railway, con cuatro servicios de código y una base de datos con volumen de 500 MB {c('d', loc='guía de despliegue en Railway')}. "
            "La guía de despliegue documenta la configuración de cada servicio, las variables de entorno, la inicialización de datos y el restablecimiento de la contraseña del administrador mediante una transacción. "
            "El mismo conjunto de servicios se ejecuta en local con Docker Compose y MinIO como bucket, de modo que cualquier integrante puede revisar la plataforma completa con un solo comando.")]
    s += [P("El 18 de diciembre se publicó la plataforma en planes gratuitos, en <i>https://nexora-five-vert.vercel.app</i>, como describe <i>deploy/README.md</i>: la web en Vercel, la API con sus dos workers y el generador de modelos en Render, la base de datos en Neon, los archivos en Supabase Storage y el correo por Brevo. "
            "Al arrancar, la API carga en pesos los materiales, procesos, tarifas, margen e IVA del informe de manufactura y costos. Los 111 modelos del catálogo quedaron subidos al almacenamiento. "
            "Los servicios gratuitos se apagan tras 15 minutos sin visitas, por lo que la primera respuesta tarda alrededor de un minuto.")]
    s += H("7.5.4 Correo electrónico", 2)
    s += [P(f"El envío de correos pasa por la interfaz <i>EmailSender</i>, con una implementación SMTP para desarrollo local (Mailpit) y otra que usa la interfaz HTTP de Brevo. El plan gratuito de Railway bloquea los puertos SMTP 25, 465 y 587, y por eso el ADR-003 del 7 de diciembre adoptó Brevo {c('d', loc='ADR-003')}. "
            "Con Brevo el adjunto se limita a 3,5 MB. El ADR descartó Resend, que sin dominio verificado solo entrega a la cuenta propietaria, un relé SMTP en un plan de pago, Amazon SES, Postmark y SendGrid. "
            "El documento recomienda, para producción, un dominio propio con SPF, DKIM y DMARC.")]
    s += H("7.5.5 Controles de seguridad", 2)
    s += [P(f"La {ref('t_seg')} resume los controles de seguridad que el equipo documentó e implementó.")]
    s += table([["Área", "Control"],
                ["Contraseñas", "Argon2id (Biryukov et al., 2021), mínimo de 12 caracteres, sin reglas de composición y nunca registradas"],
                ["Tokens", "256 bits de entropía; solo se guarda el resumen; un solo uso y con vencimiento"],
                ["Registros", "Rutas con plantilla, sin cuerpos ni consultas, y sin registro de acceso para no imprimir tokens"],
                ["Frontera", "Proxy de mismo origen; CORS vacío por defecto; secreto compartido opcional; tope de cuerpo de 2 MB"],
                ["Datos", "Consultas parametrizadas; el cliente no aporta precios ni cantidades de material"],
                ["Configuración", "El servicio se niega a arrancar en producción con una clave igual a <i>replace_me</i> o de menos de 32 caracteres"],
                ["Catálogo público", "Descarga limitada por IP, con un proxy de confianza para obtener la IP real"]],
               [90, CW - 90], "Controles de seguridad documentados", "t_seg", note=f"Fuente: {G} (2026a, README; 2026d, docs/phase3/04-reliability-and-security-policy.md).")

    # ----------------------------------------------------------------- 6.6
    s += H("7.6 Recorrido de una solicitud", 1)
    s += [P("Una persona registrada elige en el configurador una mesa abatible de pared de 140 cm de largo, con luz LED y carga USB-C, y declara que su pasillo mide 130 cm de ancho. "
            "El frontend envía la configuración y el servicio la valida, normaliza los valores (los números se guardan como cadenas decimales canónicas) y los traduce a los parámetros del modelo. "
            "Después crea la cotización y su trabajo de cálculo en una sola transacción."),
          P("El proceso de cálculo expande la lista de materiales con los parámetros, incluidas las operaciones condicionales del tipo de mueble (panel de pared, bisagras y amortiguadores, luz LED), suma la demanda, la compara con el inventario, genera las compras faltantes, "
            "calcula el calendario sobre el grafo y aplica el precio. Guarda todo como copia congelada. Como 140 cm no es una combinación precalculada, el servicio solicita al constructor el GLB y el plano, que este produce desde la misma malla, guarda en la caché y devuelve junto con las dimensiones generales. "
            "El sistema envía entonces un correo con el resumen, los parámetros y dimensiones, el precio, las estimaciones por etapa y el plano adjunto. La persona abre el enlace, revisa la cotización, ve el modelo con su despiece y confirma. "
            "Si todo el material está disponible, el sistema lo reserva, crea el pedido y envía la confirmación. Si falta material de cualquier componente, no reserva nada y pide una cotización actualizada. "
            "El administrador, por su parte, abre el informe de manufactura de esa cotización y obtiene la matriz de costos con los proveedores, los tiempos de proceso y el precio final.")]
    return s
