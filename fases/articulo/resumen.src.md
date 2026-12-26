---
title: "¿Qué bit debe guardar un optimizador?"
subtitle: "Resumen en español de *Which Bit Should an Optimizer Keep?*"
author: "Eduardo Pérez González"
date: "Borrador del 26 de diciembre de 2026. Sin enviar y sin revisión externa."
lang: es
---

**El problema.** Un optimizador evalúa varios candidatos a la vez. Conserva todas las respuestas, pero puede perder qué respuesta corresponde a cada candidato. Si solo cabe un mensaje corto sobre esa correspondencia, ¿qué conviene guardar?

**Lo demostrado.** Un registrador ve en qué ranura cayó cada candidato, nunca los valores, y escribe uno de $L$ mensajes. Cerca del empate, la información sobre las diferencias tiene un máximo $T(L)$ que calculamos de forma exacta para cualquier $L$ con hasta seis candidatos, y salvo un tramo con siete u ocho. Los mejores mensajes fijan por completo algunos candidatos y sitúan uno más. Con cuatro candidatos y mensajes escritos ronda a ronda, una etiqueta completa rinde más por bit que cualquier mensaje parcial. Si solo se admite un bit por ronda, preguntar por turnos en qué mitad cayó cada candidato es lo mejor en promedio para la diferencia peor conocida.

**Lo medido.** {{n(400*128).replace(',', '.')}} problemas simulados con cuatro candidatos, 24 rondas y protocolo fijado antes.

- Elegir el bit según su valor esperado reduce la pérdida final en {{es(pos(big))}} frente a la rotación fija.
- Guardar la correspondencia completa en una de cada cinco rondas usa los mismos bits y la reduce en {{es(pos(S['ocasional - rotacion']))}}.
- Elegir el bit obliga además a comunicar la pregunta, que cuesta cuatro bits por cada bit guardado.
- Con un 15 % de bits erróneos, esa segunda ventaja desaparece.

**Lo que no salió.** El plan original de 40 bloques no alcanzó el margen práctico de 0,02 y la ampliación de 400 bloques sí. Con un proceso gaussiano y con una tabla de resultados simulados de AxisForge, la ventaja de elegir la pregunta no es concluyente.

**Un caso real.** La atribución de anuncios de Apple devuelve cada instalación con un número de dos a cuatro cifras, elegido antes de enseñar el anuncio. Es un límite rígido de identidad, pero por respuesta y no por lote. Lo simulamos con {{Z['referencia']['config']['ads']}} anuncios y 11 números. Si se puede elegir qué anuncios se enseñan, dar un número a cada uno y turnarlos rinde como el identificador completo. Si todos deben seguir en el aire, rotar los grupos reduce la pérdida en {{es(pos(zc('referencia','grupos_rotan','fijos')))}} frente a grupos fijos. En ninguno de los dos casos hace falta elegir un bit.

**Lo que falta.** No se ha medido ningún sistema real, así que el trabajo se presenta como teoría con simulaciones. Cambiaría la conclusión un registrador con un límite de bits por lote, o con un canal ruidoso hasta el archivo. Sin ninguno de los dos, lo sensato es guardar los nombres. La búsqueda de precedentes fue dirigida, no exhaustiva, y no se reclama prioridad.
