#!/usr/bin/env bash
set -euo pipefail

if [[ "${SPOKE_KUBECONFIG:-}" != /* ]] || [ ! -f "${SPOKE_KUBECONFIG:-}" ] || [ ! -r "${SPOKE_KUBECONFIG:-}" ]; then
  echo "ERROR: SPOKE_KUBECONFIG must be an absolute path to a readable kubeconfig file for the spoke." >&2
  exit 1
fi

# Scope the spoke credentials to this process; the eval runner stays on the hub.
export KUBECONFIG="$SPOKE_KUBECONFIG"
exec bash "$(cd "$(dirname "$0")/../../failing_api_alert" && pwd)/setup.sh"
