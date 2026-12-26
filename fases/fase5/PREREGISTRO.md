# Protocolo de la fase 5, fijado antes de ejecutar

Este archivo y todo el código que usa se guardan en un commit anterior a la primera semilla nueva. El
motor se comprobó solo con semillas ya publicadas (721000, 721017 y 721039, cuyas pérdidas reproduce
una a una) y con semillas de usar y tirar menores de 400000. Es un registro local en git, no un
prerregistro externo, y el autor del protocolo conoce los resultados anteriores de las páginas 24 y 28
del PDF.

## Población

Cuatro candidatos, 24 perfiles equiprobables (permutaciones de 1, 1/3, −1/3, −1), ruido normal de
varianza uno, señal δ = 0,5, un lote con los cuatro candidatos en cada una de 24 rondas y permutación
uniforme independiente por ronda. Todas las políticas gastan 96 lecturas. Bloques de 128 historias. Cada
bloque separa seis fuentes aleatorias: perfiles, ruido, permutaciones, preguntas públicas, fantasías y
errores del canal. Los métodos comparten las seis dentro del bloque.

## Contraste primario

KG de un bit menos rotación en pérdida simple final (T = 24), media por bloque. Las reglas de desempate
son las del piloto: la recomendación toma el primer candidato a 1e-12 del mejor y la pregunta rota con la
ronda entre las que empatan a 1e-12.

- **Literal.** 40 bloques, semillas 900000–900039. Es el plan de la página 31.
- **Ampliación.** 400 bloques, semillas 910000–910399, sin solape con los anteriores.

La página 31 pide 40 bloques, pero con el error típico observado (0,0107) y el efecto observado (−0,034)
ese tamaño solo tiene una probabilidad cercana al 26 % de cumplir el criterio. Con 400 bloques sube a un
98 %. Por eso se ejecutan los dos y se decide así:

1. El resultado literal se publica tal cual y responde al criterio de la página 31.
2. La afirmación sobre mejora práctica se decide con la ampliación.
3. Si discrepan, se dice. Como hay dos oportunidades de acertar, también se publica el intervalo del
   97,5 % de cada una.

**Margen: 0,02.** Se conserva el del PDF. Su justificación, escrita antes de confirmar: la menor diferencia
entre perfiles es 2/3, así que 0,02 equivale a evitar tres errores mínimos por cada cien historias. En el
piloto publicado la rotación baja de 0,526 a 0,469 entre las rondas 17 y 24, unos 0,008 por ronda. Luego
0,02 vale unas dos rondas y media, el 10 % de las 96 lecturas. Una ventaja menor no compensaría enviar la
pregunta elegida al registrador (4 bits por ronda frente a ninguno de la rotación).

**Decisión**, con el intervalo percentil bilateral del 95 % (20.000 remuestreos de bloques enteros,
semilla 960000):

| Intervalo de KG − rotación | Conclusión |
|---|---|
| límite superior < −0,02 | mejora práctica |
| dentro de (−0,02, 0,02) | equivalentes dentro del margen; se aplica la regla de parada de la página 31 |
| límite superior < 0, sin lo anterior | diferencia estadística que no alcanza el margen |
| resto | no concluyente |

El error de identificación se publica junto a la pérdida.

## Contrastes secundarios

En la ampliación, con prueba t sobre bloques y ajuste de Holm entre los seis:

1. pack16 − ráfaga. Predicción: negativa. Es la réplica que pide la página 28.
2. KG − ráfaga. Predicción: positiva, conviene acumular bits.
3. Etiquetas ocasionales − rotación, a igual coste medio. Predicción: negativa.
4. Presupuesto adaptativo − pack16. Predicción: negativa.
5. Codificación conjunta − pack16. Predicción: negativa (46/9 frente a 43/9 de información local).
6. Error de identificación de KG − rotación. Predicción: negativa.

## Políticas

