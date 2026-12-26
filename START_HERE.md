# Encargo para Claude Code

Actúa como investigador en optimización bayesiana, diseño estadístico y aprendizaje secuencial. El objetivo es determinar si el proyecto merece convertirse en un artículo reproducible de Eduardo Pérez González. Trabaja sobre una copia separada y conserva intactos los resultados de partida. Estudia el PDF completo. Si no puedes leer el binario, usa una extracción local de texto y renderiza las páginas con fórmulas. Lee también README.md y PROTOCOLO.md.

## Prioridad científica

La primera pregunta es qué puede conservar un optimizador sobre identidades si cada ronda permite un número limitado de mensajes. Distingue los regímenes de un bit obligatorio por ronda y de presupuesto acumulable. La segunda pregunta es qué lotes hacen distinguibles a ganadores distintos cuando no quedan posiciones ni mensajes. No mezcles ambos modelos en un mismo teorema.

El hilo principal está en las páginas 17–28. La ley de información por tramos, su igualdad para todos los alfabetos cuando hay cuatro candidatos y la ventaja local de acumular mensajes son los resultados que más conviene intentar refutar. El ejemplo de un millón de lotes frente a 21 es un caso extremo construido. No lo extrapoles a la práctica. La ley de nulidad de las páginas 6–10 merece una investigación independiente si entorpece la historia principal.

## Fase 1. Reproducir sin corregir a posteriori

1. Crea un entorno aislado con la versión de Python y los paquetes del README. Ejecuta las 25 pruebas y las dos modalidades de verificación si están disponibles los dos archivos de AxisForge. Registra comandos, plataforma, dependencias, semillas, tiempo y primer fallo.
2. Congela los ocho JSON de referencia en modo de solo lectura para tus experimentos. Guarda cada réplica en un directorio nuevo. No reajustes las semillas para obtener los mismos intervalos.
3. Entrega una tabla de afirmaciones con hipótesis, demostración, archivos de apoyo y clasificación como cálculo exacto, ejemplo, piloto, predicción o pregunta abierta.

## Fase 2. Atacar los resultados teóricos

- Demuestra desde cero las cotas del primer grado decisivo por nulidad. Revisa cobertura, columnas duplicadas, ganadores empatados, brecha que se reduce, perfiles variables con el ruido, precios por lectura y consultas que se pueden repetir. Comprueba el ejemplo de 496 y 15 leyendo cada trío como multiconjunto.
- Audita las expansiones de mezclas, la cota inferior de la densidad, el factor de simetrización y el cambio de medida hasta una parada adaptativa. Separa normas cuadráticas relativas a una normal y divergencias KL entre perfiles.
- Comprueba que el registrador solo lee la permutación. Deriva la información de Fisher condicionando por la pregunta pública. Las semillas públicas son independientes y se conocen en ambos extremos. Explica la diferencia entre información del diseño medio y el autovalor de una realización.
- Verifica la traza óptima mediante una formulación diferente de la de budget.py. Revisa la reducción de reglas aleatorias a particiones, los costes intraclase y la igualdad para sextetos. Construye un solucionador por partición de conjuntos para m pequeño. Mantén abierta la franja de 6 a 19 mensajes para cinco candidatos mientras falte una cota que coincida con una construcción.
- Deriva independientemente el certificado de paridad y el bit de orden. Para cuatro candidatos y malla simétrica usa el determinante de exponenciales y una cota con intervalos. Para el segundo caso integra la normal condicionada por las posiciones. No invoques las funciones de referencia desde tu implementación de comprobación.
- Investiga la ley del indicador de fiabilidad de la página 29 con señal visible, oculta y mal calibrada. Evita trasladar la tasa de la clase compacta a un GP sin hipótesis de brecha.

## Fase 3. Buscar precedentes que puedan invalidar la novedad

Sigue las referencias enlazadas de las páginas 3, 25 y 30 y las obras que las citan. Busca en inglés shuffled Gaussian experiments, permutation quantization under squared Frobenius distortion, Birkhoff polytope clustering, orbit recovery with side information, Fisher information under communication constraints, unlabeled measurements, symmetric measurement equations, partial rankings y fixed-confidence best arm identification. Registra URL, fecha, enunciado, métrica y dependencia de constantes. Si la ley por tramos ya existe, identifica qué cambia al optimizar una decisión bajo presupuesto. No declares una primera mundial.

## Fase 4. Implementación en una carpeta nueva

Expón un componente de investigación separado de AxisForgeBO. Acepta una matriz de candidatos y un menú de lotes. La política elige el lote, la consulta del registrador y su número de bits antes de observar. El registrador no recibe valores. El simulador conserva la verdad en una estructura inaccesible a la política. Separa los métodos de actualización anónima, actualización con mensaje y control etiquetado. Emplea StationaryKernel y ExactGP para verificar casos completamente etiquetados. No reutilices una adquisición analítica gaussiana como si un posterior mezclado siguiera siendo normal.

Implementa la suma exacta de asignaciones para lotes pequeños, un control con partículas para historias más largas y un cálculo del valor de información por coste. Comprueba probabilidades normalizadas, invariancia al renombrar, signo del bit, gasto acumulado por trayectoria, posterior de un paso por fuerza bruta y cumplimiento de la política cuando faltan mensajes. Valida en un caso con multiconjunto de medias desconocido. Reproduce el piloto gaussiano con la primera decisión igualada.

## Fase 5. Réplica y artículo

Usa semillas que no aparezcan en los JSON. Fija por adelantado la población, la variable primaria, el margen de decisión y los contrastes. Incorpora las políticas de 16 categorías, las etiquetas ocasionales y la rotación desde el principio. Almacena el coste de sincronizar el calendario aparte del coste de los mensajes. Publica también una curva donde las etiquetas completas sean baratas. Si la motivación del presupuesto carece de respaldo técnico, describe el artículo como teoría con simulaciones.

Redacta en inglés un manuscrito autocontenido, con bibliografía verificada, tabla de notación, pruebas, figuras reproducibles, resultados nulos, limitaciones, instrucciones para revisores y un resumen de una página en español. Usa expresiones comprensibles en el abstract y no prometas aceptación. Conserva la distinción entre el contraste inicial y el análisis exploratorio posterior. Informa de todo resultado anterior que reduzca la novedad, aunque cambie la conclusión.

## Criterios de entrega

- El trabajo se reproduce en una carpeta limpia con un solo comando y los ficheros de origen identificados.
- Cada cifra del resumen y cada figura tiene un cálculo verificable. Las inconsistencias bloquean únicamente la afirmación afectada.
- El informe explica qué resultado sobrevivió al intento de refutación, qué hipótesis faltan y qué medición cambiaría la conclusión.
- La entrega termina con los archivos locales. No modifiques otros repositorios, publiques un artículo ni envíes material a terceros.
