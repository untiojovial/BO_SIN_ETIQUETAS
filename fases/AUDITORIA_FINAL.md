# Auditoría final

Cierre del proyecto, 26 de diciembre de 2026. Se repasó todo lo que las fases anteriores dejaron sin una comprobación
automática. Se repite con `python -B fases/auditoria_final.py --git .` y forma parte de `reproducir.sh`.

## Resultado

**Ninguna conclusión cambia.** Una afirmación dejó de ser cierta («no se conoce ningún sistema con ese límite») y se ha
corregido. Se encontraron dos defectos menores y ninguno altera una cifra del artículo.

## Qué se comprobó

| Comprobación | Cómo | Resultado |
|---|---|---|
| Cifras escritas a mano en los siete documentos en español | cada número con decimales se regenera desde los JSON o figura en una lista con su origen | 395 decimales, ninguno equivocado |
| Contrastes principales y secundarios | recalculados desde los bloques sin `analisis.py`, con intervalos t en lugar de remuestreo | 53 contrastes, misma conclusión; los intervalos difieren como mucho en un 10 % de su anchura |
| Semillas | tramos de todos los estudios y semillas sueltas del código | sin solapes, salvo entre condiciones emparejadas a propósito |
| Código registrado | `git diff` contra `7219b83` (fase 5) y `dda97d3` (fase 6) | simuladores sin cambios; los resultados son posteriores al registro |
| Archivos originales | SHA‑256 de los 24 archivos | intactos |
| Citas y archivos mencionados | cruce entre artículo, bibliografía y carpeta | 23 citas, todas listadas; no falta ningún archivo |
| Constantes exactas del artículo | `construir.py` detiene la construcción si no coinciden | 20 de 20 |
| Fuga de la verdad hacia la política | lectura de `lab.py`, `session.py`, `policy.py`, `motor.py`, `transferencia.py`, `axisforge_tabla.py` y `anuncios.py` | ninguna: las decisiones usan el posterior y sorteos públicos |
| Tramo abierto de la ley, m = 7 y k = 5 | búsqueda de contraejemplos (`fase2/i_tramo_abierto.py`) | 60 arranques, ninguno supera el límite |

## Reproducción completa

Se repitió todo en una carpeta limpia, con AxisForge, desde el commit `4fb3aab`: 36 archivos de resultados idénticos bit a bit salvo
los tiempos medidos, y el mismo texto del artículo. Tardó 11 minutos y medio. En esa ejecución falló un solo paso, la propia auditoría: exigía que los
milisegundos por decisión fueran los mismos que en la medida guardada. Se corrigió (`--rerun`) y se repitió ese paso sobre los
resultados recién generados, sin fallos.

## Defectos encontrados

1. **Etiqueta equivocada en un resumen (corregido).** La función que pone nombre a los contrastes solo distinguía mejoras. En la
   fase 6 llamaba «no concluyente» a diferencias claramente positivas. En la fase 5 no afectó a nada, porque solo se
   aplica al contraste primario, que es negativo en todos los casos.
2. **El código conjunto con bits erróneos no es fiel (sin efecto).** `motor.py` lo simula como cinco etiquetas de cinco bits. Un número
   único de 23 bits se estropearía de otra forma. Esos valores están en los JSON de `error_5_*` y `error_15_*`, pero ningún documento
   los usa. No deben citarse. Sin errores de canal la simulación es exacta.

Conviene saber además que hay dos modelos de error distintos. El componente de la fase 4 cambia el mensaje entero con cierta
probabilidad y el motor de la fase 5 cambia cada bit por separado. Los resultados publicados usan el segundo.

## Qué sigue sin comprobarse

- **Revisión externa.** Todo lo ha revisado el mismo asistente que lo escribió.
- **Precedentes.** Diez filas de `fase3/PRECEDENTES.md` siguen con lectura «B», solo resultado de búsqueda. La red de esta sesión no
  permite abrir varias de esas fuentes.
- **El caso real.** Las páginas de Apple se leyeron enteras. Las de WebKit, Unity y Swaarm solo como fragmentos, y así consta. No
  hay ninguna medida en una cuenta real.
- **La ley para m = 7 y 8 con k = 5, y para m ≥ 9.** Sigue abierta.
- **Los documentos en inglés.** Los resultados del artículo se rellenan solos, pero las frases que los interpretan se
  comprobaron leyendo.
