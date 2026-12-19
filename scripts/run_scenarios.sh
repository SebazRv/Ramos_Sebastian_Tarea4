#!/usr/bin/env bash
set -euo pipefail

IMAGE="${IMAGE_REF:?Define IMAGE_REF con la imagen GHCR de la Tarea 3}"
IMAGE="${IMAGE,,}"
docker pull "$IMAGE"

run_one() {
  local name="$1"
  local limit="$2"
  local expected="$3"
  local port="$4"
  echo "=== $name: LIMITE_PEDIDOS=$limit, esperado=$expected ==="
  docker rm -f "$name" >/dev/null 2>&1 || true
  docker run -d --name "$name" -p "${port}:8080" \
    -e APP_VERSION=2.0 -e LIMITE_PEDIDOS="$limit" \
    -e MAINTENANCE_MODE=false "$IMAGE" >/dev/null
  for i in {1..25}; do
    if curl -fsS "http://127.0.0.1:${port}/salud" >/dev/null; then break; fi
    sleep 1
  done
  set +e
  python scripts/operational_check.py \
    --url "http://127.0.0.1:${port}" \
    --expected-limit "$expected" --scenario "$name" \
    | tee "results-${name}.json"
  local result=${PIPESTATUS[0]}
  set -e
  docker rm -f "$name" >/dev/null
  return "$result"
}

# 1) Configuración inicial correcta.
run_one inicial 5 5 18080
# 2) Configuración problemática: el control debe detectar límite 20 en vez de 5.
if run_one problematico 20 5 18081; then
  echo "ERROR: el escenario problemático no fue detectado"
  exit 1
else
  echo "Escenario problemático detectado correctamente (fallo esperado)."
fi
# 3) Recuperación: misma imagen, configuración corregida a 5.
run_one recuperado 5 5 18082

echo "Los escenarios inicial y recuperado cumplen los controles."
