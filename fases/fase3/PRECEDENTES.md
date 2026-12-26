# Precedentes que pueden reducir la novedad

Búsqueda dirigida, consultada el 26 de diciembre de 2026. No es exhaustiva y **no permite reclamar una primera
mundial**. La columna «Leído» dice hasta dónde llegó la lectura: **T** el enunciado en el texto original, **R**
resumen o ficha del editor o de arXiv, **B** solo un resultado de búsqueda. Lo que no pasa de R o B debe leerse
entero antes de enviar el artículo.

## Conclusión corta

1. **La cota (L−1)/(m−1) del teorema C no es nueva en lo esencial.** Es la desigualdad de Barnes, Han y Özgür
   aplicada a una permutación. Queda como propio el lema de varianza para permutaciones y la rotación que la iguala.
2. **Las celdas óptimas de la ley por tramos son objetos conocidos.** Los segmentos lexicográficos y las clases de
   subgrupos S_k aparecen en la isoperimetría del grafo de transposiciones. El funcional es otro: allí se cuentan
   aristas del borde y aquí se suma la energía de los centroides de una partición en L celdas. No encontré la fórmula
   de T(L) ni la partición óptima para todo L.
3. **El exponente 2d y los momentos que fallan** son conocidos en la recuperación de órbitas y el alineamiento
   multirreferencia. Lo propio es atar el grado a la nulidad del menú de lotes y a la decisión del ganador.
4. **La paridad y Vandermonde** son álgebra clásica. Solo es propio su uso como mensaje del registrador.
5. No encontré trabajos de optimización bayesiana ni de identificación del mejor brazo en los que se elija qué dato
   de la correspondencia guardar bajo un presupuesto de bits.

Si la ley por tramos apareciera en otra fuente, lo que cambiaría aquí es la decisión: cómo repartir un presupuesto
entre rondas (43/9 y 46/9 frente a 24/9) y cuánto se traduce en pérdida al recomendar.

## Los que más pesan

