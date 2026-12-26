# Fase 6. Resultados con etiquetas escasas por respuesta

El protocolo y el código quedaron fijados en el commit `dda97d3`, antes de usar las semillas del estudio. Los números
salen de `resultados/resumen.json` y `../auditoria_final.py` comprueba cada fila. Es una **simulación del límite publicado por
Apple** (`CASO_REAL.md`), no una medida en una cuenta real.

## Lo principal

1. **Si la red puede decidir qué anuncios enseña, el límite de dos cifras no cuesta nada medible.** Con un número por
   anuncio y turnos, la pérdida es equivalente a la del identificador completo.
2. **Si todos los anuncios deben seguir en el aire, cambiar la tabla de números importa mucho.** Con grupos fijos, los anuncios
   que comparten número no se pueden distinguir nunca. Rotar los grupos lo arregla en parte y adaptarlos, algo más, pero
   ambas opciones quedan lejos de los turnos.
3. **El caso real no rescata la política de un bit.** Aquí el límite es por respuesta y la solución sencilla, un anuncio por
   número, gana. Es la misma lección que en la fase 5: conviene gastar la identidad en etiquetas completas.

## Referencia: 121 anuncios, 11 etiquetas, 22 rondas

Cien bloques de 32 historias. Pérdida: fracción de la mejor tasa que se deja de ganar.

| Política | Pérdida, 95 % | Encuentra el mejor |
|---|---|--:|
| grupos fijos | 0,4144 [0,4085, 0,4202] | 2,2 % |
| grupos que rotan | 0,1452 [0,1405, 0,1500] | 26,6 % |
| grupos adaptativos | 0,0805 [0,0770, 0,0839] | 39,9 % |
| solo K anuncios | 0,2156 [0,2115, 0,2197] | 8,7 % |
| sueltos por turnos | 0,0246 [0,0230, 0,0263] | 64,2 % |
| sueltos, Thompson | 0,0158 [0,0144, 0,0173] | 74,7 % |
| identificador completo | 0,0257 [0,0242, 0,0272] | 62,8 % |

**Contraste principal**, sueltos por turnos menos grupos que rotan: −0,1206 [−0,1254, −0,1158], mejora práctica.

| Contraste secundario | Diferencia, 95 % |
|---|---|
| grupos que rotan − grupos fijos | −0,2692 [−0,2765, −0,2619] |
| sueltos, Thompson − sueltos por turnos | −0,0089 [−0,0109, −0,0068] |
| sueltos por turnos − identificador completo | −0,0011 [−0,0033, 0,0011] |
| grupos adaptativos − grupos que rotan | −0,0647 [−0,0700, −0,0594] |

Los tres primeros en tamaño tienen p ajustada (Holm) menor que 0,001. El tercero de la lista, turnos menos identificador completo, es el control:
en este modelo ambas políticas tienen la misma ley, y sale equivalente dentro del margen de 0,02. La ventaja de Thompson sobre los
turnos es clara y también menor que el margen.

## Sensibilidad (exploratoria, de 16 a 40 bloques)

| Condición | Pérdida, grupos que rotan | Pérdida, sueltos por turnos | Grupos: rotar − fijos | Sueltos: Thompson − turnos | Turnos − identificador completo |
|---|--:|--:|---|---|---|
| referencia | 0,145 | 0,025 | −0,269 [−0,276, −0,262] | −0,009 [−0,011, −0,007] | −0,001 [−0,003, 0,001] |
| demanda distinta en cada ronda | 0,156 | 0,034 | — | — | +0,010 [0,006, 0,014] |
| volumen a la cuarta parte | 0,276 | 0,081 | −0,147 [−0,164, −0,130] | −0,049 [−0,061, −0,039] | −0,001 [−0,011, 0,009] |
| 25 % con retraso, modelado | 0,201 | 0,037 | — | — | — |
| 25 % con retraso, ignorado | 0,213 | 0,051 | — | — | — |
| 97 etiquetas y 9 409 anuncios | 0,554 | 0,140 | −0,038 [−0,057, −0,018] | −0,012 [−0,026, 0,001] | −0,027 [−0,040, −0,014] |
| variación entre anuncios 0,15 | 0,181 | 0,051 | −0,081 [−0,092, −0,070] | −0,030 [−0,035, −0,023] | +0,004 [−0,001, 0,009] |
| variación entre anuncios 0,6 | 0,052 | 0,011 | −0,541 [−0,562, −0,519] | +0,007 [0,002, 0,012] | 0,000 [−0,003, 0,004] |
| variación entre anuncios 1 | 0,018 | 0,004 | −0,683 [−0,707, −0,660] | +0,012 [0,006, 0,018] | 0,000 [−0,001, 0,002] |
| variación entre anuncios 2 | 0,003 | 0,001 | −0,834 [−0,855, −0,812] | +0,031 [0,022, 0,041] | −0,001 [−0,002, 0,000] |

- **Demanda variable.** Los turnos pagan un poco por comparar anuncios en días distintos, menos que el margen.
- **Retraso.** Con una de cada cuatro conversiones atribuida a la tabla anterior, los turnos siguen ganando.
- **Elegir según los datos** ayuda con poco volumen o con anuncios parecidos, y **perjudica cuando los anuncios son muy distintos**:
  con variación 2, Thompson pierde frente a los turnos porque deja anuncios sin probar.
- **Escala real.** Con 12 rondas los turnos prueban 1 164 de los 9 409 anuncios. Ganan incluso al identificador completo, porque
  concentran las conversiones en menos anuncios y no por los números. Rotar grupos apenas mejora a dejarlos fijos: harían falta 98 rondas
  para completar el ciclo.
- Con variación 2 el control queda justo fuera del cero. Las dos políticas tienen la misma ley, así que es azar: son
  seis intervalos del 95 % para el mismo contraste.

## Teoría que lo explica (`teoria.py`, aritmética exacta)

- Una etiqueta por respuesta solo informa de las diferencias **entre grupos**. La información es el proyector sobre esas
  diferencias y su traza es K − 1.
- Hacen falta al menos (m−1)/(K−1) rondas con tablas distintas para que ninguna diferencia quede oculta: 11 con 1 000 anuncios y
  100 números, y 101 con 10 000. Los planos afines lo alcanzan. Es un diseño resoluble clásico, no un resultado nuevo.
- Con N conversiones esperadas y tasas iguales, la traza de la información no pasa de N(1−1/K). La alcanza solo quien enseña un anuncio por
  número con el mismo reparto. Enseñar todos en grupos iguales conserva la fracción K/m.

## Límites

No hay datos de ninguna red. El decodificador conoce la distribución de tasas. No se modelan los niveles de
anonimato, la subasta, el cansancio del público ni lo que cuesta dejar de enseñar un anuncio que ya funcionaba.
