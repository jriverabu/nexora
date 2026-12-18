# -*- coding: utf-8 -*-
from lib import *
from lib import _box, _txt, _arrow
from dg import *
from sec1 import c, G


def sec8_10():
    s = []
    s += H("8. Resultados")
    s += H("8.1 Magnitud del producto", 1)
    s += [P(f"La {ref('t_magn')} resume las magnitudes del sistema en su estado final. La documentación de la plataforma suma cerca de 52.900 palabras y el código unas 50.000 líneas, una proporción que corresponde al método de escribir el diseño antes de implementarlo. "
            f"La {ref('f_comb')} muestra cómo se reparten las 111 combinaciones precalculadas entre las cuatro familias.")]
    s += table([["Magnitud", "Valor", "Método de obtención"],
                ["Commits en las ramas principales", "119 hasta el 15 de diciembre (43 backend, 40 frontend, 20 plataforma, 16 worker), más la etapa final en la rama de entrega", "git rev-list --count origin/main"],
                ["Duración del trabajo", "24 días (25 de noviembre a 18 de diciembre de 2026)", "Fechas del primer commit y de la entrega"],
                ["Código del backend (app/)", "Unas 18.600 líneas de Python", "Recuento de líneas, sin pruebas"],
                ["Código del frontend", "Unas 18.100 líneas de TypeScript", "Recuento sin el esquema generado"],
                ["Código Python del worker", "Unas 13.600 líneas", "Incluye generadores, constructor y pruebas"],
                ["Documentación de la plataforma", "Unas 52.900 palabras", "Recuento en archivos Markdown de docs/"],
                ["Interfaz de programación", "60 rutas y 72 operaciones (42 de administración y 4 de vendedor)", "openapi/openapi.json"],
                ["Tablas de la base de datos", "21, con 3 migraciones (3 funciones, 9 disparadores, 67 índices en la inicial)", "Migraciones de Alembic"],
                ["Páginas del frontend", "21", "Archivos page.tsx"],
                ["Pruebas", "928 funciones (backend, 92 archivos), 271 (worker), unos 420 casos en 46 archivos (frontend)", "Recuento por texto"],
                ["Registros de decisión (ADR)", "4", "docs/adr"],
                ["Modelos 3D precalculados", "111 (24 mobiliario de pasillo, 36 mesas exteriores, 15 cajas musicales, 36 chasis de dron)", "Dominio del catálogo"]],
               [130, 190, CW - 320], "Magnitudes del sistema en su estado final", "t_magn", note=f"Los recuentos de líneas son aproximados. Fuente: elaboración propia a partir de {G} (2026a–2026d).")
    s += figure(hbars([("Mobiliario de pasillo", 24, ACCENT), ("Mesas de exterior", 36, SLATE), ("Cajas musicales", 15, MOSS), ("Chasis de dron", 36, GOLD)], "", ""),
                "Combinaciones precalculadas por familia de producto", "f_comb", note=f"Total: 111 combinaciones, además de las medidas libres generadas bajo demanda. Fuente: {G} (2026a, catalog_domains.json).")
    s += H("8.2 Verificación", 1)
    s += [P("El backend tiene 92 archivos de prueba y 928 funciones de prueba. El worker tiene 271 funciones, y el frontend unos 420 casos en 46 archivos entre pruebas de componentes y de extremo a extremo. "
            "Según el documento de estrategia de pruebas, estas cubren las restricciones de dominio y de base de datos, los quince escenarios del motor de planificación y las propiedades que deben cumplirse en toda ejecución, "
            "las trece pruebas de concurrencia de la confirmación y el flujo de la cotización: las copias son inmutables, el CAD empieza solo si el cálculo tuvo éxito, el correo sale solo si el PDF existe, una cotización vencida no se confirma y un cliente no ve las cotizaciones de otro. "
            "También cubren el catálogo y los planos: dominios contra el generador, dibujo técnico, servicio bajo demanda, exportación a carpeta, ficha mecatrónica, informe de manufactura, rol de vendedor y construcción de combinaciones reales de extremo a extremo para las cuatro familias.")]
    s += figure(hbars([("Backend (funciones)", 928, ACCENT), ("Worker (funciones)", 271, SLATE), ("Frontend (casos)", 420, MOSS)], "", ""),
                "Elementos de prueba contados en la rama de entrega", "f_pruebas", note="Los valores son recuentos de funciones o casos de prueba definidos en el código.")
    s += [P("La revisión local de la plataforma se hizo con la pila completa en contenedores (base de datos, servicio, procesadores de cotización y de correo, bucket MinIO, buzón Mailpit y frontend), con el catálogo construido y publicado en el bucket local. "
            "Antes de implementar, el equipo revisó además la consistencia entre los documentos de diseño y corrigió cinco incoherencias: la creación del token de confirmación, la multiplicación doble por la cantidad de un componente en las fórmulas de material, "
            f"unas claves de idempotencia que habrían impedido un recálculo del administrador, la representación de la compra como operación por cotización y la exigencia de la sesión del dueño en la confirmación {c('d', loc='docs/99-review-risks-roadmap.md')}. "
            f"La {ref('t_riesgos')} recoge el tratamiento de los trece riesgos del registro.")]
    s += table([["Id.", "Riesgo", "Mitigación", "Situación"],
                ["R1", "Inestabilidad de la automatización de Inventor", "Contrato primero y worker simulado", "Reemplazado por el catálogo precalculado (ADR-004)"],
                ["R2", "Reglas de precio no definidas", "Estructura y auditoría, sin tarifas inventadas", "Administrables desde el panel; valores de referencia identificados"],
                ["R3", "Tiempos de compra y envío desconocidos", "Estado no disponible y cola de revisión", "Implementado"],
                ["R4", "Sobrerreserva o pedidos duplicados", "Bloqueos, unicidad y pruebas C1 a C13", "Implementado"],
                ["R5", "Entregabilidad del correo", "Interfaz, Brevo, Mailpit", "Implementado; dominio propio recomendado para producción"],
                ["R6", "Escáneres de correo que confirman solos", "GET de solo lectura y POST con sesión", "Implementado"],
                ["R7", "Deriva entre existencias y reservas", "Consulta de conciliación y transacciones auditadas", "Documentado"],
                ["R8", "Datos de ejemplo que llegan a producción", "Etiquetas de valor provisional y semillas separadas", "Controlado con etiquetas y proveedor editable"],
                ["R9", "Límites de la cola en PostgreSQL", "SKIP LOCKED, recuperación y reintentos", "Implementado"],
                ["R10", "El esquema de diseño se desvía de las migraciones", "Verificación en PostgreSQL 16 y alembic check", "Implementado"],
                ["R11", "Datos personales retenidos demasiado tiempo", "Sin datos personales en cargas ni registros", "Implementado; la retención la define el propietario"],
                ["R12", "Crecimiento o exposición de PDF temporales", "Nombres aleatorios, directorio privado y barrido", "Implementado"],
                ["R13", "La estimación se toma por compromiso", "Aviso explícito en correo e interfaz", "Implementado"]],
               [28, 150, 160, CW - 338], "Registro de riesgos y su tratamiento", "t_riesgos", note=f"Fuente: {G} (2026d, docs/99-review-risks-roadmap.md).")

    s += H("8.3 Trazabilidad de los requisitos", 1)
    s += H("8.3.1 Requisitos del cliente", 2)
    s += [P(f"Durante el desarrollo el cliente planteó cuatro requisitos. La {ref('t_req')} los contrasta con lo implementado.")]
    s += table([["Requisito", "Componentes implicados", "Cómo se cumple", "Estado"],
                ["Los tamaños del producto salen en la cotización", "Worker, manifiesto, backend, frontend, correo",
                 "El constructor calcula la envolvente de cada modelo (<i>dimensions_mm</i>) y la escribe en el manifiesto; el servicio bajo demanda la devuelve; el backend la guarda en la copia de supuestos de la cotización y la expone. La pantalla de detalle y el correo muestran los parámetros con su unidad y las dimensiones generales (largo, fondo y alto); el plano imprime las cotas.", "Cumplido"],
                ["Selección de colores", "Parámetro <i>acabado</i>, configurador, visor",
                 "Los acabados se eligen con muestras de color en el configurador y cambian el color del modelo en el visor (roble, nogal y blanco en el interior; madera y acero en el exterior).", "Cumplido"],
                ["Sacar el plano", "Constructor de catálogo, servicio bajo demanda, backend, correo, frontend",
                 "El plano técnico llega adjunto al correo, se descarga desde la cotización en la web y también se produce en DWG con AutoCAD.", "Cumplido"],
                ["Modelos parametrizados guardados en una carpeta", "Constructor de catálogo, generadores",
                 "El comando <i>catalog-builder export</i> deja una carpeta por combinación con el modelo, el plano, la vista y los parámetros, y un índice CSV de las 111 combinaciones con su tamaño.", "Cumplido"]],
               [78, 86, CW - 78 - 86 - 52, 52], "Matriz de trazabilidad de los requisitos del cliente", "t_req", note="Fuente: elaboración propia a partir de la lectura de los repositorios.")
    s += H("8.3.2 Entregables de la gerencia por tema de trabajo", 2)
    s += [P(f"La gerencia fijó cuatro temas de trabajo y, para cada uno, un entregable por área (sistemas, mecánica, mecatrónica e industrial) {c('g')}. La {ref('t_gerencia')} indica cómo cubre cada uno la plataforma o el trabajo de los equipos de diseño.")]
    s += table([["Tema", "Área", "Entregable solicitado", "Cómo se cubre"],
                ["1. Chasis de dron", "Sistemas", "Configurador 3D web: geometría, diagonal, brazos fijos o plegables, bahía de carga",
                 "Configurador con True X, Dead cat o hexacóptero, hélice de 3, 4 o 5 pulgadas (diagonal), brazos fijos o plegables y bahía; 36 modelos con visor y despiece"],
                ["", "Mecánica", "Estructura paramétrica y planos 2D de corte", "Ensamblajes CadQuery del equipo de drones con 18 piezas; plano acotado en PDF y DWG con lista de piezas y despiece"],
                ["", "Mecatrónica", "Electrónica comercial y masa", "Ficha con motores, variador, controlador de vuelo, batería y cámara por tamaño de hélice; masa estimada por variante (cotización de fabricación)"],
                ["", "Industrial", "Insumos costeados, tiempos de CNC y ensamble", "Operaciones de corte CNC, ajuste de brazos, pivotes, bahía y ensamble; informe de manufactura con proveedores y tiempos; cotización de impresión 3D por modelo"],
                ["2. Mobiliario de estudio para pasillo", "Sistemas", "Portal con medidas del pasillo, tipo de mesa y accesorios",
                 "Configurador con ancho del pasillo, largo y fondo; escritorio compacto o mesa abatible de pared; cajón y accesorios LED y USB-C; el fondo se limita al espacio libre"],
                ["", "Mecánica", "Bisagras, amortiguadores, estructura y planos de despiece", "Panel de pared, bisagras industriales, brazos plegables y amortiguadores de gas modelados; plano con despiece y lista de piezas"],
                ["", "Mecatrónica", "LED, USB-C, sensores de presencia y cerraduras electromagnéticas", "Ficha con tira LED, módulo USB-C, fuente, sensor de presencia y cerradura electromagnética opcional"],
                ["", "Industrial", "Corte de tableros, herrajes, acabados y plazo", "Materiales y operaciones por tipo de mueble (panel, bisagras y amortiguadores, luz LED y USB-C), consumo de tablero por pieza, precio y plazo con ruta crítica"],
                ["3. Mobiliario modular de exterior", "Sistemas, mecánica, mecatrónica e industrial", "4, 6 u 8 puestos, forma hexagonal o rectangular, sombrilla y acabados; panel solar, batería, puertos IP65 e iluminación",
                 "36 modelos con medidas libres en la forma rectangular; plano y despiece; ficha con panel solar, controlador, batería, cargadores IP65 y LED; informe de manufactura"],
                ["4. Cajas musicales", "Sistemas", "Algoritmo que convierte una melodía en posiciones de pines sobre el cilindro 3D y grabado exterior",
                 "Diseñador de pines en la página de cada caja (peine de 18 dientes, tambor 3D, desarrollo plano y CSV); algoritmo del equipo desde audio a peine y cilindro; cinco diseños de tapa"],
                ["", "Mecánica", "Tren de engranajes, cilindro, peine, caja acústica y planos de micromecanizado", "Ensamble STEP del mecanismo con peine de 18 notas, cilindro de 14 pines y motor N20 con engranajes; modelos STEP del cilindro y el peine; plano de la caja"],
                ["", "Mecatrónica", "Accionamiento, control de velocidad y sensores de tapa", "Diseño en KiCad de la versión mecánica (ATtiny1616, motor N20 con encoder, reed switch) y de la versión eléctrica (Raspberry Pi Pico), con PCB y Gerber"],
                ["", "Industrial", "Costos de insumos de precisión y tiempo de ensamble", "Materiales con proveedor, operaciones de ensamble y cálculo de precio y plazo en la cotización"]],
               [64, 56, 130, CW - 250], "Cobertura de los entregables de la gerencia", "t_gerencia",
               note=f"Fuente: elaboración propia a partir de {G} (2026g) y de los repositorios.")

    s += H("9. Discusión")
    s += H("9.1 Decisiones de diseño y sus costos", 1)
    s += [P(f"La documentación permite identificar nueve decisiones que determinaron la forma del sistema. La {ref('t_dec')} las resume. Después se discuten tres de ellas.")]
    s += table([["Decisión", "Alternativas consideradas", "Costo asumido", "Documento"],
                ["PostgreSQL como único almacén y cola; monolito modular", "Microservicios; Redis o RabbitMQ para la cola", "El caudal de la cola queda limitado por PostgreSQL", "ADR-001"],
                ["Reservar solo al confirmar, todo o nada", "Reservar al cotizar o al enviar", "Una cotización puede prometer lo que luego no está; se rechaza y se pide una nueva", "Plan fuente; fase 2c"],
                ["Plazo como grafo con ruta crítica", "Sumar duraciones; duración fija por producto", "No modela capacidad de máquinas ni turnos", "Fase 2b"],
                ["Correo por HTTP con Brevo", "Resend, relé SMTP, SES, Postmark, SendGrid", "Adjunto de 3,5 MB; dominio propio recomendado", "ADR-003"],
                ["Catálogo 3D precalculado en bucket", "Inventor en Windows; generación por solicitud", "Cada cambio exige construir y publicar; el 3D solo se ve en Acrobat de escritorio", "ADR-004"],
                ["Medidas libres bajo demanda con caché", "Solo opciones; multiplicar el catálogo", "Dos caminos para obtener el PDF; dependencia de la pila CAD en el servicio", "README del constructor"],
                ["El servicio es dueño del esquema; contratos versionados", "Copias por repositorio; paquete compartido", "El dominio del catálogo se sincroniza con una prueba de identidad entre repositorios", "Fase 4"],
                ["Modelos de dron importados de STEP del equipo, con opciones añadidas por código", "Reescribir todo el chasis en código; solo STEP fijos", "El equipo de drones mantiene la geometría base y el constructor añade pivotes y bahía", "README del constructor"],
                ["Vendedor con productos inactivos hasta la revisión del administrador", "Publicación directa", "Un paso de revisión humana antes de llegar al cliente", "Migración 0003"]],
               [118, 112, 150, CW - 380], "Decisiones de diseño, alternativas y costos asumidos", "t_dec", note=f"Fuente: {G} (2026d, ADR-001 a ADR-004 y documentos de las fases 2 a 4; 2026a, 2026b).")
    s += [P("El catálogo precalculado convirtió un riesgo de integración con software propietario en una tarea de construcción reproducible. A cambio, cada combinación debía existir de antemano, y el equipo lo resolvió con el servicio de generación bajo demanda. "
            "El sistema opera así con dos regímenes, uno de combinaciones discretas y otro de medidas continuas, y ambos se alimentan del mismo generador, lo que mantiene la coherencia entre ellos."),
          P("Aplazar la reserva hasta la confirmación evita bloquear inventario por ofertas que quizá no se acepten, y traslada al cliente el riesgo de que el material ya no esté. La política de rechazo total ante cualquier faltante es sencilla y conservadora. "
            "Una revisión humana, que es la alternativa, ya está prevista en el modelo de estados."),
          P("Importar los ensamblajes STEP del equipo de drones y completarlos con piezas generadas por código permitió respetar el diseño original y, al mismo tiempo, cubrir las opciones que pidió la gerencia sin rehacer el modelo. "
            "El procedimiento de fabricación y la ficha mecatrónica se calculan a partir de los mismos parámetros, de modo que cada opción del configurador se refleja en el modelo, el plano, el costo y el plazo.")]
    s += H("9.2 Contraste con el marco de referencia", 1)
    s += [P("Los conceptos de la sección 3 se aplicaron de forma directa. El modelado paramétrico (Shah y Mäntylä, 1995) se concretó en generadores por código cuyos parámetros coinciden con los que ve el cliente. "
            "El método de la ruta crítica (Kelley y Walker, 1959) se implementó sobre un calendario de días hábiles, se extendió para propagar la incertidumbre y alimenta la hoja de tiempos del informe de manufactura. "
            "La modularidad (Parnas, 1972; Fowler, 2015) se sostuvo con 13 módulos y una verificación automática de límites. Los registros de decisión (Nygard, 2011) se mantuvieron para las decisiones de mayor impacto. "
            "Para las contraseñas y los tokens se aplicaron Argon2id y resúmenes.")]
    s += H("9.3 Alcance de los datos y proyección", 1)
    s += [P("Los precios, tiempos, márgenes, impuestos y tarifas cargados en la plataforma son valores de referencia, identificados como tales, que el propietario del negocio y el equipo industrial reemplazan desde el panel de administración, "
            "incluidos el proveedor y el enlace de compra de cada material. La automatización con Autodesk Inventor sobre una máquina virtual, desarrollada por un integrante, se mantiene como una vía complementaria al catálogo precalculado, y el plano en DWG se genera en equipos con AutoCAD. "
            "El tema de dron incluye las configuraciones True X, Dead cat y hexacóptero. La ficha técnica calcula el centro de gravedad de los drones con masas de referencia de motores, batería, electrónica, cámara y carga útil, y la hoja de plan de corte distribuye los tableros del mobiliario y de las cajas en hojas estándar de 2.440 por 1.220 mm, con el aprovechamiento de cada hoja.")]
    s += H("9.4 Lecciones aprendidas", 1)
    s += B(["Escribir el plan antes del código permitió implementar nueve tareas del backend en dos días. Mantener ese plan exigió revisiones de consistencia y verificaciones automáticas.",
            "Un estudio previo corto y medido permitió cambiar de arquitectura ante el riesgo de Inventor sin perder semanas de trabajo.",
            "Cada opción que se ofrece al cliente multiplica el trabajo en otro punto del sistema. Las medidas libres trasladaron ese costo a la generación bajo demanda.",
            "Convertir los modelos de los equipos de diseño a código (CadQuery y build123d) fue lo que permitió ejecutarlos en un servidor sin licencia y ofrecer parámetros al cliente.",
            "La división en cuatro repositorios dejó copias de contratos y dominios que se sincronizan con pruebas de identidad entre repositorios."])

    s += H("10. Conclusiones y recomendaciones")
    s += H("10.1 Conclusiones", 1)
    s += [P("El proyecto cumplió su objetivo general: la plataforma deriva de una misma configuración el modelo tridimensional con su despiece, el plano en PDF y DWG, la ficha mecatrónica, el precio, el plazo, el informe de manufactura y la reserva, "
            "con las reglas de coherencia e inmutabilidad previstas en el diseño. El resultado incluye 21 páginas de interfaz, 72 operaciones de la API, 21 tablas con restricciones y la cadena de generación de modelos y documentos."),
          P("El área de diseño entregó las cuatro familias de producto integradas con modelo, plano y visor: mobiliario de estudio para pasillo, mesas de exterior, cajas musicales y chasis de dron, con 111 combinaciones precalculadas. "
            "Cada integrante aportó desde su especialidad, desde el modelado en Inventor y en código, el diseño electrónico y el algoritmo de las cajas musicales, hasta la arquitectura, el despliegue y la interfaz de la plataforma, como detalla la sección 6."),
          P("Los cuatro requisitos del cliente (tamaños en la cotización, selección de colores, obtención del plano y modelos parametrizados en una carpeta) quedaron cubiertos, y los entregables de la gerencia para los cuatro temas de trabajo se abordaron con el configurador web, el paquete CAD/CAM y el informe de manufactura y costos, con los pendientes que se indican en la sección 10.3."),
          P("El cambio de Inventor a un catálogo precalculado y la posterior generación bajo demanda fueron las decisiones de mayor impacto. Ambas redujeron el riesgo técnico y quedaron documentadas con sus alternativas.")]
    s += H("10.2 Recomendaciones y líneas de ampliación", 1)
    s += table([["Línea de trabajo", "Detalle", "Responsable sugerido"],
                ["Datos de proveedores y precios reales", "Cargar en el formulario de materiales las cotizaciones y enlaces del equipo industrial", "Industrial y propietario del negocio"],
                ["Correo en producción", "Dominio con SPF, DKIM y DMARC y prueba con un PDF real", "Operación"],
                ["Anidado de cortes", "Sustituir la heurística por hileras con un optimizador de corte y exportar el programa de la sierra", "Desarrollo e industrial"],
                ["Integración de Inventor", "Conectar el servidor de automatización COM al catálogo como vía complementaria", "Desarrollo"],
                ["Algoritmo de audio en la web", "Llevar el algoritmo mp3 a peine y cilindro al diseñador de pines de la plataforma", "Cajas musicales y desarrollo"],
                ["Medición bajo demanda", "Medir el tiempo de construcción en el servicio y definir la limpieza de la caché", "Desarrollo"],
                ["Retención de datos", "Definir cuánto se conservan trabajos, registros de correo y destinatarios (R11)", "Propietario del negocio"]],
               [118, 250, CW - 368], "Líneas de ampliación", "t_futuro", note="Fuente: elaboración propia.")
    s += H("10.3 Actualización posterior: identidad, publicación y entregables", 1)
    s += [P("Después de la versión inicial de este informe se rediseñó la interfaz sin cambiar su comportamiento: identidad gráfica propia (símbolo, color y la familia Archivo), manual de marca, manual de usuario, guía de la aplicación y dos videos. "
            "También se preparó la configuración para publicar el sistema en planes gratuitos (carpeta <i>deploy</i>); la publicación queda pendiente de crear las cuentas."),
          P("Los entregables de la gerencia se reunieron así: el informe de manufactura y costos (<i>docs/industrial</i>), con cantidades tomadas de los modelos 3D, tiempos calculados con tasas de proceso declaradas y proveedores consultados el 18 de diciembre; un paquete CAD/CAM por familia con modelo STEP, planos con rótulo y símbolo de proyección, vista 3D y lista de piezas (<i>docs/cad</i>); y los esquemáticos redibujados de las cajas musicales con su lista de redes (<i>docs/electronica</i>)."),
          P("El equipo de Industrial confirmó los supuestos y los precios y cronometró los procesos el 16 de diciembre. Quedan pendientes: comparar los esquemáticos y placas de KiCad reconstruidos (<i>docs/electronica/kicad</i>) con los archivos originales, que no están disponibles; medir los módulos antes de fabricar las placas; y que alguien revise y firme los planos.")]
    return s


