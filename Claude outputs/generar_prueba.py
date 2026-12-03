#!/usr/bin/env python3
"""Genera el documento de revision docente a partir del banco de ejercicios."""
import json
import sys

VERBAL = ["paa1-10", "paa1-35", "paa3-13", "paa4-67", "paa1-44"]
MATEMATICO = ["paa1-E3", "paa4-50", "paa2-12"]

LETRAS = "ABCDE"

CRITERIOS = [
    "El enunciado es claro y está bien transcrito",
    "La clave es correcta",
    "Los pasos guían sin revelar la respuesta",
    "El nivel de explicación es adecuado para un estudiante de colegio",
    "Los errores comunes son los que los estudiantes cometen de verdad",
    "La dificultad declarada corresponde",
]

CABECERA = """# Revisión docente del banco de ejercicios — MAEstro

**Fecha:** noviembre de 2026
**Dirigido a:** docentes revisores
**Tiempo estimado:** 30–40 minutos

## Propósito

MAEstro es un tutor de inteligencia artificial que acompaña a estudiantes de colegio en la
preparación de las pruebas de admisión de la UCR, la UNA y el TEC. El tutor **nunca da la
respuesta**: guía con preguntas y hasta tres pistas graduales para que el estudiante llegue
solo a la solución.

El banco contiene 275 ejercicios. Cada uno guarda, además del enunciado y la clave, dos campos
que el tutor usa internamente para construir sus pistas:

- **Pasos:** la ruta de razonamiento, de lo general a lo específico. El tutor los convierte en
  pistas; no se le muestran al estudiante tal cual.
- **Errores comunes:** las equivocaciones previsibles, para que el tutor las anticipe y las
  señale sin corregir de más.

Esta revisión evalúa una muestra de 8 ejercicios: 5 de razonamiento verbal y 3 de razonamiento
matemático. Interesa sobre todo el **nivel de explicación**: si los pasos guían sin regalar el
resultado y si corresponden a cómo razona un estudiante de colegio.

## Instrucciones

1. Resuelva cada ejercicio antes de leer la solución.
2. Lea los pasos y los errores comunes.
3. Complete la tabla de valoración. Escala: **1** = deficiente, **5** = excelente.
4. Agregue observaciones concretas; son más útiles que la calificación numérica.
"""

CIERRE = """## Preguntas generales

1. ¿Los pasos tienen la granularidad adecuada para convertirse en tres pistas graduales? ¿En cuáles
   ejercicios sobran o faltan pasos?

2. ¿Algún paso entrega el resultado antes de tiempo, de modo que el estudiante podría deducir la
   respuesta sin razonar?

3. ¿El vocabulario corresponde al de un estudiante de último año de colegio? Señale los términos
   que convendría cambiar.

4. ¿Los errores comunes cubren las equivocaciones que usted observa en el aula? ¿Cuáles faltan?

5. En los ejercicios verbales, ¿las pistas enseñan un método de lectura transferible a otros textos
   o resuelven únicamente el ítem que tienen enfrente?

6. Varios ejercicios matemáticos enuncian cantidades en monedas ficticias («gapes», «lapas») o en
   escenarios imaginarios (planetas, unicornios). ¿Esto ayuda o distrae?

7. ¿Recomendaría incorporar este banco al tutor como está, con ajustes menores o con una revisión
   a fondo?

8. Observaciones adicionales:

---

## Datos del revisor

| | |
|---|---|
| Nombre | |
| Institución | |
| Asignatura que imparte | |
| Fecha de revisión | |
"""


def bloque(num, item):
    out = []
    out.append(f"## Ejercicio {num} — `{item['id']}`\n")
    out.append(
        f"**Área:** {item['area']} · **Tema:** {item['tema']} · "
        f"**Dificultad declarada:** {item['dificultad']}  \n"
        f"**Fuente:** {item['fuente']}\n"
    )

    out.append("### Enunciado\n")
    # Los saltos simples separan condiciones o proposiciones de un mismo
    # bloque; los dobles separan parrafos. Se conservan ambos niveles.
    for bloque_texto in item["enunciado"].split("\n\n"):
        lineas = [l.strip() for l in bloque_texto.split("\n") if l.strip()]
        if lineas:
            out.append("  \n".join(lineas) + "\n")

    out.append("| | |")
    out.append("|---|---|")
    for i, opcion in enumerate(item["opciones"]):
        out.append(f"| {LETRAS[i]} | {opcion} |")
    out.append("")

    sol = item["solucion"]
    if sol["tipo"] != "opcion":
        raise ValueError(f"{item['id']}: solucion de tipo {sol['tipo']}")
    out.append(f"**Clave:** {sol['valor']}\n")

    out.append("### Pasos\n")
    for i, paso in enumerate(item["pasos"], 1):
        out.append(f"{i}. {paso}")
    out.append("")

    out.append("### Errores comunes\n")
    for err in item["errores_comunes"]:
        out.append(f"- {err}")
    out.append("")

    out.append("### Valoración\n")
    out.append("| Criterio | 1 | 2 | 3 | 4 | 5 |")
    out.append("|---|---|---|---|---|---|")
    for c in CRITERIOS:
        out.append(f"| {c} | | | | | |")
    out.append("")
    out.append("**Observaciones:**\n")
    out.append("---\n")

    return "\n".join(out)


def main():
    banco = {x["id"]: x for x in json.load(open(sys.argv[1], encoding="utf-8"))}

    faltan = [i for i in VERBAL + MATEMATICO if i not in banco]
    if faltan:
        raise SystemExit(f"ids no encontrados: {faltan}")

    for i in VERBAL:
        if banco[i]["area"] != "Razonamiento verbal":
            raise SystemExit(f"{i} no es verbal: {banco[i]['area']}")
    for i in MATEMATICO:
        if banco[i]["area"] != "Razonamiento matemático":
            raise SystemExit(f"{i} no es matemático: {banco[i]['area']}")

    partes = [CABECERA, "---\n", "# Parte I — Razonamiento verbal\n"]
    num = 1
    for idx in VERBAL:
        partes.append(bloque(num, banco[idx]))
        num += 1

    partes.append("# Parte II — Razonamiento matemático\n")
    for idx in MATEMATICO:
        partes.append(bloque(num, banco[idx]))
        num += 1

    partes.append(CIERRE)

    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write("\n".join(partes))

    print(f"{num - 1} ejercicios -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
