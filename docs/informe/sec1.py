# -*- coding: utf-8 -*-
from lib import *
from lib import _box, _txt, _arrow
from dg import *

G = "Computación Gráfica 2026-2S"


def c(*keys, loc=None, narrative=False):
    """APA citation to the project sources. keys: a backend, b cad-worker, c frontend, d platform, e cuadros de equipos, f aportes, g gerencia."""
    yrs = ", ".join("2026" + k for k in keys)
    if narrative:
        return f"{G} ({yrs}{', ' + loc if loc else ''})"
    return f"({G}, {yrs}{', ' + loc if loc else ''})"


def cover():
    return [Spacer(1, 34 * mm),
            Paragraph("<b>Nexora: diseño, construcción y verificación de una plataforma de cotización de productos paramétricos</b>", S["center"]),
            Spacer(1, 10 * mm), Paragraph("Informe final del proyecto de Computación Gráfica, periodo 2026-2S", S["center"]),
            Spacer(1, 20 * mm), Paragraph("Equipos de Diseño y de Desarrollo", S["center"]), Spacer(1, 3 * mm),
            Paragraph("Sergio Enrique Herrera Galvis, Willian Fernando Jula Diaz, Iván David Molina Leguízamo, Niuman Santiago Fontecha Silva, "
                      "Julian David Osorio Amaya, Juan Esteban Cristiano, Jason Ruiz, Guillermo Andres Ruiz Ortegon, Juan Fernando Casas Acosta, "
                      "Alejandro Vargas Rojas, Gabriel Felipe Gonzalez Bohorquez, Andres Gustavo Pinilla Martinez, Jose Manuel Robles Rey, "
                      "Juan Esteban Muñoz Muñoz y Luis Rodrigo Rivera",
                      ParagraphStyle("cl", parent=S["center"], fontSize=11, leading=16)),
            Spacer(1, 20 * mm), Paragraph("Universidad Nacional de Colombia", S["center"]), Paragraph("Computación Gráfica", S["center"]),
            Paragraph("Docente: Miguel Angel Baquero", S["center"]), Spacer(1, 6 * mm), Paragraph("Diciembre de 2026", S["center"]),
            NextPageTemplate("body"), PageBreak()]


def front(toc, lot, lof):
    return [Paragraph("<b>Resumen</b>", S["h1"]),
            P("El proyecto Nexora consistió en el desarrollo de una plataforma web que recibe las medidas y opciones elegidas por una persona para un producto "
              "(mobiliario de estudio para pasillo, mesa modular de exterior, caja musical o chasis de dron) y entrega, a partir de una misma configuración, un modelo tridimensional con vista de despiece, "
              "un plano acotado en PDF y en DWG, una ficha de datos mecatrónicos, una cotización con precio y plazo estimado, un informe de manufactura y costos con proveedores y, una vez confirmado el pedido, la reserva del material. "
              "El trabajo se desarrolló entre el 25 de noviembre y el 18 de diciembre de 2026 por dos áreas, diseño y desarrollo, que sumaron cinco equipos y quince integrantes. "
              "El área de diseño modeló las cuatro familias de producto, que suman 111 combinaciones precalculadas y medidas libres bajo demanda. El área de desarrollo construyó el servicio de aplicaciones, "
              "la base de datos de 21 tablas, el motor de planificación basado en el método de la ruta crítica, la confirmación atómica con reserva de inventario, tres perfiles de usuario (cliente, vendedor y administrador), "
              "la interfaz web de 21 páginas con visor tridimensional, el diseñador de pines para cajas musicales, la generación de modelos y planos y el despliegue. "
              "El código quedó repartido en cuatro repositorios, con una interfaz de 72 operaciones y más de mil funciones de prueba. El informe documenta, además, el aporte individual de cada integrante."),
            P("<i>Palabras clave:</i> modelado paramétrico, cotización, planificación de la producción, método de la ruta crítica, diseño asistido por computador, manufactura.", "body0"),
            Spacer(1, 8 * mm), Paragraph("<b>Abstract</b>", S["h1"]),
            P("The Nexora project consisted of developing a web platform that takes the dimensions and options a person chooses for a product (corridor study furniture, modular outdoor table, music box or drone chassis) "
              "and delivers, from a single configuration, a three-dimensional model with an exploded view, a dimensioned drawing in PDF and DWG, a mechatronic datasheet, a quotation with price and estimated lead time, "
              "a manufacturing and cost report with suppliers and, once the order is confirmed, a material reservation. Two areas, design and development, made up of five teams and fifteen members, carried out the work between 25 November and 18 December 2026. "
              "The design area modeled the four product families, which total 111 precomputed combinations plus free dimensions generated on demand. The development area built the application service, a 21-table database, "
              "a scheduling engine based on the critical path method, atomic order confirmation with inventory reservation, three user profiles (customer, seller and administrator), a 21-page web interface with a 3D viewer, "
              "a pin designer for music boxes, model and drawing generation and the deployment. The report also documents each member's individual contribution."),
            P("<i>Keywords:</i> parametric modeling, quotation, production scheduling, critical path method, computer-aided design, manufacturing.", "body0"),
            PageBreak(), Paragraph("<b>Tabla de contenido</b>", S["h1"]), toc, PageBreak(),
            Paragraph("<b>Lista de tablas</b>", S["h1"]), lot, Spacer(1, 8 * mm), Paragraph("<b>Lista de figuras</b>", S["h1"]), lof, PageBreak()]


