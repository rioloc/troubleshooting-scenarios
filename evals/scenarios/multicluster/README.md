# Multicluster scenarios

OLS Chat runs on a hub and investigates faults on one managed spoke cluster.
These cases use only the `multicluster` tag, so single-cluster tag selections
such as `core` or `investigation` do not include them.

Multicluster conversations select the dedicated `ols-multicluster` agent via
the `agent:` field in their eval definition. It targets the same backend model
as the common chat agent but sets `auto_approve: true`, so streaming tool
approval requests raised while investigating the spoke (for example
ManagedClusterView creation) are approved automatically and the evaluation
runs unattended. The common agents used by the remaining OLS Chat evals do not
auto-approve; only this agent does.

## Prerequisites

- OLS Chat and the evaluation environment are already configured on the hub.
- The hub's multicluster tools can discover the spoke and inspect its resources,
  logs, events, and alerts with the identity used by the evaluation.
- Exactly one managed spoke is available, excluding the hub/local cluster.
- The current `KUBECONFIG` (or default context) points to the hub.
- `SPOKE_KUBECONFIG` is an absolute path to a readable kubeconfig file whose
  current context points to the spoke. Keep this context unchanged until cleanup.

Scenario setup does **not** install OLS Chat, register the spoke, or configure
multicluster tools. `make setup-ols-chat` is a separate hub setup operation;
multicluster connectivity must also be prepared separately.

## Running

From the repository root, with both kubeconfigs already prepared:

```bash
KUBECONFIG=/absolute/path/hub.kubeconfig \
SPOKE_KUBECONFIG=/absolute/path/spoke.kubeconfig \
make eval-ols-chat SCENARIO=multicluster/failing_api_alert TAG=multicluster
```

The scenario wrappers use `SPOKE_KUBECONFIG` only for setup and cleanup.
The parent runner retains the hub kubeconfig for OLS authentication,
port-forwarding, configuration snapshots, and app-server logs. There is no
fallback to hub credentials when the spoke kubeconfig is missing or invalid.
File validation does not verify cluster identity: check both contexts before
running. The scenario does not change the hub's kubeconfig context.

To evaluate a fault already deployed on the spoke, without setup or cleanup:

```bash
make eval-ols-chat SCENARIO=multicluster/failing_api_alert \
  TAG=multicluster SETUP_MODE=skip
```

In skip mode, `SPOKE_KUBECONFIG` is not required: OLS accesses the spoke through
its configured multicluster tools, not through this local kubeconfig.
Skip mode does not run the scenario cleanup, but the eval runner still removes
the ManagedClusterViews the investigation left on the hub (via
`scripts/cleanup-managedclusterviews.sh`), since they are evaluation
byproducts, not part of the deployed fault.
Use `TAG=multicluster` without `SCENARIO` to select all multicluster cases.
The tag is a selection filter, not an opt-in guard: explicitly selecting the
scenario path also runs it without `TAG`. Multiple requested tags use OR.

## failing_api_alert

Reuses the single-cluster payments lab's setup and cleanup on the spoke:

1. Enables user workload monitoring and deploys the hard-mode application.
2. Rolls reporting-service to v1.0.2, waits for payment HTTP 503 responses and
   the critical `PaymentErrorRateHigh` alert on the spoke.
3. Evaluates the investigation through OLS Chat on the hub.
4. Removes the application namespaces from the spoke.

**Destructive:** setup deletes and recreates `payments` and `shared-services`;
cleanup deletes both namespaces. Use a dedicated spoke and leave
`SINGLE_NAMESPACE` unset so the fault matches the expected cross-namespace RCA.
The reused lab also updates the spoke's `cluster-monitoring-config` ConfigMap;
cleanup does not restore that monitoring configuration.

The query identifies the target as the only managed spoke, without hardcoding
an environment-specific cluster name. Expected findings preserve the original
RCA and recommended fixes, but must be attributed to the spoke rather than
the hub. Answer correctness scores the response; verify recorded tool calls
separately when auditing whether evidence was actually collected from the spoke.
