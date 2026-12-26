# Desarrollo de las fases

Todo lo nuevo está en esta carpeta. Los archivos originales del paquete siguen intactos (`SHA256SUMS.txt`).

**Para empezar:** `INFORME.md` (conclusiones), `articulo/resumen_es.pdf` (una página) y `articulo/manuscript.pdf`
(artículo en inglés).

## Reproducir

```bash
bash fases/reproducir.sh
```

Copia el repositorio a una carpeta limpia, instala el entorno, repite todo y compara cada número con el guardado.
No modifica el repositorio. Tarda unos once minutos con cuatro núcleos. `RAPIDO=1` omite las simulaciones y tarda un minuto y medio.
`AXISFORGE=/ruta/a/axisforge3d` añade las comprobaciones que leen ese repositorio en su commit `80013bc`. Necesita
Python 3.12 y acceso a PyPI. El PDF solo se genera si hay Node con Playwright y Chromium; si no, queda el HTML.

## Contenido

| Fase | Qué pedía | Dónde está |
|---|---|---|
| 1. Reproducir sin corregir | réplica aislada y tabla de afirmaciones | `fase1/AFIRMACIONES.md`, `fase1/replica.py` |
| 2. Intentar refutar | auditoría por vías independientes | `fase2/REVISION_MATEMATICA.md`, nueve programas y `ejecutar.py` |
| 3. Buscar precedentes | enlaces, fechas, enunciados y diferencias | `fase3/PRECEDENTES.md` |
| 4. Componente | política, registrador ciego, posterior y pruebas | `fase4/README.md`, `fase4/sinetiquetas/` |
| 5. Decidir y escribir | protocolo, resultados y artículo | `fase5/PREREGISTRO.md`, `fase5/RESULTADOS.md`, `articulo/` |
| 6. Caso real (añadida) | sistema en uso con un límite de identidad, y simulación de ese límite | `fase6/CASO_REAL.md`, `fase6/PREREGISTRO.md`, `fase6/RESULTADOS.md` |
| Auditoría final (añadida) | documentos, semillas, código registrado, citas y segundo análisis | `AUDITORIA_FINAL.md`, `auditoria_final.py` |

## De dónde sale cada número del artículo

`articulo/manuscript.src.md` lleva marcas `{{...}}` en lugar de resultados y `construir.py` las rellena con los JSON.
Las constantes exactas escritas a mano se comparan con las auditorías y la construcción se detiene si no coinciden.
Las tres figuras de la página 34 del PDF y dos más salen de `figuras.py`:

| Figura | Contenido | Datos |
|---|---|---|
| 1 | espectro con referencia fija y rotatoria, y T(L) para cinco candidatos | cálculo exacto en el propio programa |
| 2 | orden de la primera señal: paridad, orden relativo y etiqueta | cálculo exacto en el propio programa |
| 3 | pérdida y coste por política, con intervalos por bloques | `fase5/resultados/ampliacion.json`, `resumen.json` |
| 4 | robustez | `fase5/resultados/*.json` |
| 5 | límite por respuesta | `fase6/resultados/resumen.json` |

La fuente de las fórmulas, STIX Two Math, se incluye con su licencia en `articulo/fuentes/`.
