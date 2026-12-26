# Informe final

Qué quedó en pie, qué falta y qué medida cambiaría la conclusión. Los números tienen su cálculo en
`fase1/AFIRMACIONES.md`, `fase2/REVISION_MATEMATICA.md`, `fase5/RESULTADOS.md` y `fase6/RESULTADOS.md`. La última
comprobación de todo el proyecto está en `AUDITORIA_FINAL.md`.

## Veredicto

El proyecto da para un artículo de **teoría con simulaciones**. Su parte más fuerte es la ley exacta de información
T(L), no la política adaptativa de un bit. Esa política gana a la rotación, pero gastar los mismos bits en unas
pocas etiquetas completas gana más y es más sencillo.

Ya hay **un sistema en uso con un límite rígido de identidad**: la atribución de anuncios de Apple, que devuelve de dos a cuatro
cifras por respuesta (`fase6/CASO_REAL.md`). El caso no da la razón a la política de un bit. Su límite es por respuesta y, si
se puede elegir qué anuncios se enseñan, basta con dar un número a cada uno y turnarlos. No se ha medido ningún sistema real, así
que el método no debe presentarse como solución práctica.

## Qué sobrevivió a la refutación

- **Todos los teoremas del PDF (A a E).** Se recalcularon por vías distintas y no apareció ningún contraejemplo
  dentro de sus hipótesis. El teorema A falla si se quita la cobertura, las columnas distintas o el ganador único.
- **Los 25 controles y los ocho JSON originales**, idénticos bit a bit.
- **La reproducción completa en una carpeta limpia.** Repite auditorías, simulaciones, figuras y artículo, y todos los
  resultados salen idénticos bit a bit salvo los tiempos medidos.
- **496, 15, 1 055 839 y 21 lotes.** Las cuatro cifras son correctas. Las cotas inferiores 496 y 1 055 839 son
  holgadas y el texto del artículo lo dice.
- **La ventaja de elegir el bit frente a la rotación**, con 400 bloques nuevos: −0,0466 [−0,0535, −0,0396].
- **La ventaja de agrupar etiquetas** y la mejora pequeña del mensaje de 16 categorías.

## Qué mejoró

- La pregunta abierta de la página 26 (m = 5, L de 6 a 19) queda **cerrada**: T = 1 + (L − 5)/15. La ley completa
  está demostrada para m ≤ 6, y para m = 7 y 8 salvo un tramo. La tabla del caso m = 5 se comprueba a mano.
- El orden relativo es óptimo entre todos los bits, no solo los equilibrados, para m de 3 a 12.
- Un caso de grado 3 ya aparece con cinco candidatos, uno menos que en el PDF.
- Escribir juntas cinco rondas sube el reparto de 24 bits de 43/9 a 46/9.

## Qué añade el caso real

- Con 11 números para 121 anuncios, turnar anuncios sueltos pierde lo mismo que el identificador completo: −0,0011 [−0,0033, 0,0011].
- Si todos los anuncios deben seguir en el aire, rotar los grupos mejora mucho a dejarlos fijos: −0,2692 [−0,2765, −0,2619].
- Son simulaciones del límite publicado. La red puede cambiar la tabla de números, pero Apple tarda días en responder y el
  número de cifras depende del volumen, algo que no se modela.

## Qué no salió

- **El criterio de la página 31 no se cumplió con sus 40 bloques**, por segunda vez: límite superior −0,0173, con un
  margen de −0,02. Su potencia era de un 26 %. La ampliación se fijó antes de ejecutar, pero la decidió alguien que
  ya conocía el primer resultado, y eso debe quedar escrito.
- Elegir la pregunta con un prior GP no es concluyente: −0,057 [−0,120, 0,009].
- Tampoco lo es con la tabla de AxisForge: −0,019 [−0,097, 0,058].
- Con un coste aditivo por bit, un solo bit por ronda no es la mejor compra a ningún precio.

## Hipótesis que faltan o pesan

1. Un **límite real de bits por lote**. El caso encontrado limita la identidad de cada respuesta, que es otro problema. Del
   límite por lote sigue dependiendo el interés práctico de elegir un bit.
2. Emplazamiento uniforme e independiente de los valores.
3. El resultado principal conoce el conjunto de valores. Se probó otra población, con el mismo signo.
4. T(L) mide información en el empate, no pérdida. En la simulación ambas ordenan igual las políticas, pero no hay
   teorema que lo garantice.
5. Las tasas exigen una brecha fija. No valen para un GP.

## Qué medida cambiaría la conclusión

| Medida | Si sale así | Entonces |
|---|---|---|
| Bits de identidad que admite por lote un registrador real | menos de log₂ m! | el problema de un bit es práctico y elegir la pregunta interesa |
| Avisos reales de una red de anuncios con una tabla que rota | los turnos no igualan al identificador completo | la demanda, el retraso o el nivel de anonimato pesan más de lo simulado |
| Errores por bit entre registrador y archivo | en torno al 15 % o más | conviene el bit corto frente a la etiqueta |
| Bits para comunicar la pregunta | nulos, por ejemplo si el registrador recalcula el plan | KG no paga calendario; aun así pierde contra etiquetas ocasionales |
| Un artículo previo con T(L), en esquemas de asociación o cuantización | existe | la parte teórica pasa a ser una aplicación |

## Novedad

La búsqueda (`fase3/PRECEDENTES.md`) no encontró la ley por tramos ni optimización bayesiana con lotes sin nombres.
Sí encontró piezas de peso: la desigualdad de Barnes, Han y Özgür contiene casi por completo el teorema C, los
conjuntos extremales son conocidos en isoperimetría y la técnica de la cota es de Delsarte. No todas las fuentes se
pudieron leer enteras; la tabla indica hasta dónde se leyó cada una. **No se reclama prioridad mundial.** El riesgo
principal es un resultado equivalente escrito en otro vocabulario.

## Qué no se ha hecho

- Ninguna medida física ni prueba con un aparato, y ningún dato de una cuenta publicitaria.
- Ninguna revisión por otra persona. La auditoría la hizo el mismo asistente que escribió el código, por vías
  separadas, y no equivale a una revisión externa.
- Nada se ha enviado ni publicado, y no se ha modificado AxisForge3D.

## Siguiente paso recomendado

Que alguien con experiencia en esquemas de asociación lea el teorema 3 y la sección 2 del artículo antes de
decidir a dónde enviarlo.
