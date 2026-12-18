# -*- coding: utf-8 -*-
from lib import *
from sec1 import c, G


def sec6():
    s = []
    s += H("6. Aportes individuales de los integrantes")
    s += [P(f"Esta sección recoge el aporte de cada integrante, tal como lo consignó en el documento de entrega final {c('f')}. Se organiza por equipo de trabajo: cajas musicales (6.1), muebles de exterior (6.2), "
            f"desarrollo de la plataforma (6.3) y chasis de drones (6.4). La {ref('t_aportes')} resume la contribución principal de cada persona y los apartados siguientes la describen con detalle.")]
    rows = [["Integrante", "Equipo", "Contribución principal"],
            ["José Manuel Robles Rey", "Cajas musicales", "Modelado de 15 cajas en Inventor, planos y conversión a modelos paramétricos con CadQuery"],
            ["Gabriel Felipe González Bohórquez", "Cajas musicales", "Integración del modelo paramétrico en el catálogo de la plataforma y validación de las 15 combinaciones"],
            ["Andrés Gustavo Pinilla Martínez", "Cajas musicales", "Diseño electrónico en KiCad, placas, ensamble de la caja eléctrica y del mecanismo de la caja mecánica"],
            ["Guillermo Andrés Ruiz Ortegón", "Cajas musicales", "Algoritmo que convierte una pista de audio en el diseño del peine y del cilindro, con Excel y modelos STEP"],
            ["Juan Fernando Casas Acosta", "Muebles de exterior", "Macro VBA de Inventor con modelo y dos planos; versión con medidas y forma circular"],
            ["Alejandro Vargas Rojas", "Muebles de exterior", "Gestión en ClickUp, bocetos, modelo inicial y código orientado a la recepción de datos de la web"],
            ["Julian David Osorio Amaya", "Exterior y desarrollo", "Adaptación del macro a Python; arquitectura, repositorios, MVP, catálogo 3D y modelos de interior"],
            ["Juan Esteban Cristiano", "Desarrollo", "Despliegue en Railway, categorías, productos de prueba y parametrización de medidas libres"],
            ["Luis Rodrigo Rivera", "Desarrollo", "API de Brevo, diseño del correo y presentación de los datos de cada producto"],
            ["Juan Esteban Muñoz Muñoz", "Desarrollo", "Máquina virtual con Inventor, automatización COM, servidor de modelos y mejoras de interfaz"],
            ["Iván David Molina Leguízamo", "Chasis de drones", "Planificación en ClickUp, bosquejos y modelado detallado en Inventor con exportaciones STEP"],
            ["Sergio Enrique Herrera Galvis", "Chasis de drones", "Normativa, nomenclatura CAD, tipos de chasis, requisitos y jerarquía de módulos"],
            ["Willian Fernando Jula Diaz", "Chasis de drones", "Investigación, mapas mentales, estructura del repositorio y nomenclatura de archivos CAD"],
            ["Niuman Santiago Fontecha Silva", "Chasis de drones", "Geometrías True X y Deadcat, modelo paramétrico en CadQuery y cotización de fabricación"]]
    s += table(rows, [104, 70, CW - 174], "Resumen de los aportes individuales", "t_aportes", note=f"Fuente: {G} (2026f).")
    s += [P("El documento de entrega final no incluye una descripción del aporte de Jason Ruiz, quien figura en los cuadros de conformación de los equipos de interior y exterior (Computación Gráfica 2026-2S, 2026e).", "body0")]

    s += H("6.1 Cajas musicales", 1)
    s += H("José Manuel Robles Rey", 2)
    s += [P("Realizó el modelado preliminar de las cajas musicales en Autodesk Inventor. Desarrolló 15 modelos correspondientes a cinco diseños (llamas, mandala, flores, rombos y abanico), cada uno en tres tamaños (pequeño, mediano y grande), "
            "y elaboró los planos generales de cada modelo con sus dimensiones principales. Siguiendo la sugerencia del docente, investigó alternativas para parametrizar los modelos de modo que el cliente pudiera elegir las dimensiones principales. "
            "Entre los programas de modelado gratuitos y de bajo consumo evaluados, por su posible uso en máquinas virtuales, seleccionó CadQuery, una herramienta de modelado basada en código Python. "
            "Con apoyo de la inteligencia artificial Claude, convirtió los modelos de Inventor a código CadQuery y obtuvo así modelos paramétricos y el código que genera los planos según el diseño y los parámetros de entrada.")]
    s += H("Gabriel Felipe González Bohórquez", 2)
    s += [P("Integró los modelos paramétricos en la plataforma. Trabajó sobre el repositorio del constructor de catálogo, donde el grupo de cajas musicales dejó de importar archivos STEP fijos y pasó a construir la geometría por código "
            "a partir de los parámetros elegidos. Validó que los modelos generados funcionaran en todo el proceso de producción del catálogo: ajustó la construcción de las esquinas redondeadas del diseño floral, "
            "afinó la verificación del plano tridimensional del diseño mandala en tamaño pequeño y reescribió las pruebas automáticas para el nuevo flujo paramétrico. "
            "Comprobó que las quince combinaciones se generan con su modelo 3D, su plano y su previsualización, y que la totalidad de las pruebas automatizadas se superan sin conflictos con la rama principal.")]
    s += H("Andrés Gustavo Pinilla Martínez", 2)
    s += [P("Se encargó del diseño electrónico y del modelado tridimensional de las dos versiones de la caja musical. Definió con el grupo el alcance de cada versión: la caja mecánica, con un motor que hace girar un cilindro con pines sobre un peine de acero, "
            "y la caja eléctrica, un reproductor que guarda hasta 20 canciones cargadas por USB, que se elige con botones y mantiene la tapa siempre cerrada. Diseñó en KiCad los circuitos de ambas: la versión eléctrica con una Raspberry Pi Pico (RP2040), "
            "pantalla OLED por I2C, cinco pulsadores y un amplificador I2S MAX98357A, con batería LiPo y módulo de carga TP4056; la versión mecánica con un microcontrolador ATtiny1616 que controla un motor N20 con encoder mediante un MOSFET, "
            "alimentación con dos pilas AA, protección, regulación a 3,3 V, sensor de tapa (reed switch con imán) y conector UPDI. Diseñó las placas con enrutamiento, planos de tierra y agujeros de montaje, las revisó con la verificación de reglas de diseño (DRC) de KiCad "
            "y generó los archivos Gerber y el modelo STEP de cada una."),
          P("Con base en la caja Rombos pequeña, armó el ensamble tridimensional de la caja eléctrica: abrió en la tapa una ventana para la pantalla y cinco agujeros para los botones, creó las tapas de los pulsadores y la perilla, y verificó la ausencia de interferencias. "
            "Para la caja mecánica modeló el ensamble completo en STEP con un peine de 18 notas (de Do5 a Fa7) con lengüetas de 13 a 30 mm, un cilindro de 18 mm de diámetro con 14 pines (melodía de ejemplo «Estrellita») "
            "y un motor N20 con reducción por engranajes de 11 a 40 dientes, que lleva el cilindro a unas 9,6 rpm, montado sobre un bastidor imprimible en 3D con el imán de la tapa a menos de 1 mm del reed switch. "
            "Para este trabajo se apoyó en Claude como herramienta de consulta y de programación de los scripts que generan los proyectos de KiCad y los ensambles STEP.")]
    s += H("Guillermo Andrés Ruiz Ortegón", 2)
    s += [P("A partir del estudio del funcionamiento físico y acústico de las cajas musicales mecánicas desarrolló dos prototipos de software (con las herramientas Gemini y Kiro) para evaluar la viabilidad de reproducir un fragmento musical "
            "respetando la geometría de los tres tamaños de caja. Definió dos parámetros críticos: la duración del fragmento, de la que se deriva la velocidad de rotación del cilindro, y el formato de entrada, que estandarizó en archivos de audio. "
            "Integró los enfoques de melodía y armonía en un único algoritmo en Python que, a partir de un archivo .mp3, extrae la melodía y la armonía, transforma la señal al dominio de la frecuencia para elegir el rango de trabajo según la caja, "
            "calcula las cotas y longitudes de corte del peine de acero para obtener la afinación deseada y duplica notas en el peine cuando la repetición supera el tiempo de recuperación de una lengüeta."),
          P("El programa genera un archivo de Excel con el nombre de la canción, el tamaño de la caja, el ajuste de tonalidad aplicado, el ajuste de velocidad, la duración, el rango de notas, las lengüetas duplicadas o modificadas y el listado temporal de lengüetas en nomenclatura anglosajona y latina, "
            "además de la geometría del peine y del cilindro y su velocidad en rpm y rad/s. Para cerrar el ciclo de diseño implementó un script automatizado (archivo .bat) que lee esos datos, abre Autodesk Inventor y genera el modelo tridimensional del peine y del cilindro en archivos STEP listos para fabricación o ensamblaje.")]

    s += H("6.2 Muebles de exterior", 1)
    s += H("Juan Fernando Casas Acosta", 2)
    s += [P("Creó la macro VBA para Autodesk Inventor que generó el modelado inicial de las mesas de exterior. La macro solicita al usuario la forma (rectangular o hexagonal), la capacidad (4, 6 u 8 personas), la sombrilla central, su estado (abierta o cerrada) y el acabado (madera o acero gris industrial), "
            "y produce el conjunto de mesa con bancas o sillas y dos planos: el de armado final, con vistas isométrica, superior y lateral, y el de despiece estilo catálogo, con una isométrica de cada pieza y su cantidad. "
            "Desarrolló una segunda versión que permite variar largo y ancho, o el radio, dentro de un rango, de modo que la capacidad se calcula automáticamente, incorporó una nueva forma circular y agregó al plano de armado la información de medidas del modelo.")]
    s += H("Alejandro Vargas Rojas", 2)
    s += [P("Creó y gestionó las actividades del grupo en ClickUp, con su objetivo y alcances. Generó al menos tres bocetos a mano de mesas rectangulares, hexagonales y circulares antes del modelado tridimensional y elaboró uno de los primeros modelos. "
            "Modificó el primer código para cumplir los alcances y facilitar la integración con el equipo de desarrollo. En la segunda revisión cambió el diseño de un enfoque discreto a uno continuo y produjo dos códigos: el presentado anteriormente y otro orientado a recibir los datos de la página en un archivo JSON, "
            "según lo acordado con una persona del equipo de desarrollo. Los soportes están registrados en el ClickUp del grupo.")]
    s += H("Julian David Osorio Amaya", 2)
    s += [P("Adaptó el código de modelado en Visual Basic de la primera entrega a Python para integrarlo en la aplicación web. Su aporte al desarrollo de la plataforma se describe en la sección 6.3.")]

    s += H("6.3 Desarrollo de la plataforma", 1)
    s += H("Julian David Osorio Amaya", 2)
    s += [P("Diseñó el producto mínimo viable inicial y creó la organización y los cuatro repositorios de GitHub. Desarrolló el inicio y cierre de sesión, la autenticación, el panel de administración (gestión de la base de datos en la web), el envío de correos simulados con Mailpit, la base de datos PostgreSQL, "
            "las secciones de la web (inicio, registro, mis cotizaciones, mis pedidos y cuenta) con diseño minimalista, los datos simulados y el worker con marcadores de posición, Docker Compose y las pruebas de extremo a extremo. "
            "Creó el correo corporativo del proyecto y la cuenta de Brevo para obtener la clave de API usada en Railway. Adaptó los modelos 3D iniciales (scripts de Visual Basic de los muebles de exterior y archivos STEP de las cajas musicales) a PDF con modelo tridimensional, "
            "creó el bucket de almacenamiento en Railway y adaptó el correo para enviar el archivo al usuario. Modeló por código en Python los muebles de interior, que no existían, y desarrolló los textos orientados al negocio, la confirmación de contraseña, "
            "el visor 3D con Three.js, el catálogo público sin sesión y la confirmación de pedidos desde la web. Realizó además el primer intento de adaptar el chasis de drones a la aplicación. Sus aportes son comprobables en los commits de los repositorios (usuario de GitHub josorioam404).")]
    s += H("Juan Esteban Cristiano", 2)
    s += [P("Investigó los servicios en la nube y seleccionó Railway. Conectó los repositorios a ese servicio y montó en la plataforma el backend, el frontend, la base de datos PostgreSQL, el worker CAD y el worker de cotizaciones, además del servicio de generación bajo demanda con su Dockerfile dedicado y las variables de entorno de conexión. "
            "Diagnosticó y resolvió los despliegues (desde GitHub y no mediante subida manual) y corrigió el seed que interrumpía el predespliegue del backend. En la interfaz agregó la capa de categorías con sus imágenes, nuevos productos semilla, "
            "el deslizador de parametrización entre rangos, los campos numéricos de medidas con el estado «Generando la vista 3D» y la parametrización de medidas libres (largo y ancho, con paso de 1 cm) en los muebles de interior y exterior.")]
    s += H("Luis Rodrigo Rivera", 2)
    s += [P("Implementó la API de Brevo para enviar los planos por correo, diseñó el correo que recibe el usuario y corrigió la forma de presentar los datos de cada producto.")]
    s += H("Juan Esteban Muñoz Muñoz", 2)
    s += [P("Participó en el grupo de desarrollo y aprendió modelado para realizar sus tareas. Creó y configuró la máquina virtual Windows 11 para ejecutar Inventor 2027 y automatizó Inventor mediante el protocolo COM, de modo que se abre en segundo plano y genera modelos a partir de plantillas con parámetros variables. "
            "Construyó un servidor en Python (con pywin32) que recibe solicitudes del sitio web, ejecuta la automatización y devuelve el plano técnico, el modelo y las piezas. Investigó Inventor 2027 y elaboró un modelo de tablero de ancho y largo variables para las pruebas. "
            "Corrigió el modelo de base de datos (tablas con duplicados), resolvió errores del backend y mejoró la interfaz con una nueva distribución de elementos y paletas de color.")]

    s += H("6.4 Chasis de drones", 1)
    s += H("Iván David Molina Leguízamo", 2)
    s += [P("Asumió la planificación del grupo en ClickUp: estructuró el tablero en cuatro fases (0 a 3) mediante una propiedad personalizada, definió tareas y subtareas con prioridades, fechas de inicio y límite, y promovió decisiones por votación sobre el alcance, la selección de tipos de chasis y la organización del grupo. "
            "Documentó las actividades con bosquejos, documentos de referencia, normativas y hojas de datos que fundamentaron las dimensiones y proporciones. Elaboró bosquejos de arquitectura que fijaron la geometría base de cada componente de un chasis tipo X "
            "y realizó el diseño detallado y el ensamblaje del chasis en Autodesk Inventor, con piezas individuales (brazo, brazo espejado, hélice, motor, núcleo central y dos soportes) y los ensamblajes del brazo y total, junto con sus exportaciones en formato neutro STEP.")]
    s += H("Sergio Enrique Herrera Galvis", 2)
    s += [P("Se enfocó en la investigación, la organización y la documentación técnica: recopiló normativa y estándares de seguridad, materiales y criterios técnicos; colaboró en la estructura de carpetas y la nomenclatura CAD; investigó configuraciones de chasis, incluidas las estructuras True X y Deadcat; "
            "participó en el documento de requisitos de diseño y datos; en la lista de módulos y su jerarquía, con componentes comunes y específicos; y en la tabla de atributos por módulo, clasificados por tipo, visibilidad y utilidad en los reportes.")]
    s += H("Willian Fernando Jula Diaz", 2)
    s += [P("Participó en la investigación y recopilación de información técnica sobre chasis de drones (configuraciones, aplicaciones, características estructurales y documentación de referencia). Con las etapas distribuidas en ClickUp, elaboró mapas mentales, "
            "estructuró y organizó el repositorio digital, definió la nomenclatura estandarizada de archivos CAD y organizó la documentación. Acompañó al equipo durante la etapa de modelado CAD y mantuvo seguimiento de los avances.")]
    s += H("Niuman Santiago Fontecha Silva", 2)
    s += [P(f"Investigó las clasificaciones, formas y aplicaciones de los chasis de dron y registró un resumen en el primer documento de investigaciones del grupo. Propuso trabajar con dos geometrías, True X y Deadcat, y con tamaños de hélice de 3, 4 y 5 pulgadas, "
            "para aprovechar la parametrización con un diseño modular. Con apoyo de inteligencia artificial, creó en CadQuery cada pieza del chasis (exportada en STEP) y un ensamble paramétrico cuyos parámetros son la configuración (<i>config</i>: Deadcat o True X), "
            "el tamaño de hélice (<i>prop_inch</i>: 3, 4 o 5 pulgadas) y el color general. Entregó al equipo de desarrollo el código del ensamble y las piezas, resolvió sus dudas de ejecución y publicó el modelo en la fase de modelado final parametrizado del ClickUp. "
            f"Además cotizó con una empresa de impresión 3D la fabricación y el ensamble del chasis en sus seis variantes, con filamento PETG-CF (relleno de 30 % y cuatro paredes) y tornillería de acero inoxidable. La {ref('t_cotdron')} recoge la cotización.")]
    s += table([["Modelo", "Longitud del brazo", "Peso estimado", "Impresión 3D (PETG-CF)", "Tornillería del chasis", "Total estimado (COP)"],
                ["True X 3\"", "53 mm", "97,5 g", "$ 57.600", "$ 20.500", "$ 78.100"], ["Deadcat 3\"", "53 mm", "98,0 g", "$ 57.900", "$ 20.500", "$ 78.400"],
                ["True X 4\"", "72 mm", "103,7 g", "$ 61.300", "$ 20.500", "$ 81.800"], ["Deadcat 4\"", "72 mm", "104,2 g", "$ 61.600", "$ 20.500", "$ 82.100"],
                ["True X 5\"", "91 mm", "110,0 g", "$ 65.000", "$ 20.500", "$ 85.500"], ["Deadcat 5\"", "91 mm", "110,5 g", "$ 65.300", "$ 20.500", "$ 85.800"]],
               [70, 80, 70, 100, 90, CW - 410], "Cotización de fabricación del chasis de dron por modelo", "t_cotdron",
               note=f"Pesos y costos estimados en pesos colombianos. Fuente: {G} (2026f).")
    return s
