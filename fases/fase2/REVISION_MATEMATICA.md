# Revisión hostil de la matemática

Cada resultado se volvió a deducir y se comprobó con código que no importa nada de `src/`. Se ejecuta con
`python -B fases/fase2/ejecutar.py` (unos 20 segundos) y deja un JSON por apartado en `resultados/`. Ningún
teorema del PDF cayó. Cinco afirmaciones se pudieron afinar y una pregunta abierta quedó cerrada.

## Resumen

| Resultado | ¿Sobrevive? | Qué cambia |
|---|---|---|
| A. Grado y nulidad | sí | hay un ejemplo de grado 3 con cinco candidatos, uno menos que en el PDF |
| B. Tasas | sí | 496 es válido pero holgado; la tasa necesita brecha y perfiles fijos |
| C. Cota del alfabeto | sí | la rotación es óptima en media, no en cada historia corta |
| D. Bit dirigido | sí | sobra la hipótesis de equilibrio para m de 3 a 12 |
| E. Ley por tramos | sí | **se cierra la franja abierta de m = 5** y la ley completa para m ≤ 6 |
| F. Certificados 1 055 839 y 21 | sí | el primero es holgado por un factor mayor que 3 |
| G. Presupuesto 43/9 | sí | un código conjunto entre rondas llega a 46/9 |
| H. Ley de fiabilidad | sí, como expansión | el factor 2 de la prueba sobra: hay una identidad exacta |

## A. El grado decisivo (`a_nulidad.py`)

**Hipótesis usadas.** Menú finito que cubre a todos, columnas distintas, ganador único en cada perfil y ningún
candidato repetido dentro de un lote.

**Pasos revisados.**

1. Grado ≤ b. Las identidades de Newton recuperan el multiconjunto de cada lote. Los lotes que contienen el
   máximo global son la columna del ganador, y las columnas son distintas. Correcto.
2. Imagen de polinomios. F(q)ᵢ = q(xᵢ) − q(yᵢ), con imagen de dimensión h. Se eligen ℓ = min{h, r+1} filas
   independientes. Leen a lo sumo 2ℓ puntos, así que basta interpolar con grado 2ℓ−1. Correcto: la constante
   da cero y quedan 2ℓ−1 monomios que generan un espacio de dimensión al menos ℓ.
3. Salida del núcleo. Si h > r hay r+1 direcciones independientes y el núcleo tiene dimensión r. Si h ≤ r la
   imagen restringida es toda la imagen, y el paso 1 garantiza un vector fuera del núcleo. Correcto.
4. Igualdad para polígonos. Otra vía: zⱼ son las raíces de T_m − 1 y −zⱼ las de T_m + 1, con T_m el polinomio
   de Chebyshev. Solo difieren en el término constante, de modo que por Newton las sumas de potencias coinciden
   hasta m−1 y en grado m se separan en m·2^(2−m). Comprobado con fracciones para r de 1 a 8.

**Casos degenerados.** Cada hipótesis es necesaria:

| Se quita | Contraejemplo | Grado |
|---|---|---|
| columnas distintas | lotes {0,1} y {0,1,2}; x = (3,1,0), y = (1,3,0) | infinito |
| cobertura | lote {0,1}; x = (1,0,5), y = (1,0,−5) | infinito |
| ganador único | lotes 01, 23, 02, 13; x = (1,0,0,1), y = (0,1,1,0) | infinito |

Repetir un candidato dentro de un lote equivale a otro menú: {0,0,1} y {0,1} separan en grado 1 dos perfiles que
{0,1} no separa nunca. Repetir una acción entre rondas no cambia el grado.

**Hallazgo.** El PDF muestra el grado 3 con nulidad 1 en seis candidatos. Con cinco ya ocurre: lotes {1,4},
{0,1,2}, {0,1,3}, {1,2,3}, x = (1,−2,1,1,2), y = −x. Con tres o cuatro candidatos es imposible (enumeración exacta de las
rectas del núcleo).

## B. Las tasas y el paso de 496 a 15 (`b_tasas.py`)

