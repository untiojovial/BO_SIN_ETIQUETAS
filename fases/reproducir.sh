#!/usr/bin/env bash
# Reproduce todo en una carpeta limpia y lo compara con lo guardado. El repositorio no se modifica.
#
#   bash fases/reproducir.sh                       todo, unos doce minutos con cuatro núcleos
#   RAPIDO=1 bash fases/reproducir.sh              sin repetir las simulaciones, minuto y medio
#   AXISFORGE=/ruta/a/axisforge3d bash fases/...   añade las comprobaciones que leen ese repositorio
#   bash fases/reproducir.sh CARPETA               elige la carpeta de trabajo (no debe existir)
set -euo pipefail
ORIGEN="$(cd "$(dirname "$0")/.." && pwd)"
COPIA="${1:-$(mktemp -d)/copia}"
[ -e "$COPIA" ] && { echo "Ya existe $COPIA. Elige otra carpeta." >&2; exit 2; }
mkdir -p "$COPIA"
if git -C "$ORIGEN" rev-parse >/dev/null 2>&1; then
  (cd "$ORIGEN" && git ls-files -z -co --exclude-standard | tar --null -T - -cf -) | tar -xf - -C "$COPIA"
else
  cp -r "$ORIGEN/." "$COPIA/"
fi
cd "$COPIA"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
REG="$COPIA/registros"; mkdir -p "$REG"

if command -v uv >/dev/null; then
  uv venv -q .venv && VIRTUAL_ENV="$COPIA/.venv" uv pip install -q -r fases/requirements.txt
else
  python3 -m venv .venv && .venv/bin/python -m pip install -q -r fases/requirements.txt
fi
PY="$COPIA/.venv/bin/python -B"

paso() { # nombre, orden...
  local n="$1" t=$SECONDS; shift
  if "$@" >"$REG/$n.log" 2>&1; then echo "OK   $n ($((SECONDS-t)) s)"
  else echo "MAL  $n: ver $REG/$n.log"; tail -5 "$REG/$n.log"; return 1; fi
}
fallo=0
espera() { for p in "$@"; do wait "$p" || fallo=1; done; }

echo "Carpeta limpia: $COPIA"
paso suma_sha256 sha256sum -c SHA256SUMS.txt || fallo=1
paso fase1_replica $PY fases/fase1/replica.py ${AXISFORGE:+--axis "$AXISFORGE"} || fallo=1
rm -rf fases/fase2/resultados
paso fase2_auditorias $PY fases/fase2/ejecutar.py || fallo=1
paso fase4_pruebas $PY fases/fase4/pruebas.py ${AXISFORGE:+--axis "$AXISFORGE"} & a=$!
paso fase5_motor $PY fases/fase5/prueba_motor.py & b=$!
paso fase6_pruebas $PY fases/fase6/prueba_anuncios.py & c=$!
paso fase6_teoria $PY fases/fase6/teoria.py & d=$!
espera $a $b $c $d

if [ -z "${RAPIDO:-}" ]; then
  # Se borran las salidas de la copia para que nada antiguo pase por nuevo.
  find fases/fase5/resultados fases/fase4/resultados -name '*.json' ! -name axisforge_tabla.json -delete
  paso fase5_estudio $PY fases/fase5/estudio.py || fallo=1
  paso fase5_transferencia $PY fases/fase5/transferencia.py || fallo=1
  if [ -n "${AXISFORGE:-}" ]; then
    rm fases/fase5/resultados/axisforge_tabla.json
    paso fase5_axisforge $PY fases/fase5/axisforge_tabla.py "$AXISFORGE" || fallo=1
  else
    echo "--   fase5_axisforge no se repite: falta AXISFORGE. Se usa el resultado guardado."
  fi
  paso fase4_calibracion $PY fases/fase4/calibracion.py || fallo=1
  find fases/fase6/resultados -name '*.json' ! -name teoria.json -delete
  paso fase6_estudio $PY fases/fase6/anuncios.py || fallo=1
fi
paso fase5_analisis $PY fases/fase5/analisis.py || fallo=1
paso fase6_analisis $PY fases/fase6/analisis.py || fallo=1
rm -rf fases/articulo/figuras
paso figuras $PY fases/articulo/figuras.py || fallo=1
paso manuscrito $PY fases/articulo/construir.py || fallo=1
tail -2 "$REG/manuscrito.log"
git -C "$ORIGEN" rev-parse >/dev/null 2>&1 && GIT=(--git "$ORIGEN") || GIT=()
[ -z "${RAPIDO:-}" ] && GIT+=(--rerun)                     # los milisegundos de una medida nueva no coinciden
paso auditoria_final $PY fases/auditoria_final.py "${GIT[@]}" || fallo=1

echo "Comparación con lo guardado:"
$PY fases/comparar.py "$ORIGEN" "$COPIA" || fallo=1
[ $fallo = 0 ] && echo "TODO COINCIDE" || echo "HAY FALLOS"
exit $fallo