def refs():
    R = ["American Psychological Association. (2020). <i>Publication manual of the American Psychological Association</i> (7.ª ed.). https://doi.org/10.1037/0000165-000",
         "Biryukov, A., Dinu, D., Khovratovich, D., y Josefsson, S. (2021). <i>Argon2 memory-hard function for password hashing and proof-of-work applications</i> (RFC 9106). Internet Engineering Task Force. https://doi.org/10.17487/RFC9106",
         "Computación Gráfica 2026-2S. (2026a). <i>marketplace-backend</i> [Código fuente]. GitHub. https://github.com/computacion-grafica-2026-2s/marketplace-backend",
         "Computación Gráfica 2026-2S. (2026b). <i>marketplace-cad-worker</i> [Código fuente]. GitHub. https://github.com/computacion-grafica-2026-2s/marketplace-cad-worker",
         "Computación Gráfica 2026-2S. (2026c). <i>marketplace-frontend</i> [Código fuente]. GitHub. https://github.com/computacion-grafica-2026-2s/marketplace-frontend",
         "Computación Gráfica 2026-2S. (2026d). <i>marketplace-platform</i> [Repositorio de documentación y contratos]. GitHub. https://github.com/computacion-grafica-2026-2s/marketplace-platform",
         "Computación Gráfica 2026-2S. (2026e). <i>Cuadros de conformación de los equipos de diseño y de desarrollo</i> [Documento interno no publicado].",
         "Computación Gráfica 2026-2S. (2026f). <i>Aportes individuales - Proyecto Computación gráfica</i> [Documento de entrega final, interno y no publicado].",
         "Computación Gráfica 2026-2S. (2026g). <i>Proyectos para desarrollar en Computación Gráfica 2026</i> [Documento de la gerencia, interno y no publicado].",
         "Ecma International. (2007). <i>Universal 3D file format</i> (4.ª ed., ECMA-363). https://ecma-international.org/publications-and-standards/standards/ecma-363/",
         "Fielding, R. T. (2000). <i>Architectural styles and the design of network-based software architectures</i> [Tesis doctoral, University of California, Irvine].",
         "Fowler, M. (2015, 3 de junio). <i>Monolith first</i>. martinfowler.com. https://martinfowler.com/bliki/MonolithFirst.html",
         "International Organization for Standardization. (1979). <i>Technical drawings — Scales</i> (ISO 5455:1979).",
         "International Organization for Standardization. (2001). <i>Technical drawings — General principles of presentation — Part 30: Basic conventions for views</i> (ISO 128-30:2001).",
         "International Organization for Standardization. (2008). <i>Document management — Portable document format — Part 1: PDF 1.7</i> (ISO 32000-1:2008).",
         "Kelley, J. E., Jr., y Walker, M. R. (1959). Critical-path planning and scheduling. En <i>Papers presented at the December 1–3, 1959, Eastern Joint IRE-AIEE-ACM Computer Conference</i> (pp. 160–173). ACM. https://doi.org/10.1145/1460299.1460318",
         "Khronos Group. (2021). <i>glTF 2.0 specification</i>. https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
         "Nygard, M. (2011, 15 de noviembre). <i>Documenting architecture decisions</i>. Cognitect. https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions",
         "Parnas, D. L. (1972). On the criteria to be used in decomposing systems into modules. <i>Communications of the ACM, 15</i>(12), 1053–1058. https://doi.org/10.1145/361598.361623",
         "PostgreSQL Global Development Group. (2024). <i>PostgreSQL 16 documentation: SELECT</i> [Documentación]. https://www.postgresql.org/docs/16/sql-select.html",
         "Shah, J. J., y Mäntylä, M. (1995). <i>Parametric and feature-based CAD/CAM: Concepts, techniques, and applications</i>. John Wiley & Sons."]
    return H("Referencias") + [Paragraph(r, S["ref"]) for r in R]


