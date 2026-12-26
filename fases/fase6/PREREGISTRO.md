# Fase 6: protocolo del estudio con etiquetas escasas por respuesta

Este archivo, el simulador (`anuncios.py`), sus pruebas (`prueba_anuncios.py`) y el análisis (`analisis.py`)
se guardan en un commit anterior a la primera semilla del estudio. Es un registro local en git, no un
registro externo.

## Qué se había visto antes

Para fijar tamaños y tiempos se ejecutó el motor con las semillas de usar y tirar 1234 y 4321 y con las
100–107 de las pruebas. En ellas ya se veía el orden de casi todas las políticas: los grupos fijos eran los
peores y los anuncios sueltos por turnos quedaban cerca de las etiquetas completas. **Las direcciones de
los contrastes no son, por tanto, predicciones a ciegas**. Lo que el estudio aporta es la magnitud, su
incertidumbre y las condiciones en que cambia. Con esas semillas también se corrigió el tamaño del estudio
y se añadió la condición de demanda variable, porque una demanda constante favorece los turnos.

## Pregunta

Hay m anuncios y solo K etiquetas. La etiqueta de un anuncio se fija antes de mostrarlo y cada conversión
vuelve con ella y con nada más. ¿Cuánto cuesta el límite según cómo se repartan las etiquetas?

## Modelo

- Tasas θ ~ Gamma de media 1 y coeficiente de variación `cv`; el decodificador conoce esa distribución.
- En cada ronda se reparten V conversiones esperadas (a tasa 1) entre los anuncios en el aire. El total de
  cada etiqueta es Poisson.
- Referencia: K = 11, m = K² = 121, 22 rondas, V = 550, cv = 0,3. Cada anuncio acumula 100 conversiones
  esperadas en todas las políticas que reparten por igual.
- Pérdida: 1 − θ(elegido)/max θ. Elegido: el de mayor media posterior.

| política | anuncios en el aire | etiquetas |
|---|---|---|
| fijos | todos | grupos fijos de K; se elige un miembro del mejor grupo |
| grupos_rotan | todos | un grupo nuevo por ronda, clases paralelas del plano afín de orden K |
| grupos_adaptan | todos | los K−1 mejores de un sorteo posterior van solos y el resto comparte una |
| solo_k | K, siempre los mismos | una por anuncio |
| sueltos_rotan | K por ronda, por turnos | una por anuncio |
| sueltos_adaptan | K por ronda, los mejores de un sorteo de Thompson | una por anuncio |
| cuatro_cifras | todos | una por anuncio (referencia sin límite) |

## Contrastes

La unidad es el bloque de 32 historias (8 en `escala_real`). Diferencias emparejadas por bloque, intervalo
percentil del 95 % con 20 000 remuestreos (semilla 989000) y margen práctico ±0,02, como en la fase 5.

- **Principal:** sueltos_rotan − grupos_rotan en `referencia` (100 bloques, 980000–980099). La cota de
  información dice que mostrar un anuncio por etiqueta da m/K = 11 veces más señal por conversión.
- **Secundarios**, con corrección de Holm sobre los cuatro: grupos_rotan − fijos; sueltos_adaptan −
  sueltos_rotan; sueltos_rotan − cuatro_cifras; grupos_adaptan − grupos_rotan. El tercero compara dos
  políticas que en este modelo tienen la misma ley por construcción, y sirve de control: debe salir equivalente.
- **Sensibilidad**, sin corrección y solo descriptiva: cv de 0,15, 0,6, 1 y 2; volumen a la cuarta parte;
  25 % de las conversiones con la etiqueta de la ronda anterior, modelado o ignorado; demanda distinta en
  cada ronda (cv 0,3, factor desconocido); y `escala_real` con K = 97 etiquetas (el mayor primo por debajo
  de 100), 9 409 anuncios y 12 rondas de 9 700 conversiones. En `escala_real` los grupos se decodifican con
  el mejor estimador lineal en lugar del muestreo de Gibbs, y se omite grupos_adaptan.

Semillas: 980000–989000, sin solape con las fases anteriores.

## Límites conocidos de antemano

No hay datos de ninguna cuenta publicitaria. Se simula el límite publicado, no Apple: faltan la subasta,
los niveles de anonimato que dependen del volumen, los valores de conversión y el coste de dejar de mostrar
un anuncio. La respuesta llega antes de la ronda siguiente salvo en las condiciones de retraso.

## Desviaciones

Población, semillas, políticas, contrastes, margen e intervalos no cambiaron. Después de ver los resultados se tocó una
sola cosa: `analisis.py` copiaba de la fase 5 una regla que solo daba nombre a las mejoras y llamaba «no concluyente» a
una diferencia claramente positiva. Ahora la llama «empeora en la práctica». No cambia ningún número, solo ese texto.

El control tenía un supuesto que no se cumple en `escala_real`: con 12 rondas los turnos solo enseñan 1 164 de los 9 409
anuncios, así que ahí sueltos_rotan y cuatro_cifras no tienen la misma ley.
