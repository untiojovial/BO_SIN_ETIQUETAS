# Tabla de afirmaciones

Clases: **CE** cálculo exacto (demostración o aritmética exacta), **EJ** ejemplo construido, **PI** piloto o
simulación, **PR** predicción, **AB** pregunta abierta. La última columna recoge lo que quedó tras la auditoría
independiente de la fase 2 (`../fase2/REVISION_MATEMATICA.md`) y la réplica de la fase 5.

La réplica (`replicas/20261226T141725Z/informe.json`) regeneró los ocho JSON con todas sus hojas iguales bit a
bit, pasó las 25 pruebas y las dos modalidades de verificación. No hubo primer fallo. Se usó Python 3.12.3 en
lugar de 3.12.16, con las mismas versiones de NumPy, SciPy y mpmath.

## Lotes sin mensajes

| # | Afirmación (página) | Hipótesis | Demostración | Apoyo | Clase | Tras la auditoría |
|---|---|---|---|---|---|---|
| 1 | Dos parejas con un candidato común identifican al mejor de tres; dos sumas pierden (1−1/√3)/√π (5) | tres normales independientes, sin ruido | p. 5, proyección | `src/two_rounds.py`, `two.json` | CE + PI | Se sostiene. El Monte Carlo es solo control |
| 2 | Teorema A: d★ ≤ min{b, 2r+1} (6) | menú que cubre, columnas distintas, ganador único, sin repetir candidato en un lote | p. 6 | `design.py`; `a_nulidad.py` | CE | Se sostiene. Falla sin cobertura, con columnas iguales o con ganadores empatados: hay contraejemplo de cada caso |
| 3 | La cota 2r+1 se alcanza para todo r (7) | polígono de 2r+1 vértices | p. 7 | `design.json` hasta r = 5; `a_nulidad.py` hasta r = 8 por otra vía | CE | Se sostiene |
| 4 | El caso de grado 3 más pequeño mostrado tiene seis candidatos (7, 12) | nulidad 1 | construcción | `design.json` | EJ | **Mejorable**: ya ocurre con cinco, y es imposible con tres o cuatro |
| 5 | Teorema B: T★ de orden δ^(−2d) log(1/η) (9, 10) | clase compacta fija, brecha fija, menú fijo, δ → 0 | p. 9 y 10 | `design.json`; `b_tasas.py` | CE, constantes sin controlar | Se sostiene. La tasa cambia si la brecha o los perfiles dependen de δ |
| 6 | Un trío nuevo baja el mínimo de ≥ 496 a ≤ 15 lotes (11) | diez candidatos, dos perfiles conocidos, δ = 0,5, error 5 % | p. 11 | `design.json`; `b_tasas.py` | CE sobre un EJ | Se sostiene. 496 es holgado: con la KL numérica la cota sube a 937 y la prueba óptima fija necesita unos 2000 |
| 7 | 1868 menús admisibles de cuatro candidatos, ninguno viola la cota (12) | perfiles ternarios | enumeración | `design.json` | CE | Se sostiene. Otros 8119 ataques aleatorios tampoco la violan |

## Optimización con parejas anónimas

| # | Afirmación (página) | Hipótesis | Demostración | Apoyo | Clase | Tras la auditoría |
|---|---|---|---|---|---|---|
| 8 | El posterior es una mezcla de gaussianas con covarianza común (13) | prior GP, ruido normal, parejas | p. 13 | `gaussian.py`; `../fase4/pruebas.py` | CE | Se sostiene, también con lotes de cuatro y mensajes |
| 9 | La primera decisión coincide para pareja y suma (14) | media común y varianzas iguales | p. 14 | `pilot.json` | CE | Se sostiene |
| 10 | KG con pareja pierde 0,129 frente a 0,155 de la suma en seis rondas (15) | prior correcto, 384 historias | — | `pilot.json` | PI, intervalo que incluye cero | Reproducido. Los empates del incumbente se deciden por redondeo: ver la nota 1 |
| 11 | La ventaja crece si las funciones son más irregulares de lo supuesto (15) | mismas innovaciones | — | `pilot.json` | PI | Reproducido, sin réplica nueva |
| 12 | Tres particiones recuperan el mejor de ocho métodos; repetir la misma da 25 % (16) | puntuaciones que se repiten exactamente | enumeración | `replay.json` | CE sobre un EJ | Se sostiene. No dice nada sobre agarres físicos |

## Qué guarda el registrador

| # | Afirmación (página) | Hipótesis | Demostración | Apoyo | Clase | Tras la auditoría |
|---|---|---|---|---|---|---|
| 13 | Teorema C: traza de G ≤ (L−1)/(m−1) (18) | el registrador solo lee la permutación, uniforme | p. 18 | `metadata.json`; `c_alfabeto.py` | CE | Se sostiene, incluso con mensajes de probabilidad nula. Falla si el registrador ve los valores |
| 14 | La rotación alcanza el máximo de λ para 2 ≤ L ≤ m (19) | ciclos completos o media del diseño | p. 19 | igual | CE | Se sostiene. En una realización el menor autovalor es cero hasta la ronda m−1 |
| 15 | Teorema D: el orden relativo es el mejor bit equilibrado para un intercambio (20) | bit equilibrado, primer orden en δ | p. 20 | `metadata.json`; `d_bit_dirigido.py` | CE | Se sostiene y **se amplía**: para m de 3 a 12 también gana a los bits no equilibrados. Para m general es AB |
| 16 | La paridad necesita ≥ 1 055 839 lotes (21, 22) | dos perfiles conocidos, m = 4, δ = 0,5, error 5 % | p. 21 y 22 | `metadata.json`; `f_certificados.py` | CE sobre un EJ extremo | Se sostiene. Es holgado: la KL numérica da 3 263 642 |
| 17 | El orden relativo basta con 21 lotes (22) | los mismos | p. 22 | igual | CE sobre un EJ | Se sostiene. Con 20, la razón de verosimilitudes da 0,0516 ± 0,0003 en simulación, así que 21 parece ajustado |
| 18 | Teorema E: T(L) exacta en tres tramos y para todo L si m = 4 (25, 26) | media con renombrado público | p. 25 y 26 | `budget.json`; `e_tramos.py` | CE | Se sostiene por una vía distinta |
| 19 | Para m = 5 quedan abiertos los L de 6 a 19 (26) | — | — | — | AB | **Cerrada**: T = 1 + (L−5)/15 para 5 ≤ L ≤ 20. La ley completa queda demostrada para m ≤ 6 |
| 20 | 24 bits en 24 rondas valen 43/9 (27) | longitud entera por ronda, sin código entre rondas | p. 27 | `budget.json`; `g_presupuesto.py` | CE | Se sostiene. Escribir juntas cinco rondas sube a 46/9 |

