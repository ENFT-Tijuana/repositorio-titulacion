# Repositorio institucional de trabajos de titulación · ENFT

Versión independiente inspirada en el flujo de Red CAENN, sin sus cuentas, registros ni credenciales. El catálogo comienza vacío. No se trata de un sistema de control escolar.

## Abrir y revisar
El directorio dist incluido contiene la página terminada: abra dist/index.html. Para reconstruirlo: Python 3.10 o posterior, ejecutar `python3 scripts/build.py` desde la carpeta. Para servirlo localmente: `python3 -m http.server 8000 --directory dist`. Abrir http://localhost:8000.

Las siete denominaciones de licenciatura y cuatro modalidades son propuestas iniciales: cotejarlas con el catálogo y normativa oficiales de cada plan antes de publicar. Cambiar opciones en datos/config.json. El nombre de la institución es texto, no un escudo oficial; sustituirlo si se proporciona el archivo autorizado.

## Instalación con el correo oficial (a cargo de personal autorizado)
1. Desde el correo institucional, registrar una cuenta GitHub institucional o crear una organización institucional administrada por personal autorizado. Usar cuentas individuales de responsables con roles, recuperación y segundo factor; evitar compartir contraseñas. Elegir un repositorio nuevo, por ejemplo repositorio-titulacion.
2. Subir el contenido de esta carpeta (incluidos .github y .gitignore; no dist ni archivos internos) a la rama main del repositorio nuevo. Nunca subir el archivo de contexto de Red CAENN. Si el repositorio será público, todos sus commits y metadatos serán públicos; no incluir expedientes, listados de alumnos, autorizaciones ni versiones no revisadas.
3. En Settings > Pages seleccionar GitHub Actions; ejecutar el flujo Publicar repositorio desde Actions. Revisar URL de publicación, audiencia y HTTPS. Configurar un dominio institucional si se dispone de uno y actualizar datos/config.json con esa URL. No se ha conectado ni probado una cuenta GitHub real en esta entrega. Verificar las condiciones y límites vigentes del plan antes de activar el servicio.
4. El repositorio tiene indexación desactivada de inicio; esto NO es control de acceso. Una página pública es accesible por URL. Habilitar indexación en datos/config.json solo una vez autorizada la difusión institucional.
5. Ingresar el correo público designado para contacto en config.json, no el personal de un responsable.

## Flujo de gestión con Google Sheets (opcional; recomendado)
Crear un Google Sheet nativo en el Drive institucional, llamado Catálogo de titulación, con una pestaña **Trabajos**. Importar datos/plantilla-google-sheets.csv. Guardar archivos PDF autorizados en una carpeta institucional de difusión pública separada de los expedientes privados. Usar enlaces HTTPS de lectura que funcionen fuera de la cuenta institucional; verificar en ventana sin sesión, y no habilitar edición pública. Para trabajos sin permiso de texto completo se puede autorizar solamente su ficha dejando pdf_url vacío.

Columnas:
- id: t0001, t0002… estable; no reutilizar.
- titulo: título exacto; autores: nombre o nombres en orden, separados por punto y coma.
- licenciatura y modalidad: exactamente como datos/config.json.
- anio: año de titulación de cuatro cifras.
- asesor, resumen, palabras_clave: datos autorizados; palabras separadas por punto y coma.
- pdf_url: enlace HTTPS al texto autorizado; opcional.
- licencia: condiciones de uso confirmadas, sin atribuir licencias no concedidas.
- publicar y autorizacion: “sí” en ambas celdas para incluir el registro. Autorizar la metadata y el PDF por separado según el caso; el archivo de evidencia de autorización permanece privado. No incluirlo en la hoja pública ni en el GitHub.

La hoja no tiene que ser pública. El flujo de sincronización toma solo las columnas permitidas, omite filas no aprobadas y genera una propuesta de cambios (pull request). Revisar también los archivos PDF, la titularidad, metadatos y datos personales antes de publicar. El administrador institucional debe revisar el PR y aprobar la integración a main. Una vez integrado, el flujo de publicación regenera el sitio. Para retirar contenido: descartar el permiso de publicación, revisar la eliminación y retirar también el acceso público del archivo PDF. Un repositorio público conserva historial y copias externas: no usar este método para datos confidenciales ni fiarse del borrado posterior.

### Conexión técnica sin llaves (Workload Identity Federation)
Configurar con el responsable técnico de la Normal:
- Proyecto Google Cloud institucional independiente, con APIs Google Sheets, IAM Credentials y STS habilitadas.
- Cuenta de servicio de lectura compartida como Lector de la hoja. No crear llaves permanentes.
- Pool y proveedor OIDC para GitHub con issuer https://token.actions.githubusercontent.com; mapear google.subject=assertion.sub y restringir la condición al repositorio exacto y rama main: assertion.repository=='ORGANIZACION/REPOSITORIO' && assertion.ref=='refs/heads/main'.
- Conceder roles/iam.workloadIdentityUser en la cuenta de servicio únicamente al principal correspondiente al repositorio (añadir attribute.repository=assertion.repository al mapeo del proveedor y restringir principalSet al repositorio). Consultar la documentación vigente de Google y GitHub antes de configurar el proyecto.
- En GitHub Settings > Secrets and variables > Actions > Variables ingresar GCP_WIF_PROVIDER (nombre completo del proveedor), GCP_SERVICE_ACCOUNT (correo de cuenta de servicio) y GOOGLE_SHEET_ID (ID de la nueva hoja).
- Permitir GitHub Actions crear PRs según las políticas institucionales y comprobar que el flujo “Sincronizar catálogo desde Google Sheets” ejecutado manualmente crea el PR. Revisar, integrar y comprobar la publicación.
- Por defecto, el flujo es manual. Una vez verificado, el equipo puede habilitar una programación periódica y gestionar alertas de fallos.

### Alternativa sin Google Cloud
Mantener la hoja y exportar solamente los registros autorizados a datos/trabajos.csv con sus 11 encabezados originales. Revisar y versionar ese archivo desde GitHub; el sitio se construye automáticamente. No agregar columnas de control interno.

## Alcance de esta versión
- Catálogo, búsqueda sin acentos, filtros, URLs de ficha independientes, exportación CSV filtrada, cita sugerida y enlace a texto completo.
- Sin registros ficticios publicados ni credenciales. Sin panel de cuentas ni almacenamiento de PDF propio. Las referencias son orientativas; antes de afirmar cumplimiento APA 7 revisar autores y tipo de documento.
- Las fichas tienen IDs estables siempre que se conserve el registro. Retirar una fila elimina su página en la siguiente publicación; no se incluye todavía un archivo de fichas retiradas ni preservación documental de largo plazo.
- El sitio no sustituye una plataforma de preservación académica formal. Validación de permisos, protección de datos y políticas de acceso son responsabilidad de las autoridades institucionales.
