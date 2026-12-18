# Publicar Nexora gratis y sin tarjeta

| Pieza | Servicio |
|---|---|
| Web | Vercel (Hobby) |
| API, workers y generador de modelos | Render (Free) |
| Base de datos | Neon (Free) |
| Archivos (modelos, planos) | Supabase Storage (Free) |
| Correo | Brevo (Free) |

Límites que hay que conocer: Render apaga los servicios tras 15 minutos sin visitas (la primera visita tarda cerca de un
minuto) y da 0,1 de procesador, así que la vista 3D de una medida nueva tarda más de 30 segundos: la web muestra que no
está disponible y hay que reintentar. Supabase pausa un proyecto tras una semana sin uso. Comprueba las condiciones
vigentes de cada servicio al registrarte.

## Pasos

1. **Neon:** crea un proyecto y copia la cadena de conexión. Cambia `postgresql://` por `postgresql+psycopg://`.
2. **Supabase:** crea un proyecto y un bucket privado `catalog`. En Storage > S3 copia endpoint, región y crea una clave.
3. **Brevo:** verifica el correo remitente y crea una clave de API.
4. **Catálogo:** sube los 111 modelos desde tu equipo, una sola vez:

   ```powershell
   docker compose -p nexora -f marketplace-platform/compose/docker-compose.yml -f marketplace-platform/compose/docker-compose.catalog.yml run --rm -e S3_ENDPOINT=<endpoint> -e S3_BUCKET=catalog -e S3_ACCESS_KEY_ID=<id> -e S3_SECRET_ACCESS_KEY=<secreto> -e S3_REGION=<region> -e S3_ADDRESSING_STYLE=path --no-deps catalog-builder
   ```

5. **Render:** New > Blueprint y elige este repositorio. Completa las variables que pide. `APP_BASE_URL` y
   `CORS_ALLOWED_ORIGINS` son la dirección de Vercel; `CAD_ONDEMAND_URL` la de `nexora-models`.
6. **Vercel:** importa el repositorio con *Root Directory* `marketplace-frontend` y define
   `BACKEND_INTERNAL_URL` (dirección de `nexora-api`) y `PROXY_SHARED_SECRET` (el mismo valor que `TRUSTED_PROXY_SECRET`
   en Render).
7. Entra con el correo y la contraseña de administrador que pusiste, crea una cuenta y pide una cotización.

Las claves se escriben solo en los paneles de cada servicio, nunca en el repositorio.
