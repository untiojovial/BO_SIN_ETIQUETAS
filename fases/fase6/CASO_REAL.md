# Un sistema en uso que limita la identidad: la atribución de anuncios de Apple

Páginas de Apple leídas enteras el 26 de diciembre de 2026. Esto responde a la hipótesis 1 de `../INFORME.md`, que decía
que no se conocía ningún caso.

## El límite

Una red publicitaria enseña muchos anuncios y quiere saber cuál consigue más instalaciones. En iOS la
respuesta no vuelve con el nombre del anuncio. Vuelve en un aviso (*postback*) con un número corto que la red
eligió antes de enseñarlo:

| Versión | Qué identifica al anuncio | Texto de Apple | Valores |
|---|---|---|--:|
| SKAdNetwork 1 a 3 | identificador de campaña | «must be an integer `>=1` and `<=100`» [1] | 100 |
| SKAdNetwork 4 y AdAttributionKit | identificador jerárquico de hasta cuatro cifras | «you may receive two, three, or all four digits» según el nivel de anonimato [2] | 100, 1 000 o 10 000 |

En los niveles de anonimato 0 y 1 llegan solo dos cifras. En los niveles 2 y 3 el sistema decide si llegan dos, tres o
cuatro. El segundo y el tercer aviso llevan siempre dos cifras [3]. AdAttributionKit, el marco más reciente, repite
las mismas reglas [4]. El límite por respuesta es, por tanto, de log₂ 100 ≈ 6,64 bits en el peor caso, y lo impone el sistema
operativo: la red no puede ampliarlo.

## Por qué es el mismo problema

| En el modelo | En el sistema de Apple |
|---|---|
| candidatos | anuncios, públicos y ubicaciones que la red compara |
| la respuesta llega entera | hay un aviso por instalación atribuida, con su valor de conversión si el nivel lo permite |
| la identidad no cabe | más de 100 anuncios comparten 100 números |
| el registrador no ve los valores | el número se fija al enseñar el anuncio, antes de que nadie instale |
| pregunta de la ronda | tabla que dice qué anuncios llevan cada número; la red la elige y puede cambiarla |

## En qué se diferencia

1. **El límite es por respuesta, no por lote.** El teorema 3 trata un mensaje por lote y no se aplica tal cual. Para este
   caso hace falta el resultado de `teoria.py` y la sección 7 del artículo.
2. **La respuesta tarda.** El primer aviso sale entre 24 y 48 horas después de cerrarse una ventana de dos días [3], y el
   usuario puede tardar 30 días en instalar [5]. Si la tabla cambia, los avisos tardíos se confunden con los nuevos.
3. **El nivel de anonimato depende del volumen y del propio número.** Repartir los anuncios entre más números puede
   bajar el nivel y dejar menos cifras. No está modelado.
4. **La red suele poder decidir qué se enseña.** Entonces hay una salida más sencilla que codificar: enseñar por turnos, con
   un número por anuncio. Lo mide la fase 6.

## Qué demuestra y qué no

**Demuestra** que existe un sistema desplegado con un límite rígido de identidad, publicado por su fabricante, fijado
antes de ver la respuesta. Ya no se puede decir que no se conoce ninguno.

**No demuestra** que elegir el bit con KG sirva en él. No se ha medido nada en una cuenta real, y este repositorio no
contiene datos de ninguna red. La fase 6 simula el límite publicado.

## Otros casos vistos

| Sistema | Límite | Estado |
|---|---|---|
| Private Click Measurement de WebKit (Safari) | identificador de origen de 8 bits y 4 bits de conversión | **solo fragmentos de buscador** ([entrada de WebKit](https://webkit.org/blog/11529/introducing-private-click-measurement-pcm/), [borrador](https://privacycg.github.io/private-click-measurement/)). La red de esta sesión no permite abrir esas páginas |
| [PINT](https://arxiv.org/abs/2007.03731), telemetría de red | desde un bit por paquete para decir por dónde pasó | prototipo de investigación (SIGCOMM 2020). No consta que esté desplegado |

Las guías del sector confirman que los números escasean, pero también se vieron solo como fragmentos:
[Swaarm](https://docs.swaarm.com/en/articles/5920008-skad-network) explica que en ellos hay que empaquetar segmentación, creatividades y
optimización, y [Unity](https://docs.unity.com/en-us/grow/acquire/privacy/skadnetwork/campaign-limits) limita las campañas por aplicación (sus
páginas dan 50 o 100 según la versión). Nada de esto sostiene por sí solo una afirmación del artículo.

## Precedentes de la fase 6

- Repartir candidatos en grupos que cambian de ronda en ronda es un **diseño resoluble** clásico. Los planos afines
  alcanzan la igualdad de Bose, b = v + r − 1 ([Khan, arXiv:0809.2282](https://arxiv.org/abs/0809.2282), resumen leído). La proposición 2
  del artículo es esa idea escrita con la información de este modelo. **No se presenta como nueva.**
- Preguntar por sumas de grupos es la prueba por grupos; [Mukherjee y Ubaru](https://arxiv.org/abs/2410.10679) la usan con bandidos (resumen
  leído). No encontré un trabajo que elija la tabla de números de SKAdNetwork con un modelo bayesiano, tras una
  sola búsqueda dirigida.

## Fuentes de Apple

1. [SKStoreProductParameterAdNetworkCampaignIdentifier](https://developer.apple.com/documentation/storekit/skstoreproductparameteradnetworkcampaignidentifier)
2. [SKStoreProductParameterAdNetworkSourceIdentifier](https://developer.apple.com/documentation/storekit/skstoreproductparameteradnetworksourceidentifier)
3. [Receiving postbacks in multiple conversion windows](https://developer.apple.com/documentation/storekit/receiving-postbacks-in-multiple-conversion-windows)
4. [La misma página en AdAttributionKit](https://developer.apple.com/documentation/adattributionkit/receiving-postbacks-in-multiple-conversion-windows)
5. [Receiving ad attributions and postbacks](https://developer.apple.com/documentation/storekit/receiving-ad-attributions-and-postbacks)
