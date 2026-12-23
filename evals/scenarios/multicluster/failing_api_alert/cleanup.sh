#!/usr/bin/env bash
set -euo pipefail

if [[ "${SPOKE_KUBECONFIG:-}" != /* ]] || [ ! -f "${SPOKE_KUBECONFIG:-}" ] || [ ! -r "${SPOKE_KUBECONFIG:-}" ]; then
  echo "ERROR: SPOKE_KUBECONFIG must be an absolute path to a readable kubeconfig file for the spoke." >&2
  exit 1
fi

# Delete ManagedClusterViews the hub-side investigation left in the spoke's
# namespace, using the hub kubeconfig this process inherited.
bash "$(cd "$(dirname "$0")/../../../../scripts" && pwd)/cleanup-managedclusterviews.sh"

# Cleanup must use the same spoke kubeconfig as setup, never the hub default.
export KUBECONFIG="$SPOKE_KUBECONFIG"
exec bash "$(cd "$(dirname "$0")/../../failing_api_alert" && pwd)/cleanup.sh"
