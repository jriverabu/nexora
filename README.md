# Nexora

Plataforma de cotización de productos paramétricos (mobiliario de estudio, mesas de exterior, cajas musicales y chasis de dron) con visor 3D, planos en PDF y cotización por correo.

| Carpeta | Contenido |
|---|---|
| `marketplace-backend` | API (FastAPI, PostgreSQL) y workers de cotización y correo |
| `marketplace-frontend` | Web (Next.js) |
| `marketplace-cad-worker` | Generador de modelos 3D y planos |
| `marketplace-platform` | Docker Compose y documentación técnica |
| `docs` | Manual de usuario, guía de la aplicación, manual de marca, videos e informe final |

## Instalación desde cero

Requisitos: Docker Desktop abierto, Git y unos 15 GB libres. La primera vez necesita internet.

```powershell
.\setup.ps1
```

Si los puertos 3000 o 9000 están ocupados:

```powershell
.\setup.ps1 -FrontendPort 3100 -MinioPort 9300
```

El script crea las claves locales, levanta los servicios, carga los datos iniciales y genera los modelos 3D. Al terminar muestra la dirección de la web y del buzón de correo de prueba.

Detener (conserva los datos):

```powershell
docker compose -p nexora stop
```

Volver a arrancar:

```powershell
docker compose -p nexora start
```

## Alcance

Es una instalación local de desarrollo. Antes de publicarla en internet faltan:

- Un proveedor de correo real (`EMAIL_PROVIDER` en `compose/env/backend.env`); en local los correos quedan en Mailpit.
- Claves y dominio propios, HTTPS y un almacenamiento S3 gestionado. Guía: `marketplace-platform/docs`.
- Precios, proveedores y enlaces de compra reales: los cargados son de referencia.

El plano DWG se genera aparte, en un equipo Windows con AutoCAD. La integración con Autodesk Inventor no está incluida.

Los flujos de CI de cada carpeta no se ejecutan en este repositorio único: habría que moverlos a `.github/workflows` de la raíz.