def sec1_5(TL):
    s = []
    # ------------------------------------------------------------------ 1
    s += H("1. Introducción")
    s += H("1.1 Planteamiento del problema", 1)
    s += [P("Cuando se vende un producto estándar, la geometría, la lista de materiales, el tiempo de fabricación y el precio ya están definidos. Cuando se vende un producto a la medida, esos datos dependen de lo que elija el cliente. "
            "Un escritorio de 175 cm en lugar de uno de 160 cm cambia el modelo que hay que dibujar, la cantidad de tablero y tornillería que hay que comprar, las horas de taller y el precio. "
            "Además, el plano que recibe el cliente debe corresponder al mismo objeto que se está cobrando."),
          P("El modelado paramétrico describe una pieza como una familia de formas controlada por parámetros y restricciones (Shah y Mäntylä, 1995), y resuelve la parte geométrica del problema. "
            "Quedaba por conectar esa geometría con los costos, los plazos, la disponibilidad de material y el compromiso con el cliente. El proyecto Nexora se planteó para construir esa conexión.")]
    s += H("1.2 Justificación", 1)
    s += [P("El proyecto reunió dos tareas propias de la computación gráfica y del desarrollo de software. La primera fue producir geometría tridimensional por código, mostrarla en un visor web y exportarla como plano técnico normalizado. "
            "La segunda fue integrar esa geometría con un sistema de información que aplicara reglas de negocio verificables. La integración de ambas tareas exigió la mayor parte de las decisiones de ingeniería que se describen en este informe.")]
    s += H("1.3 Alcance y delimitación", 1)
    s += [P(f"El alcance se fijó en el documento de arquitectura del proyecto {c('d', loc='plan de arquitectura')}. La plataforma cotiza y reserva, pero no vende: no incluye carrito de compra ni pasarela de pago. "
            "La cotización se definió como una oferta con estimaciones de planificación que no autoriza la fabricación. El inventario se aparta solo cuando el cliente confirma y el sistema logra reservar todo el material necesario. "
            "El plazo se entrega como estimación en días hábiles, sin compromiso de transportista. Los precios, márgenes, impuestos, tiempos de compra y tarifas de envío quedaron como decisiones del propietario del negocio, "
            f"y mientras no existieran el sistema usó datos de ejemplo identificados como tales {c('d', loc='supuestos A-02, A-03 y A-07')}."),
          P("Ese alcance se amplió con los requisitos del cliente (tamaños en la cotización, selección de colores, obtención del plano y modelos parametrizados en una carpeta) y con los entregables que la gerencia fijó para cada tema de trabajo "
            "(configurador web tridimensional, paquete CAD/CAM con vista de despiece, planos normalizados con cotas y lista de materiales, ficha de datos mecatrónicos e informe de manufactura y costos) "
            f"{c('g')}. El informe cubre el periodo comprendido entre el 25 de noviembre y el 18 de diciembre de 2026 y describe el estado final de los cuatro repositorios.")]
    s += H("1.4 Organización del documento", 1)
    s += [P("La sección 2 presenta los objetivos y la sección 3 el marco de referencia. La sección 4 describe la metodología de trabajo y la sección 5 la organización de los equipos, los repositorios y la cronología. "
            "La sección 6 reúne los aportes individuales de los integrantes. La sección 7 expone el desarrollo del sistema por áreas de conocimiento y termina con el recorrido de una solicitud de extremo a extremo. Las secciones 8, 9 y 10 reúnen los resultados, la discusión y las conclusiones. "
            "Las referencias siguen la séptima edición de las normas APA (American Psychological Association, 2020).")]

    # ------------------------------------------------------------------ 2
    s += H("2. Objetivos")
    s += H("2.1 Objetivo general", 1)
    s += [P("Diseñar y construir una plataforma web que, a partir de las medidas y opciones elegidas por el cliente, genere el modelo tridimensional, el plano, la cotización y la reserva de material de un producto paramétrico.")]
    s += H("2.2 Objetivos específicos", 1)
    s += B(["Modelar de forma paramétrica las cuatro familias de producto: mobiliario de estudio para pasillo, muebles de exterior, cajas musicales y chasis de dron.",
            "Implementar el modelo de datos, el motor de planificación, el cálculo de precio y la confirmación con reserva de inventario.",
            "Desarrollar la interfaz web del cliente y del administrador, con visor tridimensional.",
            "Automatizar la generación de modelos, planos normalizados (PDF y DWG), vistas de despiece, fichas mecatrónicas e informes de manufactura, la integración continua y el despliegue.",
            "Verificar el sistema con pruebas automáticas y contrastarlo con los requisitos del cliente."])

    # ------------------------------------------------------------------ 3
    s += H("3. Marco de referencia")
    s += [P("Los conceptos y normas que siguen sustentaron las decisiones del proyecto. En cada caso se indica en qué parte del sistema se aplicaron.")]
    s += H("3.1 Modelado paramétrico y diseño asistido por código", 1)
    s += [P("Un modelo paramétrico se define mediante dimensiones y restricciones, de modo que cambiar un valor regenera la geometría sin necesidad de redibujarla (Shah y Mäntylä, 1995). "
            "El proyecto escribió esa definición como código y no como archivo de un programa de diseño interactivo: los generadores de modelos se programaron en Python con la biblioteca build123d "
            f"{c('b', loc='tools/model-generators')}. Así el modelo pudo ejecutarse en un servidor sin licencia ni interfaz gráfica, como se explica en la sección 7.4.")]
    s += H("3.2 Representación de modelos y planos", 1)
    s += [P("El visor web consume glTF 2.0 en su variante binaria, GLB (Khronos Group, 2021). El modelo interactivo incrustado en el PDF usa el formato Universal 3D (Ecma International, 2007), "
            "que Adobe Acrobat muestra dentro de un archivo conforme con ISO 32000-1 (International Organization for Standardization [ISO], 2008). "
            "Las vistas del plano siguen las convenciones de proyección de ISO 128-30 (ISO, 2001) y las escalas se tomaron de la serie de ISO 5455 (ISO, 1979). "
            f"La documentación del proyecto añade la norma técnica colombiana equivalente {c('b', loc='README del catalog-builder')}.")]
    s += H("3.3 Planificación con el método de la ruta crítica", 1)
    s += [P("El método de la ruta crítica representa un proyecto como un grafo dirigido acíclico de actividades con duraciones y precedencias (Kelley y Walker, 1959). "
            "Para una actividad <i>i</i> con predecesoras <i>j</i>, el inicio más temprano es ES<sub>i</sub> = máx(EF<sub>j</sub>) y el fin más temprano es EF<sub>i</sub> = ES<sub>i</sub> + D<sub>i</sub>, con D<sub>i</sub> como duración. "
            "La duración total es el mayor fin más temprano. Como las actividades independientes se solapan, el plazo de un pedido resulta menor que la suma de todas las duraciones.")]
    s += H("3.4 Arquitectura de software", 1)
    s += [P("Parnas (1972) propuso dividir un sistema en módulos que oculten las decisiones de diseño con mayor probabilidad de cambio. El proyecto aplicó ese criterio con un monolito modular, es decir, un único despliegue con fronteras internas estrictas, "
            "estrategia que Fowler (2015) recomienda para comenzar un sistema antes de distribuirlo. La comunicación entre el servicio y la interfaz web usa recursos accesibles por HTTP con representaciones declaradas, en el estilo descrito por Fielding (2000). "
            "Las decisiones de arquitectura se registraron en documentos breves con contexto, decisión y consecuencias (Nygard, 2011); el proyecto mantuvo cuatro de ellos "
            f"{c('d', loc='ADR-001 a ADR-004')}.")]
    s += H("3.5 Concurrencia y seguridad de credenciales", 1)
    s += [P("La cola de trabajos y la reserva de inventario se apoyan en bloqueos de fila de PostgreSQL. La cláusula <i>FOR UPDATE SKIP LOCKED</i> permite que varios consumidores reclamen filas distintas sin esperarse "
            "(PostgreSQL Global Development Group, 2024). Las contraseñas se guardan con Argon2id, una función de derivación con uso intensivo de memoria definida en la RFC 9106 (Biryukov et al., 2021).")]

    # ------------------------------------------------------------------ 4
    s += H("4. Metodología de trabajo")
    s += H("4.1 Diseño antes del código", 1)
    s += [P(f"El proyecto empezó con un paquete de documentos de diseño dividido en cuatro fases: modelo de datos y estados, planificación y confirmación, interfaz y operación, y contratos entre repositorios {c('d')}. "
            "Cada fase produjo especificaciones, diagramas y casos de prueba que sirvieron después como referencia para la implementación. El 25 y el 26 de noviembre el equipo de desarrollo implementó con ese material las nueve tareas del backend (B1 a B9) y las cinco del frontend (F1 a F5).")]
    s += H("4.2 Tareas identificadas y solicitudes de cambio", 1)
    s += [P("Cada tarea recibió un código y se entregó mediante una solicitud de cambio (<i>pull request</i>). Los códigos fueron B1 a B9 para el backend, F1 a F5 para el frontend, C1 para el worker, "
            "T0 a T13 para el catálogo tridimensional y el despliegue, y las partes (1) a (4) para las medidas libres del último día. Los repositorios guardan además los textos de instrucciones con los que se asignó cada tarea "
            f"{c('d', loc='docs/agent-prompts')}.")]
    s += H("4.3 Registro de decisiones y estudio previo", 1)
    s += [P("Las decisiones de arquitectura de mayor impacto se registraron como ADR. Cuando una decisión dependía de una incertidumbre técnica, el equipo la resolvió primero con un estudio previo acotado. "
            "El caso principal fue el estudio del 7 de diciembre sobre la generación de PDF con modelo tridimensional sin Autodesk Inventor, cuyas mediciones sustentaron el ADR-004 (sección 7.4).")]
    s += H("4.4 Verificación continua", 1)
    s += [P("Cada repositorio tuvo integración continua con análisis estático, pruebas y construcción de imagen; el repositorio de la plataforma verificó además sus propios documentos y contratos (sección 7.5). "
            "Las reglas de integridad del dominio se implementaron también en la base de datos. El equipo realizó una revisión de consistencia entre los documentos de diseño antes de implementarlos y corrigió cinco incoherencias (sección 8.2).")]
    s += H("4.5 Fuentes de la información de este informe", 1)
    s += [P(f"Los datos de este informe proceden de los cuatro repositorios de la organización <i>computacion-grafica-2026-2s</i>: <i>marketplace-backend</i> {c('a')}, <i>marketplace-cad-worker</i> {c('b')}, "
            f"<i>marketplace-frontend</i> {c('c')} y <i>marketplace-platform</i> {c('d')}, en su estado final de entrega, y de los cuadros de conformación de los equipos {c('e')}. "
            f"Los aportes individuales provienen del documento de entrega final elaborado por los propios integrantes {c('f')}, y los entregables esperados por tema, del documento de proyectos de la gerencia {c('g')}. "
            "Las fechas y los recuentos de commits provienen del historial de la rama principal hasta el 15 de diciembre; el trabajo posterior se integró en la rama <i>feat/medidas-cotizacion</i> de cada repositorio. "
            "Los números de pruebas son recuentos de funciones y archivos de prueba, y las mediciones de desempeño son las que el equipo consignó en su documentación. "
            "Los nombres de los integrantes se escriben como figuran en el documento de entrega final.")]

    # ------------------------------------------------------------------ 5
    s += H("5. Organización del proyecto")
    s += H("5.1 Áreas y equipos", 1)
    s += [P(f"El trabajo se repartió en dos áreas {c('e')}. El área de diseño reunió cuatro equipos, cada uno a cargo del modelo, los parámetros y el plano de una familia de producto. "
            f"El área de desarrollo, con cuatro integrantes y dos de apoyo, construyó la plataforma que integra las cuatro familias (web, base de datos y automatización). La {ref('t_equipos')} transcribe los cuadros de conformación.")]
    s += table([["Área", "Equipo", "Integrantes", "Líder", "Apoyo"],
                ["Diseño", "Chasis de drones", "Sergio Herrera, Willian Jula, Ivan Molina", "Niuman Fontecha", "—"],
                ["Diseño", "Muebles de estudio, interior", "Julian Osorio, Juan Cristiano, Jason Ruiz", "—", "Guillermo Ruiz"],
                ["Diseño", "Muebles de estudio, exterior", "Juan Casas, Jason Ruiz", "Alejandro Vargas", "—"],
                ["Diseño", "Cajas de música", "Gabriel Gonzalez, Andrés Pinilla, Jose Robles", "—", "Guillermo Ruiz"],
                ["Desarrollo", "Web, base de datos y automatización", "Julian Osorio, Juan Esteban Muñoz, Juan Cristiano, Luis Rivera", "—", "Willian Jula, Ivan Molina"]],
               [58, 96, 146, 70, CW - 370], "Composición de las áreas y equipos", "t_equipos",
               note=f"Un guion indica que el cuadro no asigna esa función. Fuente: {G} (2026e).")
    s += [P("Varias personas pertenecieron a más de un equipo. Jason Ruiz trabajó en diseño interior y exterior; Guillermo Ruiz apoyó a interior y a cajas de música; Julian Osorio y Juan Cristiano integraron el equipo de diseño interior y el de desarrollo; "
            "Willian Jula e Ivan Molina participaron en el diseño de drones y como apoyo de desarrollo.")]
    s += figure(Diagram(224, team_map), "Distribución de áreas y equipos", "f_equipos", note=f"Elaboración propia a partir de {G} (2026e).")
    s += H("5.2 Repositorios", 1)
    s += [P(f"El sistema se dividió en cuatro repositorios dentro de una única organización de GitHub, por requisito expreso del propietario {c('d', loc='requisito R-01')}. La {ref('t_repos')} resume la responsabilidad de cada uno.")]
    s += table([["Repositorio", "Responsabilidad", "Tecnología principal", "Commits", "Periodo"],
                ["marketplace-platform", "Arquitectura, modelo de datos, ADR, contratos, Compose y guías", "Markdown, SQL, JSON Schema, YAML", "20", "25 nov.–9 dic."],
                ["marketplace-backend", "Interfaz de programación, esquema de base de datos, planificación, cotizaciones, pedidos, proveedores, rol de vendedor, informe de manufactura, cola y correo", "Python 3.12, FastAPI, SQLAlchemy 2, Alembic, Pydantic", "43", "25 nov.–15 dic."],
                ["marketplace-frontend", "Interfaz del cliente, del vendedor y del administrador; visor y despiece; diseñador de pines", "Next.js, TypeScript, Three.js", "40", "25 nov.–15 dic."],
                ["marketplace-cad-worker", "Generadores de modelos, constructor de catálogo, planos PDF y DWG, despiece, ficha mecatrónica, exportación y servicio bajo demanda", "Python, build123d, VTK, FastAPI, AutoCAD", "16", "26 nov.–15 dic."]],
               [112, 124, 96, 46, CW - 378], "Repositorios del proyecto", "t_repos",
               note=f"Commits en la rama principal a 15 de diciembre de 2026; el trabajo de la etapa final (desde el 16 de diciembre) se integró en la rama de entrega de cada repositorio. Fuente: historial de Git de {G} (2026a, 2026b, 2026c, 2026d).")
    s += H("5.3 Cronología", 1)
    s += [P("El trabajo avanzó en cinco momentos. El primero, los días 25 y 26 de noviembre, produjo el paquete de diseño, las nueve tareas del backend, las cinco del frontend y el worker simulado. "
            "El segundo, del 27 de noviembre al 6 de diciembre, se dedicó a ampliar el catálogo a tres niveles, incorporar imágenes y rediseñar la interfaz. "
            "En el tercero, del 7 al 9 de diciembre, se cambió la arquitectura del catálogo tridimensional, se construyeron los generadores de interior y exterior, el visor, el despliegue y la marca Nexora. "
            "En el cuarto, del 13 al 15 de diciembre, se añadieron el plano técnico, las medidas libres y el servicio de generación bajo demanda. "
            "El quinto, a partir del 16 de diciembre, integró los requisitos del cliente y los entregables de la gerencia: tamaños y colores en la cotización, plano en PDF y DWG, vista de despiece, ficha mecatrónica, "
            "informe de manufactura con proveedores, rol de vendedor, búsqueda en el catálogo, el chasis de dron con brazos plegables y bahía de carga, el mobiliario de pasillo y el diseñador de pines de las cajas musicales.")]
    s += figure(TL, "Commits por día en la rama principal de cada repositorio", "f_cronologia",
                note=f"Las franjas grises corresponden a fines de semana. Fuente: historial de Git de {G} (2026a–2026d).")
    return s