## Política del registrador

| # | Afirmación (página) | Hipótesis | Demostración | Apoyo | Clase | Tras la auditoría |
|---|---|---|---|---|---|---|
| 21 | KG 0,428 frente a rotación 0,469, intervalo [−0,109, 0,029] (24) | 24 perfiles, 512 historias | — | `bit_bo.json` | PI | Reproducido |
| 22 | KG menos rotación: −0,0344 [−0,0553, −0,0142]; no cumple el margen (28) | 40 bloques | — | `blocks.json` | PI | Reproducido. Con semillas nuevas, 40 bloques dan −0,0413 [−0,0660, −0,0173] y **tampoco cumplen**. 400 bloques dan −0,0466 [−0,0535, −0,0396] y sí |
| 23 | Agrupar etiquetas gana a KG: 0,345 frente a 0,433 (28) | igual | — | `blocks.json` | PI, secundario | Confirmado con contraste previo: KG − ráfaga = +0,0718 [0,0656, 0,0781] |
| 24 | El mensaje de 16 categorías mejora 0,0096 [−0,0208, 0,0016] (28) | igual | — | `blocks.json` | PI añadido después | Confirmado con contraste previo: −0,0130 [−0,0169, −0,0090]. Es real y menor que el margen de 0,02 |
| 25 | Ley con indicador de fiabilidad: T★ de orden log(1/η)/(δ^(2d)+κδ²) (29) | clase compacta, brecha fija, indicador bien calibrado | esbozo en p. 29 | `h_fiabilidad.py` | PR → CE en las expansiones | La distancia χ² es exactamente (1−κ)·anónima + κ·etiquetada. Los cruces predichos se observan. No se traslada a un GP sin brecha |
| 26 | Ningún trabajo previo contiene la ley por tramos (3, 25, 30) | — | — | `../fase3/PRECEDENTES.md` | AB | Hay piezas conocidas de peso. No se reclama prioridad |

**Nota 1.** Tras la primera pareja, los dos candidatos quedan con la misma media posterior salvo redondeo y
`src/gaussian.py::choose` elige incumbente con `argmax`. Al recalcular las historias de una en una en vez de
384 a la vez, 14 cambian de incumbente y 3 de acción. La pérdida media pasa de 0,12916 a 0,12926. No altera
ninguna conclusión, pero las acciones individuales del JSON dependen de cómo se vectoriza el cálculo.

## Afirmaciones nuevas de estas fases

| # | Afirmación | Hipótesis | Demostración | Apoyo | Clase |
|---|---|---|---|---|---|
| 27 | T(L) exacta para todo L si m ≤ 6, y salvo el tramo k = 5 si m = 7 u 8 | renombrado público, traza local | certificados racionales, `../articulo/manuscript.md` §4.2 | `e_tramos.py` | CE |
| 28 | Para m = 4 la etiqueta completa da más información local por unidad de coste que cualquier mensaje de la tabla, a cualquier precio por bit | coste aditivo | §4.3 | `g_presupuesto.py` | CE |
| 29 | A igual número de bits, etiquetas ocasionales ganan a KG por 0,086 [0,079, 0,092] | cuatro candidatos, 24 perfiles, δ = 0,5 | — | `../fase5/resultados/ampliacion.json` | PI, exploratorio |
| 30 | Con un 15 % de bits erróneos esa ventaja sobre la rotación desaparece | igual | — | `error_15_*.json` | PI, exploratorio |
| 31 | La cota de tipo Delsarte no basta en más tramos para m de 9 a 11 | — | programas lineales sin certificar | — | AB |
| 32 | Existe un sistema en uso con un límite rígido de identidad por respuesta | documentación de Apple, leída el 26 de diciembre de 2026 | — | `../fase6/CASO_REAL.md` | hecho documentado, no medido |
| 33 | Una etiqueta de K valores por respuesta da traza K − 1 y exige (m−1)/(K−1) rondas para ver todas las diferencias | tabla pública fijada antes | artículo §7.2 | `../fase6/teoria.py` | CE, diseño resoluble clásico |
| 34 | Con conteos de Poisson, un candidato por etiqueta alcanza la información máxima N(1−1/K) | tasas iguales, factor común desconocido | artículo §7.2 | `../fase6/teoria.py` | CE |
| 35 | Turnar anuncios sueltos equivale al identificador completo: −0,0011 [−0,0033, 0,0011] | 121 anuncios, 11 etiquetas, demanda constante | — | `../fase6/resultados/referencia.json` | PI, contraste previo |
| 36 | La ley se cumple también para m = 7 y k = 5 | — | búsqueda sin contraejemplo | `i_tramo_abierto.py` | AB |