**Pasos revisados.** La identidad E Heₖ(δμ+Z) = (δμ)ᵏ se comprobó con álgebra exacta hasta grado 9. La serie
Σ δ^(2k)/k! ‖Mₖ(a)−Mₖ(b)‖² coincide con la integral numérica. La cota inferior de la densidad, h ≥ exp(−δ²‖b‖²/2),
usa Jensen y exige centrar cada lote. La cadena hasta la parada es la desigualdad habitual de cambio de medida.

**Dos distancias que conviene no mezclar.** D = ∫(p−q)²/φ es relativa a la normal de referencia. χ²(p‖q) divide por
q. La primera controla KL solo gracias a la cota inferior de la densidad, y de ahí sale el factor exp(x). El factor
1/2 de KL ≤ ½eˣD es correcto porque KL es simétrica en este ejemplo.

**Discrepancias de holgura, no de validez.** Con δ = 0,5 la KL verdadera es 0,0028304 y la cota usa 0,0053476:

| δ | mínimo certificado | mínimo con la KL numérica | tamaño de la prueba fija óptima (TCL) |
|---:|---:|---:|---:|
| 0,25 | 36 806 | 43 971 | 74 285 |
| 0,50 | 496 | 937 | 2 004 |
| 0,75 | 34 | 120 | 245 |
| 1,00 | 4 | 32 | 66 |

Después de añadir el trío, 15 lotes bastan (error 0,0468) y 14 no: la razón de verosimilitudes, óptima, da
0,0531 ± 0,0003 en simulación. Los tríos se leyeron como multiconjuntos.

**Régimen.** La tasa es para δ → 0 con brecha y perfiles fijos. Si la brecha se reduce a la mitad, la KL se divide
por unas 64 veces en grado 3, y la constante crece igual. Si los perfiles se separan una cantidad δˢ, la pendiente
pasa de 2 a 4 y a 6 para s = 0, 1 y 2, y no pasa de 6. El coste por lectura es otro: 496 y 15 son lotes de tres.

## C. Cota del alfabeto (`c_alfabeto.py`)

**Pasos revisados.** El lema E⟨B,P⟩² = ‖B‖²/(m−1) para B con sumas nulas se comprobó con fracciones para m de 2 a 6.
El paso por Cauchy–Schwarz es correcto. Los mensajes con probabilidad nula no aportan términos y deben omitirse,
no dividirse por cero. Condicionar por el historial solo promedia la cota, y la semilla pública es independiente de
la permutación, así que cada realización de la semilla es una regla fija. 72 canales aleatorios quedan como mucho en
0,8 de la cota.

**Diseño medio frente a una realización.** Con L = 2 y m = 4 la información acumulada tras 1, 2, 3 y 4 rondas tiene
menor autovalor 0, 0, 1/9 y 4/9. La rotación solo es isótropa al completar el ciclo.

**Expansión.** KL dividida por δ²/2·(x−y)ᵀG(x−y) vale 1,010, 1,003 y 1,0007 para δ de 0,2, 0,1 y 0,05.

**El contrato importa.** Un registrador que mira los valores alcanza traza 0,707 donde la cota para uno ciego es 0,5.
El componente de la fase 4 no le pasa valores por ningún argumento.

## D. El mejor bit para dos finalistas (`d_bit_dirigido.py`)

**Pasos revisados.** El máximo 4a²(m+1)/[3m(m−1)] es correcto entre bits equilibrados.

**Ampliación.** La energía de un bit que envía 1 en un conjunto A de k pares ordenados de posiciones es
a²‖s‖²/(k(M−k)), con M = m(m−1) y s la diferencia entre grados de salida y de entrada. Es convexa en el canal, así
que bastan reglas deterministas, y para k fijo el óptimo es una escalera. Hay tantas escaleras como el número de
Catalan. Se enumeraron todas con fracciones para m de 3 a 12, y las 62 y 4 094 reglas completas para m = 3 y 4. **El
orden relativo gana también a los bits no equilibrados.** El segundo se acerca mucho: su cociente sube de 0,926
con m = 4 a 0,997 con m = 12.

**Demostración fallida.** Intenté probarlo para todo m acotando ‖s_B‖² de los pares omitidos por el doble de su
separación total. Haría falta c²+cn−c−3n−2 ≤ 0 con n = m−1−c, y es falso desde c = 3. Queda como conjetura.

## E. Ley por tramos (`e_tramos.py`)

