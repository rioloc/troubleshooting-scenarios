#!/usr/bin/env bash
set -euo pipefail

# Delete ManagedClusterView resources that OLS multicluster tools left on the
# hub, in the namespace of every managed spoke (skipping local-cluster).
# No-op when ACM is not installed on the hub.

# shortcut: assumes every managed spoke's views live in its eponymous
# namespace; revisit if the eval gains hubs with extra MCV namespaces.
while read -r cluster; do
  [[ -n "$cluster" ]] || continue
  oc delete managedclusterview --all -n "$cluster" --ignore-not-found \
    || echo "WARNING: failed to delete ManagedClusterViews in namespace $cluster" >&2
done < <(oc get managedclusters -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' 2>/dev/null \
  | grep -vx local-cluster || true)
