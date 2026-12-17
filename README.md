## Guía de instalación, pruebas y despliegue

Este proyecto fue desarrollado por Diego Palma y Guido Lindao para Gestión de la Configuración del Software. Permite registrar libros y personas, gestionar préstamos y devoluciones, y consultar la disponibilidad de los ejemplares.

### Tecnologías y servicios

| Herramienta                   | Uso en el proyecto                                          | Documentación oficial                                                                                                               |
| ----------------------------- | ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Python                        | Lenguaje de la aplicación y ejecución de pruebas            | [python.org](https://www.python.org/downloads/)                                                                                     |
| Flask                         | Aplicación web                                              | [flask.palletsprojects.com](https://flask.palletsprojects.com/)                                                                     |
| Flask-SQLAlchemy y SQLAlchemy | Acceso a las bases de datos                                 | [flask-sqlalchemy.palletsprojects.com](https://flask-sqlalchemy.palletsprojects.com/)                                               |
| SQLite                        | Base de datos para desarrollo local y pruebas               | [sqlite.org](https://www.sqlite.org/)                                                                                               |
| PostgreSQL y psycopg          | Base de datos en la nube y controlador                      | [postgresql.org](https://www.postgresql.org/) y [psycopg.org](https://www.psycopg.org/)                                             |
| Git y GitHub                  | Versiones, repositorio y trabajo colaborativo               | [git-scm.com](https://git-scm.com/) y [github.com](https://github.com/)                                                             |
| Jenkins y Java                | Automatización del pipeline                                 | [jenkins.io](https://www.jenkins.io/)                                                                                               |
| Render y Gunicorn             | Publicación de la aplicación web                            | [render.com](https://render.com/docs/deploy-flask) y [gunicorn.org](https://gunicorn.org/)                                          |
| Cloudflare Tunnel             | Dirección temporal para recibir el webhook en Jenkins local | [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-local-tunnel/) |
| Gmail y Email Extension       | Notificaciones de Jenkins                                   | [Jenkins Email Extension](https://plugins.jenkins.io/email-ext/)                                                                    |

Durante la práctica se utilizaron Windows, Python 3.14.2, Git 2.51.0, Java 25, Jenkins 2.580.3 y PostgreSQL 18. Las versiones de los paquetes de Python están especificadas en `requirements.txt`.

### 1. Preparar el proyecto en Windows

Instala Git y Python desde sus páginas oficiales. En PowerShell verifica que ambos estén disponibles:

```powershell
git --version
py --version
```

Clona el repositorio y entra en su carpeta:

```powershell
git clone https://github.com/Diegopalma123/sistema-biblioteca.git
cd sistema-biblioteca
```

Crea un entorno virtual e instala las dependencias:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

No es obligatorio activar el entorno virtual: los comandos anteriores llaman directamente a su intérprete. Para ejecutarlo:

```powershell
.\.venv\Scripts\python.exe app.py
```

Abre [http://127.0.0.1:5000](http://127.0.0.1:5000). Para detener el servidor, vuelve a la terminal y presiona `Ctrl + C`.

Si `DATABASE_URL` no está definida, la aplicación utiliza SQLite local en `instance/`. Los datos locales no se copian automáticamente a la base de Render. No subas `.venv`, `instance`, contraseñas ni archivos `.env` a GitHub.

### 2. Ejecutar las pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

En la práctica se ejecutaron cinco pruebas con resultado `OK`. Los casos usan una base temporal en memoria para comprobar la página inicial, validaciones, préstamos y devoluciones.

### 3. Trabajo colaborativo con GitHub

Para crear cambios desde la rama principal:

```powershell
git checkout main
git pull origin main
git checkout -b feature/nombre-del-cambio
```

Después de editar y probar los archivos:

```powershell
git status
git add .
git commit -m "Describir el cambio"
git push -u origin feature/nombre-del-cambio
```

En GitHub crea un pull request hacia `main`, describe los cambios, solicita una revisión e intégralos mediante merge. Si hay conflictos, revísalos antes de completar la integración. Luego actualiza la rama principal con `git checkout main` y `git pull origin main`.

### 4. Publicación de prueba en Render

La implementación utilizada conecta el repositorio de GitHub a un **Web Service** de Render y usa una base **PostgreSQL** en la misma región. Los datos locales no se migran solos.

Configuración utilizada:

- **Rama:** `main`.
- **Región:** Oregon (US West), igual para la aplicación y la base de datos.
- **Build Command:** `pip install -r requirements.txt`.
- **Start Command:** `gunicorn app:app`.
- **Variable de entorno:** `DATABASE_URL` con la URL interna de PostgreSQL, configurada de forma privada en Render.
- **Auto-Deploy:** `Off`, para que Jenkins inicie los despliegues posteriores a las pruebas.

Para crear los recursos, consulta [la guía de Flask en Render](https://render.com/docs/deploy-flask) y [la guía de PostgreSQL](https://render.com/docs/postgresql-creating-connecting). Selecciona el plan que corresponda y revisa las condiciones y cargos antes de confirmar. El plan gratuito tiene límites: la base de datos gratuita vence y el servicio web puede suspenderse por inactividad. Consulta [los límites actuales](https://render.com/docs/free).

La aplicación publicada de la práctica no incluye inicio de sesión: utiliza datos ficticios y trátala como entorno académico de prueba. No compartas URLs de conexión ni credenciales.

### 5. Iniciar y configurar Jenkins

Instala una versión compatible de Java y descarga el paquete LTS `jenkins.war` desde [Jenkins](https://www.jenkins.io/download/). Comprueba la [compatibilidad de Java](https://www.jenkins.io/doc/administration/requirements/java/); en la práctica se utilizó Java 25.

Ejemplo si el archivo está en `C:\\Users\\TU_USUARIO\\ProyectosBiblioteca\\Jenkins`:

```powershell
cd "$env:USERPROFILE\ProyectosBiblioteca\Jenkins"
java -jar jenkins.war --httpListenAddress=127.0.0.1 --httpPort=8080
```

Abre [http://localhost:8080](http://localhost:8080), completa la configuración inicial e instala los complementos sugeridos. Comprueba que estén habilitados Pipeline, Git, GitHub y Email Extension.

Crea un trabajo de tipo **Pipeline** y selecciona **Pipeline script from SCM**:

- **SCM:** Git.
- **Repository URL:** `https://github.com/Diegopalma123/sistema-biblioteca.git`.
- **Branch Specifier:** `*/main`.
- **Script Path:** `Jenkinsfile`.
- **Build trigger:** `GitHub hook trigger for GITScm polling`.

La cuenta y el equipo que ejecutan Jenkins deben poder ejecutar `git`, `py` y acceder a internet. En una primera prueba se puede usar **Build Now**. Para la automatización, sigue la sección del webhook.

#### Etapas y credenciales

El `Jenkinsfile` prepara el entorno (**Build**), ejecuta pruebas (**Test**) y solicita el despliegue (**Deploy**). Si Test falla, Deploy no debe ejecutarse. El script `scripts/deploy_render.py` solicita a Render el despliegue del commit probado y consulta su estado.

En **Manage Jenkins → Credentials**, crea credenciales globales de tipo **Secret text** con estos IDs:

- `render-deploy-hook`: URL secreta de Deploy Hook del servicio web de Render.
- `render-api-key`: clave de Render con los permisos de lectura necesarios para consultar el estado del despliegue.

El script utiliza un identificador de servicio `srv-...`: si se reproduce con otro servicio, hay que ajustar `SERVICE_ID` en `scripts/deploy_render.py`. No incluyas el hook ni la clave en el código, el repositorio, las capturas o los registros compartidos.

### 6. Webhook de GitHub con Cloudflare Tunnel

El webhook se probó con Jenkins instalado en una computadora local. Instala `cloudflared` siguiendo la [documentación oficial](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) y, en otra terminal, ejecuta:

```powershell
cloudflared tunnel --protocol http2 --url http://127.0.0.1:8080
```

Copia la dirección temporal `https://...trycloudflare.com` que muestra el programa. En GitHub ve a **Settings → Webhooks → Add webhook** y configura:

- **Payload URL:** la dirección temporal seguida de `/github-webhook/`.
- **Content type:** `application/json`.
- **Evento:** `Just the push event`.
- **SSL verification:** habilitada.
- **Active:** marcado.

Revisa `Recent Deliveries` para comprobar `ping` y luego haz un cambio en `main`: Jenkins debe mostrar que la ejecución fue iniciada por GitHub push. Consulta la consola hasta que Render confirme `live` y Jenkins termine con `SUCCESS`.

Un Quick Tunnel es temporal, puede cambiar de dirección y deja accesible Jenkins desde internet mientras está activo. La computadora, Jenkins y el túnel deben estar encendidos. Mantén autenticación y acceso restringido; la demostración original no configuró un secreto en el webhook, por lo que conviene desactivarlo y cerrar el túnel al terminar. Para uso continuo configura una protección apropiada y un mecanismo estable.

### 7. Correo de notificación

En Jenkins se utilizó **Email Extension** con Gmail. Para una cuenta que lo permita, Google requiere verificación en dos pasos para crear una [contraseña de aplicación](https://support.google.com/accounts/answer/185833). Guarda el correo y la contraseña de aplicación como credencial **Username with password** en Jenkins; nunca uses ni publiques la contraseña habitual.

En **Manage Jenkins → System → Extended E-mail Notification** configura:

- **SMTP server:** `smtp.gmail.com`.
- **SMTP Port:** `587`.
- Selecciona la credencial de Gmail y activa **Use TLS**; deja SSL desmarcado para esta configuración.
- En **Jenkins Location**, configura un remitente válido.

El `Jenkinsfile` contiene la dirección del destinatario del proyecto y usa `emailext` al finalizar. Ajusta el destinatario si replicas el proyecto. En la práctica se recibió un correo de éxito; la notificación de fallo no se comprobó.

### 8. Problemas frecuentes

- **403 al subir:** revisa la cuenta de GitHub autenticada y sus permisos sobre el repositorio.
- **GitHub no activa Jenkins:** verifica el disparador, la URL del túnel, `Recent Deliveries` y que Jenkins y el túnel sigan activos.
- **No se publica en Render:** revisa las etapas del pipeline, las credenciales, el identificador del servicio y los logs sin mostrar secretos.
- **No llega el correo:** revisa el complemento, SMTP, TLS, la contraseña de aplicación y la carpeta de spam.

La aplicación y el repositorio son un proyecto académico de prueba; las instrucciones de instalación y los planes de los servicios pueden cambiar, por lo que se deben comprobar en la documentación oficial.