| Nombre | Regla | Bits de mensaje | Bits de calendario |
|---|---|---|---|
| ninguna | lecturas sin nombre | 0 | 0 |
| bit_azar | partición equilibrada al azar, semilla pública | 24 | 0 |
| parejas | orden relativo, seis parejas en ciclo | 24 | 0 |
| rotacion | ¿está la referencia t mod 4 en la primera mitad? | 24 | 0 |
| KG | una de diez preguntas binarias por valor de información, 64 fantasías | 24 | 4 por ronda |
| rafaga | correspondencia completa en 1, 6, 11 y 16; rotación en 21–24 | 24 | 0 |
| pack16 | igual, con un mensaje de 16 categorías en la ronda 24 | 24 | 0 |
| ocasional | correspondencia completa en una de cada cinco rondas, fase al azar | 24 de media | 0 |
| presupuesto | mayor valor de información por bit entre 21 preguntas de 1 a 5 bits, hasta agotar 24 | ≤ 24 | 5 por ronda |
| conjunta | cinco rondas completas escritas como un número (23 bits) y un bit | 24 | 0, pero guarda cinco permutaciones hasta el final |
| completas | correspondencia en todas las rondas | 120 | 0 |

El calendario se contabiliza aparte y nunca se suma a los mensajes.

## Análisis exploratorio, sin criterio de decisión

- **Robustez**, 40 bloques por condición: δ de 0,25, 1 y 2 (semillas 920000, 921000 y 922000 en adelante);
  5 % y 15 % de bits invertidos de forma independiente, con descodificador que conoce la tasa y con otro
  que la ignora (923000, las mismas historias en los cuatro casos); multiconjunto desconocido con tres
  formas, una con dos mejores empatados, y tres escalas (924000).
- **Etiquetas baratas**: presupuesto de 96 unidades de lectura y precio por bit entre 0 y 16. Cada política
  para cuando no puede pagar otra ronda. KG aparece con y sin el calendario.
- **Transferencia**: prior GP Matérn 5/2 (escala 0,5, amplitud 1, ruido 1) en 12 puntos, menú de seis lotes
  de cuatro y 12 rondas. Las políticas son seis: sin mensaje, lote al azar con rotación, lote por KG con
  rotación, lote y pregunta por KG, etiquetas ocasionales y etiquetas siempre. Se usan 40 bloques de 8
  historias (930000 en adelante) y ocho funciones de prueba estandarizadas con 40 repeticiones cada una
  (940000). Posterior con 32 partículas y 32 fantasías. El error de esa aproximación se mide aparte.
- **AxisForge**: tabla de la fase V, experimento B, pinza de 80 mm. Son resultados del simulador exacto del
  planificador, sin ensayos físicos. Cuatro planificadores (default, heuristic:antipodal, box, learned) y
  puntuación −ln(candidatos examinados hasta el primer agarre viable), centrada por lote. La familia es la
  primera palabra del nombre del producto. Se reservan 20 familias al azar (950000) para fijar ruido y
  escala previa y se evalúan otras 60 en diez grupos disjuntos de seis. La unidad es el grupo de familias.
  Un segundo proceso guarda la tabla con nombres. Antes de escribir esto solo se miró el número de familias
  y objetos, aunque los promedios globales de esos planificadores están publicados en AxisForge.

## Qué cambiaría la conclusión

Una ventaja de KG con límite superior por debajo de −0,02 en la ampliación. Si no aparece, la rotación queda
como solución de referencia y la ley de información como aportación central. Si las etiquetas ocasionales
igualan o superan a KG con los mismos bits, el artículo debe decir que el bit por ronda solo tiene sentido
con un límite rígido por ronda.

## Desviaciones

Toda modificación posterior al commit de este archivo se anota aquí con su motivo.

Ninguna en población, semillas, políticas, contrastes, margen ni análisis.

Añadido después de ver los resultados, y por tanto exploratorio: las comparaciones entre políticas que quedaron
cerca (conjunta con presupuesto, ocasional con pack16) y ocasional con KG. Están en
`../articulo/figuras/datos.json`, clave `exploratory`, y el artículo las señala como no previstas.