| Trabajo | Fecha | Enunciado relevante | Métrica y constantes | Efecto | Leído |
|---|---|---|---|---|---|
| Barnes, Han, Özgür. [Lower Bounds for Learning Distributions under Communication Constraints via Fisher Information](https://arxiv.org/abs/1902.02890). JMLR 21 | arXiv feb. 2019, revista 2020 | Teorema 1: con un mensaje M de k bits, Tr I_M(θ) ≤ min{Tr I_X(θ), 2ᵏ I₀}, con I₀ la mayor varianza de una proyección unitaria del score. El lema 2 escribe la traza como energía de centroides | traza de Fisher; constante explícita 2ᵏ | **Alto.** El teorema C es el mismo argumento con p(1−p) en lugar de p, lo que da L−1. Hay que citarlo en el enunciado | T |
| Ellis, Filmus, Friedgut. [Low-degree Boolean functions on Sₙ, with an application to isoperimetry](https://arxiv.org/abs/1511.08694). Forum Math. Sigma 5 | arXiv nov. 2015, revista 2017 | Conjetura 19 (Ben Efraim): los segmentos lexicográficos minimizan el borde en el grafo de transposiciones. Probada para \|A\| = (n−t)! y n grande. Teorema 21 (Diaconis y Shahshahani): \|∂A\| ≥ \|A\|(n!−\|A\|)/(n−1)!, con igualdad solo en uniones disjuntas de 1-clases | número de aristas, un solo conjunto | **Medio-alto.** Mismas familias extremas. El teorema 21 y nuestro primer tramo salen del mismo autoespacio (n−1,1) | T |
| Wang, Mazumdar, Wornell. [Compression in the Space of Permutations](https://arxiv.org/abs/1406.7435). IEEE T‑IT 61(12), 6417–6431 | arXiv jun. 2014, revista 2015 | tasa y distorsión de permutaciones | Kendall tau, Spearman footrule, Chebyshev e inversiones ℓ₁; asintótico en n | **Medio.** Misma pregunta con otras métricas. No aparece la distancia de Frobenius al cuadrado con centroides fuera de Sₙ | T, búsqueda por texto |
| Bandeira, Blum‑Smith, Kileel, Perry, Niles‑Weed, Wein. [Estimation under group actions](https://arxiv.org/abs/1712.10163). ACHA 66, 236–319 | arXiv dic. 2017, revista 2023 | el número de muestras crece como σ^(2d), con d el grado de los invariantes que separan órbitas | tasa cuando el ruido crece; constantes sin controlar | **Medio-alto.** Contiene el exponente del teorema B para un grupo. Aquí el grupo cambia con el lote y solo importa el ganador | R, y texto consultado |
| Katsevich, Bandeira. [Likelihood Maximization and Moment Matching in Low SNR Gaussian Mixture Models](https://arxiv.org/abs/2006.15202). Comm. Pure Appl. Math. 76, 788–842 | arXiv jun. 2020, revista 2023 | con señal débil, la verosimilitud de una mezcla con covarianza común se desarrolla en momentos que se ajustan uno tras otro | desarrollo cuando la señal tiende a cero | **Medio.** Es la técnica del desarrollo del teorema B. No trata lotes elegidos ni la identificación del ganador | R |
| Abbe, Bendory, Leeb, Pereira, Sharon, Singer. [Multireference Alignment Is Easier With an Aperiodic Translation Distribution](https://arxiv.org/abs/1710.02793) | oct. 2017 | cambiar la distribución de las traslaciones baja la tasa de 1/SNR³ a 1/SNR² | tasa en SNR | **Medio.** Muestra que intervenir en la transformación cambia el grado. Aquí se interviene con un mensaje observado | R |
| Garivier, Kaufmann. [Optimal Best Arm Identification with Fixed Confidence](https://proceedings.mlr.press/v49/garivier16a.html). PMLR 49, 998–1027 | 2016 | cota inferior por cambio de medida | log(1/η), constantes exactas | Herramienta usada en la cota inferior | B |

## Observaciones sin nombre y emparejamiento

| Trabajo | Qué contiene | Diferencia | Leído |
|---|---|---|---|
| Kohjima. Gaussian Processes for Shuffled Regression. NeurIPS 2025 | regresión con GP cuando se pierde la correspondencia | infiere con datos dados; no elige lotes ni mensajes | B |
| Liang, Lu, Tsakiris, Zhi. [A Field‑Theoretic View of Unlabeled Sensing](https://arxiv.org/abs/2303.01175), 2023 | sumas de potencias para recuperar x en y = ΠAx | identificación algebraica de todo el vector | R |
| Hanebeck, Baum, Willett. [Symmetrizing measurement equations…](https://publikationen.bibliothek.kit.edu/1000073072/176922976) | ecuaciones de medida invariantes a permutaciones, para seguimiento | filtro para muchos blancos; sin diseño de lotes. No pude confirmar la sede de publicación | B |
| Goel. [On Re‑Pairing Observations in a Broken Random Sample](https://projecteuclid.org/euclid.aos/1176343292). Ann. Statist., 1975 | emparejar una muestra cuyas parejas se perdieron | antecedente clásico del dato sin correspondencia | B |
| Hajek, Oh, Xu. [Minimax‑optimal Inference from Partial Rankings](https://arxiv.org/abs/1406.5638), 2014 | qué comparaciones parciales informan más | el dato es el orden de preferencia, no la posición de la lectura | R |
| Lufkin, Wu, Xu. [Sharp Information‑Theoretic Thresholds for Shuffled Linear Regression](https://arxiv.org/abs/2402.09693), 2024 | umbrales de recuperación de la permutación | recuperación, no decisión; menciona permutaciones conocidas en parte | R |

## Mensajes limitados y decisión

| Trabajo | Qué contiene | Diferencia | Leído |
|---|---|---|---|
| Hanna, Yang, Fragouli. [Solving Multi‑Arm Bandit Using a Few Bits of Communication](https://arxiv.org/abs/2111.06067). PMLR 151 | bandits con recompensas cuantizadas | se cuantiza el valor; aquí el valor llega entero y se cuantiza la identidad | R |
| [ICQ: A Quantization Scheme for Best‑Arm Identification Over Bit‑Constrained Channels](https://arxiv.org/abs/2305.00528), 2023 | identificación del mejor brazo con pocos bits por canal | mismo contraste que la fila anterior | R |
| Jin et al. [Optimal Batched Best Arm Identification](https://arxiv.org/abs/2310.14129), 2023 | mejor brazo con pocas rondas de lotes | cada recompensa llega con su nombre | R |
| Pike‑Burke, Agrawal, Szepesvári, Grünewälder. Bandits with Delayed, Aggregated Anonymous Feedback. PMLR 80, 2018 | recompensas sumadas y sin nombre | llega una suma con retraso; aquí se conserva cada lectura | B |
| Rejwan, Mansour. [Top‑k Combinatorial Bandits with Full‑Bandit Feedback](https://arxiv.org/abs/1905.12624), 2019 | diseños de subconjuntos con observación agregada | motiva el control que solo usa la suma | R |
| Frazier, Powell, Dayanik. The Knowledge‑Gradient Policy for Correlated Normal Beliefs. INFORMS J. Comput. 21(4), 599–613, 2009 | definición y propiedades de KG | aquí la integral es sobre una mezcla y se suma sobre mensajes | B |
| Fearnhead, Clifford. [On‑line inference for hidden Markov models via particle filters](https://doi.org/10.1111/1467-9868.00421). JRSS B 65(4), 887–899, 2003 | remuestreo insesgado óptimo en error cuadrático para mezclas con pesos | se usa tal cual para reducir las historias de emparejamiento | R |

## Límite por respuesta (fase 6)

| Trabajo | Qué contiene | Diferencia | Leído |
|---|---|---|---|
| Khan. [New lower bounds for the number of blocks in balanced incomplete block designs](https://arxiv.org/abs/0809.2282), 2008 | enuncia la desigualdad de Bose, b ≥ v + r − 1, para diseños resolubles | la tabla que rota es uno de esos diseños; la proposición 2 del artículo no es nueva en lo esencial | R |
| Mukherjee, Ubaru, Murugesan, Shanmugam, Tajer. [Combinatorial Multi‑armed Bandits: Arm Selection via Group Testing](https://arxiv.org/abs/2410.10679), 2024 | pruebas por grupos para elegir conjuntos de brazos | allí la observación por brazo se conserva | R |

Una búsqueda dirigida no encontró trabajos que elijan la tabla de números de SKAdNetwork con un modelo bayesiano. Es una sola
búsqueda y no prueba que no existan.

## Combinatoria y códigos

| Trabajo | Qué contiene | Diferencia | Leído |
|---|---|---|---|
| Filmus, Kindler, Lifshitz, Minzer. [Hypercontractivity on the symmetric group](https://arxiv.org/abs/2009.05503), 2020 | desigualdad de nivel 1 para funciones globales en Sₙ | útil para celdas sin estructura; las nuestras son lo contrario | R |
| Atzmon, Ellis, Kogan. [An isoperimetric inequality for conjugation‑invariant sets in the symmetric group](https://arxiv.org/abs/1409.4542), 2014 | isoperimetría para conjuntos invariantes | otra clase de conjuntos | R |
| Delsarte. An Algebraic Approach to the Association Schemes of Coding Theory. Philips Res. Rep. Suppl. 10, 1973 | cotas por programación lineal | nuestra cota superior es de este tipo, con funciones de clase | B |
| Farnoud, Schwartz, Bruck. [Rate‑Distortion for Ranking with Incomplete Information](https://arxiv.org/abs/1401.3093), y su versión en IEEE T‑IT 62(2), 703–712, 2016 | compresión de ordenaciones | métricas de ordenación | R |
| Berger, Jelinek, Wolf. Permutation codes for sources. IEEE T‑IT, 1972 | cuantización de vectores con códigos de permutación | la permutación es el código, no la fuente | B |
| [The Optimal Three‑Point Quantizer of the Standard Gaussian](https://arxiv.org/abs/2611.36858), nov. 2026 | maximiza Σ ‖centroide‖² entre celdas para una gaussiana | mismo funcional, otra fuente | B |
| Romagny. The fundamental theorem of alternating functions, nota de 2005 | todo polinomio alternante es múltiplo de Vandermonde | se usa tal cual en la p. 21 | B |

## Qué queda como aportación candidata

- La fórmula de T(L) para todo L, su construcción para todo m y el certificado que la cierra para m ≤ 6. El riesgo es que
  sea un caso conocido de cuantización en esquemas de asociación. **Es la primera consulta que haría a un especialista.**
- El teorema A, que ata el grado a la nulidad del menú, y la intervención que lo rompe con un solo lote.
- El planteamiento conjunto de lote, pregunta y presupuesto, con el resultado negativo sobre el bit por ronda.

## Lo que no se pudo comprobar

La red de este entorno bloquea api.crossref.org, PMLR, las actas de NeurIPS y los repositorios de Montpellier y KIT. Los
datos marcados con B proceden de resultados de búsqueda. Dos discrepancias quedan apuntadas: las páginas finales de
Pike‑Burke et al. figuran como 4113 o 4123 según la fuente, y el artículo de DeGroot, Feder y Goel de 1971 no se
pudo localizar, así que no se cita.
