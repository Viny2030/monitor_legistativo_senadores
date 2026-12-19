# Preregistro: ¿el último año de mandato aumenta las ausencias en el Senado?

Escrito el 2026-12-19, antes de calcular ninguna diferencia de ausencias. Hasta
acá solo se contaron sesiones, senadores y vencimientos.

## Por qué no "¿el bloque causa menor asistencia?"

Era la pregunta del plan. Nadie asigna los bloques y casi nadie cambia de bloque,
así que no hay con qué comparar: solo se podría describir. El vencimiento del
mandato, en cambio, está fijado de antemano: cada provincia renueva sus tres
bancas juntas cada seis años y en cada renovación le toca a un tercio de las
provincias.

## Datos

Votaciones nominales del Senado (api.argentinadatos.com, la fuente que ya usa el
monitor) y el padrón histórico con las fechas de cada mandato. La API no tiene
todas las sesiones: casi no hay entre 2020 y 2023.

- Ausencia de un senador en un día: % de las votaciones de ese día en que figura
  "ausente". Presidir sin votar cuenta como presente. Se descarta "lev.vot.".
- Tres vencimientos: diciembre de 2017, de 2019 y de 2025.
- En cada uno: el año anterior al último contra el último año de mandato.

## Hipótesis

**S1**: en el último año de mandato las ausencias **aumentan**, comparadas con las
de los senadores a los que no se les vence en esa fecha.

## Estimación

Diferencias en diferencias, juntando los tres vencimientos. Efectos fijos de
senador (en cada vencimiento) y de día. Solo senadores con votaciones en los dos
períodos. Cada senador-día pesa igual.

## Primero, la potencia

Se sortea qué tercio de provincias vence en cada fecha y se mira cuánto varía el
resultado por azar. Con eso se calcula el **efecto mínimo detectable** (2,8 veces
ese desvío). Si supera los 10 puntos, se declara que los datos no alcanzan: el
número se publica igual, pero no se interpreta.

## Regla de decisión

"Compatible con un efecto causal" solo si se cumple todo:

1. El efecto mínimo detectable es de 10 puntos o menos.
2. El IC 95% (errores agrupados por provincia) excluye el cero, con signo positivo.
3. Sorteando las provincias, p < 0,05.
4. Comparando solo senadores del mismo partido el mismo día, el signo se mantiene.
   Los bloques a veces se ausentan juntos como estrategia.
5. El signo no cambia al sacar de a un vencimiento ni de a una provincia.

Si falla alguna, "no concluyente" y cuál.
