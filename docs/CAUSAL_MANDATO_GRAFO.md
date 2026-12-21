# Último año de mandato: el grafo contra los datos

Corrida del 2026-12-21, con las reglas de `CAUSAL_MANDATO_GRAFO_PREREGISTRO.md`
(escrito antes de correr; no a ciegas, ver ahí). Números:
`data/causal/mandato_grafo.json`. Repetir: `python -m scripts.probar_grafo_mandato`.

## Resultado

**Dos de las tres independencias probables están contradichas y una queda al
borde.** Regla: contradicho si p < 0,01 y la diferencia es de 2 puntos o más.

| Prueba | Diferencia (puntos) | p | Veredicto |
|---|---|---|---|
| P1. Calendario y ausencia, antes del último año | +5,3 | 0,047 | no contradicho por la regla (al borde) |
| P2. Calendario y ausencia del bloque, antes del último año | +3,2 | 0,004 | contradicho |
| P3. Bloque y último año (con efectos fijos de senador y día) | -5,2 | 0,003 | contradicho |

Muestra: 2.366 senador-días, 3 vencimientos (2017, 2019, 2025), 21 a 24 senadores
que vencen en cada uno. Son 3 a 8 días antes del último año y 3 a 11 en él.

## Qué significa

- **P1 y P2:** los senadores a los que se les vence el mandato ya tenían más
  ausencias, y su bloque también, *antes* del último año. El grafo decía que el
  calendario no los distingue. Coincide con lo visto en `CAUSAL_MANDATO.md`
  (18,9 contra 12,9).
- **P3:** en el último año cambia la ausencia del bloque de los que vencen. El
  grafo no tiene una flecha entre el último año y el bloque.
- **Confusores abiertos** (`d_separados` de Integridad, ajuste: senador y día).
  El grafo publicado deja ninguno. Con una flecha último año → bloque (la
  lectura natural de P3) sigue ninguno. Con calendario → ausencia o calendario →
  bloque (lo que sugieren P1 y P2) o bloque → último año, queda abierto `salud`.
  No se probaron todas las flechas posibles.
- **El estimador publicado ya compara a cada senador consigo mismo** (efecto fijo
  de senador), así que una diferencia de partida entre grupos no entra en la
  estimación. Lo que sí necesita es que, sin el último año, los dos grupos habrían
  evolucionado igual (tendencias paralelas), y eso no se puede probar con tres
  vencimientos.
- **No cambia el veredicto** de `CAUSAL_MANDATO.md` ("no concluyente"), que ya
  declaraba la diferencia de partida. No se modificó el grafo publicado.

## Límites

Pocas sesiones por vencimiento y 8 provincias que vencen por fecha: el sorteo
tiene poco poder y P1 queda al borde por eso. Las 6 independencias restantes de
los 9 pares no se pueden probar con estos datos (ver el preregistro).
