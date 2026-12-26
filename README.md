# El valor de un bit en optimización bayesiana

**Para Claude Code**, abre [START_HERE.md](START_HERE.md) desde esta carpeta. El [documento de 34 páginas](BO_sin_etiquetas.pdf) presenta el problema, las demostraciones, el caso extremo y una segunda revisión que modifica la recomendación de diseño. Lee primero las páginas 17–28 si tu prioridad es el nuevo resultado sobre mensajes y almacenamiento.

## Qué se entrega

- Un filtro gaussiano exacto para parejas anónimas en historias cortas y una política de gradiente de conocimiento aproximada por simulación.
- Un diseño de experimentos para elegir combinaciones de candidatos que permitan distinguir ganadores sin observar las identidades.
- Un segundo modelo donde el registrador conserva las posiciones de las lecturas y puede emitir un mensaje sobre la asignación. Incluye una política bayesiana que elige la pregunta, una solución local para alfabetos pequeños y una construcción por tramos.
- Dos comprobaciones del ejemplo de cuatro candidatos. Una usa cotas racionales. Otra usa un determinante de Vandermonde y la función generadora de una variable discreta.
- Un piloto, una ampliación con 5.120 problemas sintéticos y una reagrupación de resultados históricos. No se hicieron ensayos físicos ni se publicó ningún trabajo.

## Ejecución local

Las dependencias están fijadas a las versiones del entorno de desarrollo, con Python 3.12.16. Se puede ejecutar sin consultar un remoto una vez disponibles las dependencias.

En Linux o macOS

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B src/checks.py
python -B src/verify.py
```

En PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
.\.venv\Scripts\python.exe -B src/checks.py
.\.venv\Scripts\python.exe -B src/verify.py
```

La primera orden de prueba debe terminar con 25 pruebas superadas. La verificación recalcula en memoria los ocho JSON y compara todos sus campos, incluidas las acciones y pérdidas individuales donde proceda. No uses la opción de optimización de Python que desactiva las aserciones. La verificación autónoma usa el kernel independiente de Matérn 5/2 y los ocho agregados almacenados. Una diferencia de plataforma puede alterar un desempate. Si sucede, investiga el primer campo que cambie sin sobrescribir las referencias.

## Verificación con las fuentes de AxisForge

La copia de referencia solo necesita los dos archivos indicados a continuación en sus rutas originales. Usa un directorio de confianza. La orden importa el módulo de Python de esa copia, tras comprobar su contenido. Si ya cuentas con la revisión indicada, pasa la ruta de su raíz directamente.

```bash
git clone --filter=blob:none --no-checkout https://github.com/untiojovial/AXISFORGE3D.git ../axis-reference
git -C ../axis-reference checkout --detach 80013bcb260dbbb6e6b620f115a441e8cc020015
python -B src/verify.py ../axis-reference
```

- [axisforge_bo/models.py](https://github.com/untiojovial/AXISFORGE3D/blob/80013bcb260dbbb6e6b620f115a441e8cc020015/axisforge_bo/models.py) proporciona StationaryKernel y ExactGP. Se valida el SHA-256 del archivo normalizado y se contrastan ocho distribuciones posteriores con ajustes gaussianos independientes.
- [research/phase4/transfer/pilot10/summary.csv](https://github.com/untiojovial/AXISFORGE3D/blob/80013bcb260dbbb6e6b620f115a441e8cc020015/research/phase4/transfer/pilot10/summary.csv) aporta los 48 registros de desarrollo. Se valida el identificador de objeto Git y se vuelven a calcular las ocho medias. Los dos archivos de origen permanecen en el repositorio de su autor.

## Mapa de resultados

| Archivo | Qué revisar |
|---|---|
| results/design.json | Nulidad, grados, polígonos, cota de 496 y 15, cuadratura y barrido de menús. |
| results/two.json | Ejemplo gaussiano de dos rondas y 120.000 ternas simuladas. |
| results/pilot.json | 384 historias por escenario con seis rondas, trazas de las cuatro políticas y contrastes pareados. |
| results/replay.json | Ocho medias de la fase IV y comparación de particiones sin ruido sobre 40.320 asignaciones. |
| results/metadata.json | Información de la referencia rotatoria, orientaciones, paridad y certificados de los errores para n de 20 y 21. |
| results/bit_bo.json | 512 trayectorias de desarrollo, acción elegida, curva de pérdida y acierto. |
| results/budget.json | Verificación de trazas por fracciones, matriz del mensaje de 16 símbolos, programación dinámica y cálculo alternativo de las dos cotas. |
| results/blocks.json | Resultados en 40 bloques con semillas nuevas, indicadores de éxito y diferencias pareadas. La comparación posterior se separa en pack16_minus_burst. |

Los ficheros JSON usan punto decimal. Los índices Python comienzan en cero. Las posiciones y rondas narradas en el PDF comienzan en uno salvo indicación expresa. En bit_bo.py las acciones 0 a 3 preguntan por la posición de cada candidato en la primera mitad. Las acciones 4 a 9 siguen el orden lexicográfico de las seis parejas y preguntan por el orden de sus dos nombres, nunca por cuál obtuvo la mejor lectura. El índice 10 es el control de paridad.

## Límites importantes

La asignación a posiciones debe ser exógena, uniforme e independiente por ronda en el modelo de mensajes. Un registro que ordena por magnitud no conserva esas posiciones. Las lecturas anónimas originales y el canal con mensajes son modelos distintos. La información local en un empate no asegura menor pérdida a señal finita. El prior de 24 perfiles conoce de antemano el conjunto de medias. La referencia de 16 categorías se añadió después del contraste de presupuesto. Consulta [PROTOCOLO.md](PROTOCOLO.md). Las pruebas de desarrollo y la reproducción local no sustituyen una auditoría matemática independiente ni acreditan la prioridad científica.
