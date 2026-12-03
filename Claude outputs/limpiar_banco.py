#!/usr/bin/env python3
"""Limpia el banco de ejercicios: quita restos de la extraccion del PDF.

Uso:
    python3 -I limpiar_banco.py <entrada.json> --reporte
    python3 -I limpiar_banco.py <entrada.json> --escribir <salida.json>
"""
import json
import re
import sys

# Cortes explicitos: (id, texto con el que arranca el fragmento a eliminar).
# Se conserva todo lo anterior; el resto es texto de OTRO item que la
# extraccion del PDF dejo pegado.
CORTES = [
    ("paa2-15", " Cuadricular una cartulina"),
    ("paa3-05", " 6 Pagos cada 18 días"),
    ("paa3-14", " UNESCO: las personas con necesidades"),
    ("paa3-53", " Bus que sale de Heredia"),
    ("paa3-69", " Si Helena demuestra ser una ingeniera"),
    ("paa4-16", " ¿Qué proposiciones sobre animales"),
    ("paa4-20", " 11 Hume: ningún testimonio"),
    ("paa4-74", " En 1942 se celebró el 20"),
]

# Numero de pagina del PDF pegado al final de la frase.
NUM_PAGINA = re.compile(r"\s+\d{1,3}\s*$")

# Erratas del material original: dos opciones identicas. No se inventa el
# texto que falta; se deja constancia en el campo "fuente".
ERRATAS_OPCIONES = {
    "paa2-83": "Errata del original: las opciones B y D son idénticas.",
    "paa3-33": "Errata del original: las opciones A y B son idénticas.",
}


def limpiar(banco):
    cambios = []

    for item in banco:
        idx = item.get("id")
        errores = item.get("errores_comunes")
        if not errores:
            continue

        nuevos = []
        for i, texto in enumerate(errores):
            original = texto

            for corte_id, marca in CORTES:
                if idx == corte_id and marca in texto:
                    texto = texto[: texto.index(marca)].rstrip()

            texto = NUM_PAGINA.sub("", texto).rstrip()

            if texto != original:
                cambios.append((idx, i, original, texto))
            nuevos.append(texto)

        item["errores_comunes"] = nuevos

    for item in banco:
        idx = item.get("id")
        if idx in ERRATAS_OPCIONES:
            nota = ERRATAS_OPCIONES[idx]
            fuente = item.get("fuente", "")
            if nota not in fuente:
                item["fuente"] = f"{fuente}. {nota}" if fuente else nota
                cambios.append((idx, "fuente", fuente, item["fuente"]))

    return cambios


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1

    entrada = sys.argv[1]
    modo = sys.argv[2]

    with open(entrada, encoding="utf-8") as f:
        banco = json.load(f)

    cambios = limpiar(banco)

    if modo == "--reporte":
        print(f"{len(cambios)} cambios en {len(banco)} ejercicios\n")
        for idx, pos, antes, despues in cambios:
            print(f"--- {idx}  [errores_comunes[{pos}]]" if isinstance(pos, int)
                  else f"--- {idx}  [{pos}]")
            print(f"  ANTES:   {antes}")
            print(f"  DESPUÉS: {despues}\n")
        return 0

    if modo == "--escribir":
        salida = sys.argv[3]
        with open(salida, "w", encoding="utf-8") as f:
            json.dump(banco, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"{len(cambios)} cambios aplicados -> {salida}")
        return 0

    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
