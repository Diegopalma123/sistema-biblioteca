import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


SERVICE_ID = "srv-dchjohjl550s73do2vug"
HOOK_URL = os.environ.get("RENDER_DEPLOY_HOOK")
API_KEY = os.environ.get("RENDER_API_KEY")
COMMIT = os.environ.get("GIT_COMMIT")


def solicitar_json(request):
    with urlopen(request, timeout=30) as respuesta:
        return respuesta.status, json.load(respuesta)


def main():
    if not HOOK_URL or not API_KEY or not COMMIT:
        print("Faltan las credenciales o el identificador del commit.")
        return 1

    # El hook ya contiene parámetros; agregamos el commit comprobado.
    separador = "&" if "?" in HOOK_URL else "?"
    url_despliegue = HOOK_URL + separador + urlencode({"ref": COMMIT})

    try:
        solicitud = Request(url_despliegue, method="POST")
        estado_http, datos = solicitar_json(solicitud)

        # Una respuesta 202 puede quedar en cola sin devolver un ID.
        if estado_http != 200:
            print(
                "Render aceptó la solicitud, pero no devolvió un "
                "despliegue identificable. Revisa el panel de Render."
            )
            return 1

        deploy_id = datos.get("deploy", {}).get("id")

        if not deploy_id:
            print("Render no devolvió el ID del despliegue.")
            return 1

        print(f"Render inició el despliegue {deploy_id}.")
        print(f"Commit solicitado: {COMMIT}")

        url_estado = (
            f"https://api.render.com/v1/services/"
            f"{SERVICE_ID}/deploys/{deploy_id}"
        )

        # Esperamos hasta 15 minutos a que termine el despliegue.
        limite = time.monotonic() + 15 * 60

        while time.monotonic() < limite:
            consulta = Request(
                url_estado,
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Accept": "application/json",
                },
            )

            _, despliegue = solicitar_json(consulta)
            estado = despliegue.get("status", "")
            print(f"Estado en Render: {estado}")

            if estado == "live":
                print("Despliegue completado correctamente.")
                return 0

            if estado in {
                "build_failed",
                "update_failed",
                "pre_deploy_failed",
                "canceled",
                "deactivated",
            }:
                print("Render informó que el despliegue no se completó.")
                return 1

            time.sleep(15)

        print("Se agotó el tiempo de espera. Revisa Render.")
        return 1

    except HTTPError as error:
        # No mostramos la URL ni la respuesta, porque podrían contener secretos.
        print(f"Render respondió con un error HTTP: {error.code}")
        return 1
    except (URLError, TimeoutError, OSError):
        print("No fue posible comunicarse con Render.")
        return 1
    except (ValueError, KeyError):
        print("Render devolvió una respuesta inesperada.")
        return 1


if __name__ == "__main__":
    sys.exit(main())