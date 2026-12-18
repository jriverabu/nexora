# Publicar Nexora gratis y sin tarjeta

| Pieza | Servicio |
|---|---|
| Web | Vercel (Hobby) |
| API, workers y generador de modelos | Render (Free) |
| Base de datos | Neon (Free) |
| Archivos (modelos, planos) | Supabase Storage (Free) |
| Correo | Brevo (Free) |

Límites que hay que conocer: Render apaga los servicios tras 15 minutos sin visitas (la primera visita tarda cerca de un
minuto) y da 0,1 de procesador, así que la primera vista 3D de una medida nueva tarda entre un minuto y medio y varios
minutos (medido: 86 s). Mientras los servicios duermen no se envían correos; salen cuando alguien vuelve a entrar.
Supabase pausa un proyecto tras una semana sin uso. Comprueba las condiciones vigentes de cada servicio al registrarte.

## Pasos

1. **Neon:** crea un proyecto y copia la cadena de conexión. Cambia `postgresql://` por `postgresql+psycopg://`.
2. **Supabase:** crea un proyecto y un bucket privado `catalog`. En Storage > S3 copia endpoint, región y crea una clave.
3. **Brevo:** verifica el correo remitente y crea una clave de API.
4. **Catálogo:** con Docker abierto, desde la carpeta del repositorio, sube los 111 modelos una sola vez (tarda varios
   minutos). Cambia los cinco valores entre `<>` por los de Supabase:

   ```powershell
   docker build -t nexora-catalog -f marketplace-cad-worker/tools/catalog-builder/Dockerfile marketplace-cad-worker/tools
   ```

   ```powershell
   docker run --rm -v "${PWD}/marketplace-cad-worker/tools/catalog-builder/sources/drones:/sources/drones:ro" -e S3_ENDPOINT="<endpoint>" -e S3_BUCKET="catalog" -e S3_ACCESS_KEY_ID="<id>" -e S3_SECRET_ACCESS_KEY="<secreto>" -e S3_REGION="<region>" -e CATALOG_GIT_SHA="$(git rev-parse --short=7 HEAD)" --entrypoint sh nexora-catalog -ec "catalog-builder build --group all --out /tmp/out --sources /sources && catalog-builder verify --out /tmp/out && catalog-builder upload --out /tmp/out"
   ```

5. **Render:** New > Blueprint y elige este repositorio. Completa las variables que pide. `APP_BASE_URL` y
   `CORS_ALLOWED_ORIGINS` son la dirección de Vercel; `CAD_ONDEMAND_URL` la de `nexora-models`.
6. **Vercel:** importa el repositorio con *Root Directory* `marketplace-frontend` y define
   `BACKEND_INTERNAL_URL` (dirección de `nexora-api`) y `PROXY_SHARED_SECRET` (el mismo valor que `TRUSTED_PROXY_SECRET`
   en Render).
7. Entra con el correo y la contraseña de administrador que pusiste (`SEED_ADMIN_EMAIL` y `SEED_ADMIN_PASSWORD`, de 12
   caracteres o más), crea una cuenta y pide una cotización.

## Datos que arrancan cargados

Cada arranque crea lo que falte: el administrador, los materiales con su proveedor y precio, los procesos, las tarifas,
el margen y el IVA del informe de manufactura y costos, en pesos (`marketplace-backend/scripts/datos_negocio.json`). Lo
que cambies después desde el panel de administración no se sobrescribe, salvo los procesos, que siguen al archivo. El
inventario inicial de 500 unidades por material es un supuesto: cámbialo por un conteo real en el panel.

Las claves se escriben solo en los paneles de cada servicio, nunca en el repositorio.