**El PDF deja abierta la franja m < L < m!/6.** Aquí se cierra para m = 5 y 6, y casi entera para 7 y 8.

**Cota inferior, para todo m y todo L.** Toma k con m!/k! ≤ L ≤ m!/(k−1)!. Agrupa las permutaciones por lo que hay en
las primeras m−k posiciones: son m!/k! clases de k! elementos. Divide cada clase según la posición de una referencia,
en 1 a k grupos. Pasar de j a j+1 grupos en una clase gana siempre lo mismo, porque la referencia se reparte de
forma uniforme entre k posiciones y se aplica la igualdad del teorema C dentro de la clase. El resultado es la recta
que une los puntos (m!/k!, m−k) y (m!/(k−1)!, m−k+1):

    T(L) ≥ m − k − 1/(k−1) + k!·L / ((k−1)·m!).

Con k = 2 y 3 son los tramos del PDF, y con k = m el primero. Para m = 5 y k = 4 da T = 1 + (L−5)/15.

**Cota superior.** Sea fix(g) el número de puntos fijos y

    φₖ(g) = m − k + 1 − 1/(k−1) − fix(g) + [k!/(k−1)]·1{g = id}.

Si existe una función de clase ψ, combinación de caracteres con coeficientes no negativos, con ψ ≤ φₖ en todas las
clases, entonces para cada celda C se tiene 0 ≤ Σ_{P,Q∈C} ψ(P⁻¹Q) ≤ Σ φₖ(P⁻¹Q). Como ⟨P,Q⟩ = fix(P⁻¹Q), eso equivale a
‖Σ_{P∈C} P‖²/|C| ≤ (m−k+1−1/(k−1))·|C| + k!/(k−1). Al sumar las L celdas y dividir por m! sale la misma recta. Es una
cota de tipo Delsarte.

**Certificado de la franja m = 5, k = 4.** Se comprueba a mano con ψ = (2χ₍₂,₂,₁₎ + χ₍₂,₁,₁,₁₎)/3:

| clase | id | (2) | (2,2) | (3) | (3,2) | (4) | (5) |
|---|---:|---:|---:|---:|---:|---:|---:|
| puntos fijos | 5 | 3 | 1 | 2 | 0 | 1 | 0 |
| φ₄ | 14/3 | −4/3 | 2/3 | −1/3 | 5/3 | 2/3 | 5/3 |
| χ₍₂,₂,₁₎ | 5 | −1 | 1 | −1 | −1 | 1 | 0 |
| χ₍₂,₁,₁,₁₎ | 4 | −2 | 0 | 1 | 1 | 0 | −1 |
| ψ | 14/3 | −4/3 | 2/3 | −1/3 | −1/3 | 2/3 | −1/3 |

Luego **T(L) = 1 + (L−5)/15 para 5 ≤ L ≤ 20 con cinco candidatos**.

| m | tramos con certificado racional exacto | abierto |
|---|---|---|
| 3, 4, 5, 6 | todos | nada |
| 7 | todos menos k = 5 | L de 43 a 209, con exceso ≤ 0,0556 |
| 8 | todos menos k = 5 | L de 337 a 1679, con exceso ≤ 0,0584 |
| ≥ 9 | k = 2, 3 y m, por el PDF | el resto. En programas exploratorios hasta m = 11 esta cota no ajusta en más tramos |

**Comprobaciones por otra vía.** Las 203 particiones de S₃ sin usar ninguna cota. Las 2²⁴ celdas posibles de S₄, que
dan la ley con diferencia 1e-16. Una búsqueda local para m = 5 y L de 6 a 19, que nunca supera la ley y la iguala
en L de 6 a 10. Las trazas exactas de 193 construcciones.

**Búsqueda en el tramo abierto (`i_tramo_abierto.py`).** Para m = 7 y k = 5 basta con que toda celda cumpla ‖Σ P‖²/|C| − 2,75·|C| ≤ 30.
Un recocido con 60 arranques sobre celdas de 24 a 120 elementos llega a 30 en 55 de ellos y nunca lo supera. Apunta a que la ley
también vale ahí y a que lo mejorable es la cota superior, pero no lo demuestra.

**Aviso.** Los coeficientes de ψ para k = 4 no siguen un patrón que haya sabido extender a todo m.

