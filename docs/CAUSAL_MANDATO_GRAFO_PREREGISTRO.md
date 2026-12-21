# Preregistro: ¿los datos contradicen el grafo del último año de mandato?

Escrito el 2026-12-21, antes de correr esta prueba. **No es a ciegas:** el
resultado de `CAUSAL_MANDATO.md` ya se conocía, y en él los senadores a los que se
les vence el mandato partían de más ausencias que los demás (18,9 contra 12,9),
así que se espera que la primera prueba salga contradicha. Esto no cambia
ningún veredicto ya publicado.

## Qué predice el grafo

Entre las variables observadas (calendario, senador, día, bloque, último año,
ausencia) el grafo da por independientes **9 pares**, cada uno con distintos
conjuntos de condición (84 combinaciones en total, deducidas con `d_separados`
del repo Integridad):

| Par | ¿Se puede probar con estos datos? |
|---|---|
| calendario y ausencia, dado el último año | **Sí → P1** |
| calendario y bloque | **Sí → P2** |
| bloque y último año | **Sí → P3** |
| calendario y senador | Cubierto por P1: el rasgo fijo del senador se ve en su ausencia previa |
| senador y último año | Cubierto por P1 (con efectos fijos de senador no hay qué comparar) |
| senador y día, senador y bloque, día y último año, calendario y día | No: el día es una fecha y los rasgos fijos no varían en la muestra |

## Medida y regla

"Bloque" se mide, para cada senador y día, como el % de ausencia de los demás
senadores de su partido ese día (partidos con 3 o más ese día). Mismo panel y
ventanas que `causal/mandato.py`.

- **P1:** en el año anterior al último, ausencia de los senadores a los que se
  les vence el mandato contra los demás, con efecto fijo de día.
- **P2:** igual, con la ausencia de su bloque en lugar de la propia.
- **P3:** ausencia de su bloque en el último año, para los que vencen contra los
  demás (diferencias en diferencias, con efectos fijos de senador y de día).

El p sale de sortear qué provincias vencen, igual que en el análisis principal
(1.000 sorteos). **"Contradicho" solo si p < 0,01 y la diferencia es de 2 puntos
o más.** Que una predicción se cumpla no prueba el grafo.

Si algo se contradice se informa si agregar la flecha cambia los confusores
abiertos entre último año y ausencia (`d_separados`), sin tocar el grafo publicado.
