# Fase 4. Componente de investigación

`sinetiquetas/` elige qué lote evaluar, qué preguntar al registrador y cuántos bits gastar. Es una pieza nueva y
separada: no importa nada de `src/` ni de AxisForge3D y ninguno de los dos se ha modificado.

```python
import numpy as np, sinetiquetas as se

if __name__ == '__main__':                                       # necesario: el laboratorio abre otro proceso
    rng = np.random.default_rng(0)
    puntos, verdad = rng.random((12, 2)), rng.normal(size=12)
    post = se.GaussianMixture(se.matern52(puntos, .5), noise=1., cap=128)
    plan = se.Planner(menu=[(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], rule='rate',
                      costs=se.Costs(reading=1, bit=.2))
    with se.IsolatedLab(verdad, 1., seed=1) as lab:
        libro = se.run(lab, post, plan, rounds=6, rng=rng, bit_budget=12)
    print(libro.rows[-1]['recommended'], libro.message_bits, libro.verify())
```

## Qué hace cada archivo

| Archivo | Contenido |
|---|---|
| `questions.py` | preguntas: grupo de una referencia, orden relativo, partición por tramos con L mensajes, correspondencia completa, sin mensaje |
| `posterior.py` | `FinitePosterior` (tabla exacta) y `GaussianMixture` (mezcla con covarianza común, exacta o con límite de partículas). Actualización anónima, con mensaje, con etiquetas y con suma, por separado |
| `policy.py` | `Planner`: valor de información por lote, pregunta y longitud, bruto o por unidad de coste. `Scripted`: calendario público |
| `lab.py` | simulador, registrador y `IsolatedLab`, que guarda la verdad en otro proceso |
| `session.py` | bucle y libro de cuentas |

## Garantías y cómo se comprueban

| Requisito de START_HERE | Dónde se cumple | Prueba |
|---|---|---|
| La pregunta se fija antes de observar | `run` anota la pregunta con SHA-256 encadenado y después mide | `test_ledger` |
| El registrador no recibe valores | `Recorder.emit(question, placement)` no tiene otro argumento y se llama antes de generar lecturas | `test_recorder_is_blind` |
| La política no ve la verdad | solo recibe `Observation`; la verdad está en otro proceso | `test_policy_side_never_holds_truth` |
| Sumas exactas | posterior y valor frente a enumeración completa | `test_brute_force`, `test_one_step_brute_force` |
| Control de partículas | reducción insesgada de Fearnhead y Clifford; con límite holgado es exacta | `test_particles` y `calibracion.py` |
| Valor por coste | con bits gratis elige etiquetas; con bits caros, no | `test_free_labels_are_chosen`, `test_expensive_bits_are_not` |
| Coincide con el piloto publicado | mismas acciones, puntuaciones a 1e-12 y pérdidas en 384 historias | `test_reproduces_pilot` |

Las 20 pruebas pasan, con y sin `--axis`. No se usa ninguna fórmula cerrada de adquisición gaussiana: el posterior
es una mezcla y la esperanza se simula.

## Partículas frente al posterior exacto

`calibracion.py`: menú de lotes de cuatro sobre 12 puntos, tres rondas. Con un bit por ronda la mezcla exacta tiene
1728 componentes (400 historias) y sin mensaje 13 824 (200 historias). Unidades: desviaciones típicas del prior.

| Caso | Partículas | Error máximo de la media | Error de KG | Misma recomendación | Valor exacto perdido | p de rangos |
|---|--:|--:|--:|--:|--:|--:|
| un bit | 32 | 0,106 | 0,028 | 81,5 % | 0,0100 | 0,69 |
| un bit | 128 | 0,035 | 0,009 | 94,0 % | 0,0011 | 0,86 |
| un bit | 512 | 0,012 | 0,003 | 98,3 % | 0,0003 | 0,88 |
| sin mensaje | 32 | 0,119 | 0,047 | 66,0 % | 0,0161 | 0,57 |
| sin mensaje | 128 | 0,051 | 0,021 | 74,0 % | 0,0062 | 0,26 |
| sin mensaje | 512 | 0,019 | 0,008 | 84,0 % | 0,0009 | 0,23 |

Con 32 partículas, el número usado en la prueba con GP de la fase 5, la recomendación cambia una de cada cinco
veces, aunque el valor perdido es de 0,01. Conviene usar 128 o más si el coste lo permite. No se detecta mala
calibración en ningún caso, exactos incluidos (p mínimo 0,12).

## Coste

Medido en este contenedor, un hilo, 60 opciones y 32 lotes simulados por decisión.

| Partículas | Tiempo por decisión | Memoria máxima | Estado guardado |
|--:|--:|--:|--:|
| 32 | 16 ms | 1,8 MB | 4,5 kB |
| 128 | 56 ms | 7,1 MB | 14 kB |
| 512 | 249 ms | 28 MB | 54 kB |

El libro separa lecturas, bits de mensaje y bits de calendario, que son los que hacen falta para decir al
registrador qué pregunta toca. **El coste de modificar un aparato real no se ha medido**: aquí no hay ninguno.

## Límites

- El emplazamiento se supone uniforme. Si el aparato tiene preferencias de ranura, hay que cambiar el modelo.
- El planificador mira un paso.
- Los estudios grandes usan `../fase5/motor.py`, un motor vectorizado en un solo proceso. `prueba_motor.py` comprueba
  que da lo mismo que este componente y que el paquete original.