def annexes():
    s = [PageBreak()]
    s += H("Anexo A. Glosario")
    G_ = [("ADR", "Registro de decisión de arquitectura: documento breve con contexto, decisión y consecuencias."),
          ("BOM", "Lista de materiales de un producto."), ("build123d", "Biblioteca de Python para modelar sólidos por código."),
          ("CadQuery", "Biblioteca de Python para modelar sólidos por código, usada por los equipos de diseño."),
          ("CPM", "Método de la ruta crítica."), ("DAG", "Grafo dirigido sin ciclos."), ("DWG", "Formato nativo de dibujos de AutoCAD."),
          ("ENUM", "Parámetro con un conjunto cerrado de opciones."), ("Despiece", "Vista que separa las piezas de un ensamble para mostrar cómo se arma."),
          ("Ficha mecatrónica", "Hoja con los componentes electrónicos y mecánicos comerciales asociados a un producto."),
          ("GLB", "Formato glTF binario para mostrar modelos 3D en el navegador."), ("Idempotente", "Operación cuya repetición produce el mismo resultado que una sola ejecución."),
          ("KiCad", "Programa de diseño de circuitos y placas electrónicas (PCB)."),
          ("Manifiesto", "Archivo que lista cada modelo del catálogo con sus archivos, tamaños y huellas SHA-256."), ("Bajo demanda", "Generado en el momento de la solicitud y guardado en caché."),
          ("Primer diedro", "Sistema de proyección en el que la vista superior se dibuja debajo de la frontal."), ("Copia congelada", "Dato (configuración, precio, supuestos) que no cambia después de la cotización."),
          ("STEP", "Formato de intercambio de modelos CAD."), ("U3D", "Formato 3D que Adobe Acrobat puede incrustar en un PDF.")]
    s += table([["Término", "Significado"]] + [[f"<b>{a}</b>", b] for a, b in G_], [90, CW - 90], "Glosario de términos", "t_glos")
    s += H("Anexo B. Tablas de la base de datos")
    T = [("users", "Cuentas de clientes, vendedores y administradores"), ("refresh_tokens", "Sesiones renovables, solo con resumen"), ("products", "Productos vendibles y componentes, con su propietario"),
         ("product_parameters", "Opciones configurables de cada producto"), ("product_components", "Componentes de un producto y su cantidad"),
         ("production_operations", "Pasos de fabricación, ensamblaje, empaque y transporte"), ("operation_dependencies", "Aristas del grafo entre operaciones"),
         ("operation_component_inputs", "Una operación requiere un componente terminado"), ("operation_materials", "Material que consume cada operación"),
         ("materials", "Materiales, su existencia y su proveedor"), ("material_prices", "Historial de precios con vigencia"), ("pricing_parameters", "Tarifas, margen e impuestos con vigencia"),
         ("transport_rates", "Duración y precio de envío por destino"), ("inventory_reservations", "Material apartado por un pedido"),
         ("quotations", "Cotización con sus copias congeladas"), ("quotation_materials", "Materiales de una cotización, copiados"),
         ("confirmation_tokens", "Enlaces de confirmación, solo con resumen"), ("orders", "Pedido confirmado, uno por cotización"), ("jobs", "Cola de trabajos"),
         ("email_logs", "Un registro por intento de correo"), ("admin_audit_log", "Bitácora de cambios del administrador")]
    s += table([["N.º", "Tabla", "Función"]] + [[str(i), f"<font name='Mono' size='8.6'>{a}</font>", b] for i, (a, b) in enumerate(T, 1)], [30, 150, CW - 180],
               "Las 21 tablas de la base de datos", "t_bd", note=f"Fuente: {G} (2026d, docs/phase6/01-modelos-base-de-datos.md; 2026a, migraciones 0002 y 0003).")
    s += H("Anexo C. Operaciones de la interfaz por grupo de rutas")
    s += table([["Grupo", "Rutas", "Propósito"],
                ["/auth", "5", "Registro, inicio y cierre de sesión, renovación y usuario actual"], ["/products", "5", "Catálogo público, parámetros, modelo 3D y validación de configuración"],
                ["/quotations", "5 (6 operaciones)", "Crear, listar, consultar y seguir el estado de una cotización; descargar su plano; confirmar desde la cotización"], ["/confirmations", "1 (2 operaciones)", "Vista previa (GET) y confirmación (POST) con el token"],
                ["/orders", "2", "Pedidos del cliente"], ["/downloads", "1", "Descarga firmada del documento"],
                ["/admin", "33 (42 operaciones)", "Materiales con proveedor, precios, inventario, productos, estructura de producción, cotizaciones, informe de manufactura, trabajos y bitácora"],
                ["/seller", "3 (4 operaciones)", "Productos y parámetros del vendedor"],
                ["/internal", "3", "Reclamar, latido y resultado del worker CAD"], ["/health", "2", "Estado del proceso y de la base de datos"]],
               [90, 90, CW - 180], "Rutas de la interfaz de programación", "t_api", note=f"60 rutas y 72 operaciones en total. Fuente: {G} (2026a, openapi/openapi.json).")
    s += [PageBreak()] + H("Anexo D. Cronología de entregas")
    ch = [["25 nov.", "Paquete de diseño de las fases 1 a 4; backend B1 a B5; frontend F1 y F2"],
          ["26 nov.", "Backend B6 a B9; frontend F3 a F5; worker simulado; integración continua de la plataforma"],
          ["28 nov.", "Corrección de errores del frontend y refresco visual"],
          ["3 a 6 dic.", "Categorías en español; catálogo de tres niveles; imágenes; rediseño y traducción"],
          ["7 dic.", "ADR-003 (Brevo); correo por HTTP; estudio previo del PDF 3D; contrato del catálogo y ADR-004; generador del exterior; logotipo"],
          ["8 dic.", "Constructor de catálogo y generador del interior; catálogo 3D en el backend; visor 3D"],
          ["9 dic.", "Prueba local con MinIO; Compose y guía de despliegue; proxy de mismo origen; marca Nexora; catálogo público; confirmar desde la cotización; primera ejecución en Railway"],
          ["13 a 15 dic.", "Plano técnico en el PDF y en el correo; largo y ancho paramétricos del exterior; cajas musicales por código; medidas libres con generación bajo demanda"],
          ["16 a 18 dic.", "Tamaños y colores en la cotización; plano en la web y en DWG; despiece; ficha mecatrónica; proveedores e informe de manufactura; rol de vendedor; búsqueda en el catálogo; "
                           "chasis de dron con brazos plegables y bahía; mobiliario de pasillo con mesa abatible; diseñador de pines; exportación a carpeta"]]
    s += table([["Fecha", "Entrega"]] + ch, [60, CW - 60], "Hitos por fecha", "t_crono", note=f"Fuente: historial de Git de {G} (2026a–2026d).")
    return s