## F. Certificados 1 055 839 y 21 (`f_certificados.py`)

El determinante de exponenciales se rehízo con aritmética de intervalos para la malla simétrica y da
1 055 838,22377276…, así que el entero 1 055 839 es correcto. El error del orden relativo, integrando la normal
condicionada por las posiciones, vale 0,0516118647 con 20 lotes y 0,0474930286 con 21.

La KL numérica de la paridad es 8,12·10⁻⁷ y la cota usa 2,51·10⁻⁶. El mínimo real es de al menos 3 263 642 lotes, y el
teorema central del límite sitúa la prueba fija óptima cerca de 6,7 millones. El titular «un millón frente a 21» es
válido y conservador, y sigue siendo un caso construido.

## G. Presupuesto acumulable (`g_presupuesto.py`)

43/9 se confirma enumerando 333 repartos de bits. El único óptimo es 5, 5, 5, 5, 4. Las reglas aleatorias se reducen a
particiones porque revelar la semilla solo añade información.

**Códigos entre rondas.** Cinco permutaciones completas caben en ⌈log₂ 24⁵⌉ = 23 bits. Con el bit sobrante se llega a
46/9, un 7 % más, a cambio de retener cinco permutaciones en memoria hasta escribir el mensaje. Con cinco
candidatos, la ley completa permite calcular ahora el óptimo: 33/10 con 7, 7, 7 y 3 bits, frente a 3/2 con un bit por
ronda.

**Consecuencia incómoda para el titular.** Por unidad de log-mensaje, la etiqueta completa es el mejor mensaje fijo.
Si los bits solo tienen un coste aditivo, conviene guardar rondas enteras. El bit por ronda solo se justifica con un
límite rígido en cada ronda.

**Matiz.** Lo anterior vale para mensajes que son una partición de las permutaciones. Si se codifican muchas rondas
juntas, el límite pasa a ser la información mutua por ronda y se admiten mensajes aleatorios. Una búsqueda numérica
con 24 arranques encuentra uno que rinde 0,229 por bit con cuatro candidatos, frente a 0,218 de la etiqueta completa
(1/log₂ 24): un 5 % más. En ese mensaje una permutación concentra el 80 % de la probabilidad. Es un límite para bloques
muy largos y no está certificado como máximo.

## H. Indicador de fiabilidad (`h_fiabilidad.py`)

**Identidad exacta.** Con q = Pr(orden correcto | R) la diferencia de densidades es (1−q)·anónima + q·etiquetada. La
parte anónima es la proyección de la etiquetada sobre las funciones simétricas, así que el producto cruzado no se
pierde: la distancia media es (1−κ)·D_anónima + κ·D_etiquetada, con κ = E q². No hace falta el factor 2 del PDF.

**Cruces.** En el ejemplo de grado 3 con ε = δᵃ, a de 1 a 5, el orden de la distancia es min(2+a, 6) con indicador
visible y min(2+2a, 6) con indicador oculto, como se predijo. La información lateral domina desde ε ~ δ⁴ si el
indicador se ve y desde ε ~ δ² si no. La mayor diferencia observada es 6,13 frente a 6, justo en el lado lejano del
cruce.

**Mala calibración.** Si el decodificador usa q̂ en lugar de q, la información efectiva es (E q q̂)²/E q̂² ≤ κ. Un
decodificador demasiado confiado anuncia 0,973 y acierta 0,950. Con el indicador invertido anuncia 0,843 y acierta
0,491.

**No se traslada a un GP.** Con prior gaussiano la probabilidad de que la brecha sea menor que g es proporcional a g,
así que E[1/brecha²] diverge. La tasa de la clase compacta no da una tasa bayesiana para el GP.

## Hipótesis que faltan o deben escribirse en el artículo

- Ganador único dentro de la clase, además de brecha positiva.
- δ → 0 con menú, clase y brecha fijos. Las constantes no se controlan.
- La optimalidad de C y E es de información de Fisher en el empate, no de pérdida.
- El presupuesto 43/9 supone longitudes enteras fijas por ronda y ningún código entre rondas.
- El calendario de preguntas no se cobra. Cobrarlo cambia la conclusión, como mide la fase 5.
