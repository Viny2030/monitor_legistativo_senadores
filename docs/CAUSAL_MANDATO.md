# ¿El último año de mandato aumenta las ausencias en el Senado?

Corrida del 2026-12-19. Hipótesis y reglas, escritas antes:
`CAUSAL_MANDATO_PREREGISTRO.md`. Números completos: `data/causal/mandato.json`.

## Resultado

**No se encontró que las ausencias aumenten en el último año de mandato.** La
diferencia va en sentido contrario y, según la regla, queda "no concluyente".

% de votaciones con ausencia, promedio por senador y día:

| | Año anterior | Último año | Cambio |
|---|---|---|---|
| Senadores a los que se les vence | 18,9 | 18,3 | -0,5 |
| Los demás | 12,9 | 18,1 | +5,2 |

| Estimación | Puntos (IC 95%) |
|---|---|
| Principal | -6,2 (-12,0 a -0,5) |
| Mismo partido y mismo día | -2,0 (-11,0 a +7,0) |
| Solo 2017 / 2019 / 2025 | -12,4 / -4,4 / -5,1, ninguna distinta de cero |

Los datos alcanzaban para detectar un efecto de 8,4 puntos o más; el máximo
aceptado era 10.

## Por qué no se concluye que "asisten más"

- La hipótesis era un aumento. Dar vuelta la pregunta después de ver el signo
  sería elegir la conclusión según el resultado.
- La diferencia se achica a un tercio al comparar senadores del mismo partido el
  mismo día, y ahí no se distingue de cero. Parte se debe a qué bloques se
  ausentaron juntos.
- Los que vencen no cambiaron: cambiaron los demás. Además partían de más
  ausencias, así que parte puede ser que dos grupos distintos se emparejaron.

Lo que sí se puede decir: estos datos no muestran la caída de asistencia de fin
de mandato que se suele suponer.

## Grafo

```mermaid
graph LR
  calendario[calendario]
  senador[senador]
  dia[dia]
  bloque[bloque]
  ultimo_anio[ultimo_anio]
  reeleccion(reeleccion):::latente
  campania(campania):::latente
  salud(salud):::latente
  ausencia[ausencia]
  calendario --> ultimo_anio
  ultimo_anio --> reeleccion
  ultimo_anio --> campania
  reeleccion -.-> campania
  reeleccion -.-> ausencia
  campania -.-> ausencia
  senador --> ausencia
  senador --> salud
  salud -.-> ausencia
  dia --> ausencia
  dia --> bloque
  bloque --> ausencia
  classDef latente stroke-dasharray: 5 5
  style ultimo_anio stroke-width:3px
  style ausencia stroke-width:3px
```

Punteado: no observado. El tercio que renueva está fijado de antemano, así que
ninguna causa común lo une con las ausencias. La reelección y la campaña son parte
del efecto y no se controlan.

## Alcance

- Son pocas sesiones: 6 días en 2016-2017, 9 en 2018-2019 y 19 en 2023-2025. La
  API no tiene todas las votaciones.
- "Ausente" incluye licencias y misiones oficiales: la fuente no las separa.
- Las provincias que renuevan en 2019 y 2025 son las mismas.
- Solo cuenta a quienes votaron en los dos períodos.
- El resultado es agregado. Ningún senador se nombra ni se puntúa.

## Por qué no se respondió la pregunta del plan

"¿El bloque causa menor asistencia?" no tiene comparación posible: nadie asigna
los bloques y casi nadie cambia. Que un bloque falte más se puede describir, pero
no atribuir a pertenecer a él.

## Cómo repetirlo

```
python -m scripts.estimar_mandato
```
