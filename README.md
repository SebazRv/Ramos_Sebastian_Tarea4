# S4 – Seguridad de imágenes y control operativo

**Repositorio:** `Apellido_Nombre_Tarea4`  
**Imagen evaluada:** la imagen `2.0` ya construida y publicada en GHCR en la Tarea 3. No se reconstruye para esta actividad.

## 1. Análisis de seguridad con Trivy
El workflow `security-operations.yml` descarga la imagen indicada y ejecuta Trivy sobre ella para detectar vulnerabilidades `CRITICAL`, `HIGH` y `MEDIUM` que tengan corrección disponible. La salida de Trivy es la evidencia; no se debe afirmar que no existen vulnerabilidades sin revisar el resultado real.

Registrar el resultado:
- Imagen (preferiblemente referencia por digest): **[PEGAR IMAGE_REF REAL]**
- Ejecución de Actions: **[PEGAR URL REAL]**
- Hallazgo relevante: **[PEGAR CVE/paquete/severidad o indicar que no hubo hallazgos dentro del alcance configurado]**
- Acción: **[ACTUALIZAR IMAGEN BASE/DEPENDENCIA, FIJAR VERSIÓN, O DOCUMENTAR ACEPTACIÓN Y MITIGACIÓN]**

## 2. Controles operativos
El script `scripts/operational_check.py` envía 20 solicitudes a `/salud` y 20 a `/pedidos/limite` por escenario. Considera error una respuesta HTTP distinta de 200, un JSON inválido o un valor funcional incorrecto. Calcula tasa de error y p90.

Criterios:
- `/salud`: HTTP 200 y `estado=activo`.
- `/pedidos/limite`: HTTP 200 y `limite=5`.
- Tasa de error: máximo 1%.
- Latencia p90: máximo 500 ms.

## 3. Escenarios
El script `scripts/run_scenarios.sh` utiliza la misma imagen GHCR en los tres escenarios; cambia únicamente la variable de entorno.

| Escenario | `LIMITE_PEDIDOS` | Valor esperado | Resultado funcional |
|---|---:|---:|---|
| Inicial | 5 | 5 | Correcto |
| Problemático | 20 | 5 | Debe fallar el control |
| Recuperado | 5 | 5 | Correcto |

Los resultados medidos (tasa de error y p90) se guardan en artefactos `results-*.json`. Completar esta tabla con valores reales después de ejecutar Actions; no copiar valores de ejemplo ni inventar mediciones.

| Escenario | Solicitudes | Errores | Tasa de error | p90 (ms) | Control |
|---|---:|---:|---:|---:|---|
| Inicial | 40 | [REAL] | [REAL] | [REAL] | [PASA/FALLA] |
| Problemático | 40 | [REAL] | [REAL] | [REAL] | [FALLA ESPERADA] |
| Recuperado | 40 | [REAL] | [REAL] | [REAL] | [PASA/FALLA] |

## 4. Ejecución
Configurar `IMAGE_REF` como variable de repositorio en GitHub, con la referencia publicada en Tarea 3. Se recomienda fijarla por digest, por ejemplo `ghcr.io/usuario/portal-pedidos@sha256:...`, para garantizar que los tres escenarios usan exactamente la misma imagen.

Ejecutar **Actions → Tarea 4 - Trivy y control operativo → Run workflow** e introducir la misma referencia en `image_ref`. Revisar ambos jobs y descargar el artefacto `resultados-operativos`.

El escenario problemático está diseñado para fallar porque el límite observado será 20 y el esperado es 5. El script registra ese fallo como detección esperada y continúa con el escenario recuperado. Si la configuración inicial o recuperada no cumple tasa de error o p90, el workflow debe reflejarlo como fallo real.

## 5. Recuperación sin reconstrucción
La corrección se realiza cambiando `LIMITE_PEDIDOS` de 20 a 5 al iniciar el contenedor. Se reutiliza la misma imagen por digest; no se ejecuta `docker build` ni se publica una imagen nueva.

## 6. Evidencias
- Workflow Trivy y control operativo: https://github.com/SebazRv/Ramos_Sebastian_Tarea4/actions/runs/50550598172/job/155978637266
- <img width="1179" height="685" alt="image" src="https://github.com/user-attachments/assets/a9f9ade7-b001-4a32-b323-82f655c36438" />

- Digest de imagen utilizado: ghcr.io/sebazrv/portal-pedidos@sha256:a24d37e69e30a408a6cdd0490e16cc3b99ab32a24f281e63c9f3e41a6a19d682
- Resumen Trivy y acción tomada: El análisis de la imagen publicada en GHCR identificó cinco vulnerabilidades de severidad media en la dependencia pip 25.0.1. No se detectaron vulnerabilidades altas ni críticas, y el sistema Debian no presentó vulnerabilidades en el escaneo.

Como acción de mejora, se recomienda actualizar pip a una versión corregida y realizar un nuevo escaneo de seguridad. Los resultados obtenidos corresponden al digest original analizado. 
- Tabla de métricas: <img width="619" height="759" alt="image" src="https://github.com/user-attachments/assets/4855a992-b17d-4c9b-85e6-c9abc1009fa2" />

