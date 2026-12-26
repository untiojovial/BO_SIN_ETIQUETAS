# Fase 5. Resultados

Protocolo y código quedaron fijados en el commit `7219b83` antes de usar semillas nuevas. Los números salen de
`resultados/resumen.json`. No hubo desviaciones del protocolo.

**Confirmatorio** es solo lo de las dos primeras secciones. El resto es exploratorio.

## Contraste primario: KG − rotación en pérdida final

| Plan | Bloques | Diferencia | Intervalo 95 % | Resultado |
|---|--:|--:|---|---|
| literal (página 31) | 40 | −0,0413 | [−0,0660, −0,0173] | **no alcanza el margen de 0,02** |
| ampliación | 400 | −0,0466 | [−0,0535, −0,0396] | **mejora práctica** |

Con el intervalo del 97,5 % la ampliación da [−0,0545, −0,0386] y la conclusión no cambia. El error de
identificación baja 0,0320 [0,0262, 0,0377]. El plan literal tenía una potencia prevista del 26 %. Es la segunda vez
que se queda corto (la primera, en la página 28 del PDF), y así debe contarse.

## Contrastes secundarios (400 bloques, Holm)

Los seis tuvieron el signo previsto, con p ajustada menor que 0,001.

| Contraste | Diferencia | Intervalo 95 % | Gana |
|---|--:|---|---|
| ocasional − rotación | −0,1321 | [−0,1393, −0,1250] | etiquetas ocasionales |
| KG − ráfaga | +0,0718 | [0,0656, 0,0781] | ráfaga |
| KG − rotación, error | −0,0320 | [−0,0377, −0,0262] | KG |
| conjunta − pack16 | −0,0134 | [−0,0174, −0,0093] | conjunta |
| pack16 − ráfaga | −0,0130 | [−0,0169, −0,0090] | pack16 |
| presupuesto − pack16 | −0,0116 | [−0,0177, −0,0055] | presupuesto |

Los tres últimos son claros pero menores que el margen práctico de 0,02. El ajuste de 16 categorías que en el PDF
quedó dudoso (−0,0096 [−0,0208, 0,0016]) se confirma con ese tamaño.

## Clasificación

| Política | Bits | Pérdida | Acierto |
|---|--:|--:|--:|
| etiquetas siempre | 120 | 0,0876 | 87,5 % |
| conjunta | 24 | 0,3279 | 63,7 % |
| presupuesto adaptativo | 23,5 (+ hasta 120 de calendario) | 0,3297 | 64,0 % |
| ocasional | 24 | 0,3405 | 62,6 % |
| pack16 | 24 | 0,3412 | 62,8 % |
| ráfaga | 24 | 0,3542 | 61,9 % |
| KG | 24 (+ 96 de calendario) | 0,4260 | 57,1 % |
| rotación | 24 | 0,4726 | 53,9 % |
| parejas | 24 | 0,5109 | 51,2 % |
| bit al azar | 24 | 0,6576 | 42,2 % |
| ninguna | 0 | 0,9984 | 24,9 % |

Empates: conjunta y presupuesto (−0,0018 [−0,0077, 0,0040]); ocasional y pack16 (−0,0008 [−0,0064, 0,0049]).

**Lectura.** Elegir el bit ayuda frente a la rotación. Ayuda más guardar pocas correspondencias completas. Además, KG
necesita decir qué pregunta toca, 4 bits por ronda, y con ellos gasta lo mismo que una etiqueta completa.

## Coste

Con 96 unidades de presupuesto total y un precio por bit entre 0 y 16 lecturas, guardar siempre la etiqueta
completa gana en todos los precios. Si el calendario se paga al mismo precio, KG pierde contra la rotación desde 0,5
lecturas por bit.

## Robustez (40 bloques por caso)

| Caso | KG − rotación | Ocasional − rotación |
|---|---|---|
| δ = 0,25 | −0,037 [−0,058, −0,016] | −0,110 [−0,133, −0,086] |
| δ = 1 | −0,048 [−0,062, −0,034] | −0,070 [−0,083, −0,058] |
| δ = 2 | −0,010 [−0,013, −0,008], equivalentes | +0,001 [−0,002, 0,004], equivalentes |
| 5 % de bits erróneos, conocido | −0,048 [−0,067, −0,029] | −0,084 [−0,109, −0,059] |
| 5 %, ignorado | −0,051 [−0,068, −0,034] | −0,077 [−0,100, −0,054] |
| 15 %, conocido | −0,043 [−0,062, −0,024] | **−0,006 [−0,033, 0,022]** |
| 15 %, ignorado | −0,038 [−0,057, −0,020] | **+0,030 [0,005, 0,056], gana la rotación** |
| multiconjunto desconocido | −0,048 [−0,067, −0,030] | −0,120 [−0,135, −0,104] |

Con ruido en el canal las etiquetas largas pierden su ventaja: al 15 % solo el 44 % de las de cinco bits llega
intacta. Es la única situación encontrada en la que conviene el bit corto sin que haya un límite por ronda.

## Transferencia

- **GP** (320 funciones): elegir el lote ayuda, −0,104 [−0,177, −0,034]. Elegir además la pregunta **no es
  concluyente**, −0,057 [−0,120, 0,009]. Etiquetas ocasionales: −0,081 [−0,134, −0,031].
- **Ocho funciones de prueba**: la elección conjunta gana a la rotación en 4 de 8 y las etiquetas ocasionales en 6.
  En camel y Ackley no mandar nada es al menos tan bueno como la rotación.
- **Tabla de AxisForge** (planificador simulado, ningún agarre físico, diez grupos de familias): KG − rotación
  −0,019 [−0,097, 0,058], **no concluyente**. Ocasional − rotación −0,100 [−0,188, −0,012]. Guardar los nombres
  cuesta 5 bits por ronda. Recalcular un lote cuesta unos 2 segundos. Ahí lo sensato es guardar los nombres.
