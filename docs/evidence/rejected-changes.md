# Rejected changes, proved on a kind cluster

What the cluster refuses, from a real run: [kubernetes.yml run 50969013131](https://github.com/euginevd/travel-claims/actions/runs/50969013131) on `main` at commit `f9945d1`, 22 Dec 2026. `scripts/prove-k8s.sh` runs each case on every pull request and push to `main`, and a refusal counts only if it names the rule that guards it. The run's `kubernetes-evidence` artifact holds the full output (`k8s-evidence.json`).

| Case | Expected | Result |
| --- | --- | --- |
| Signed by `sign.yml`, by digest, hardened | allow | allow |
| Never signed | deny | deny |
| Signed by another workflow | deny | deny |
| Named by tag, not digest | deny | deny |
| From another registry | deny | deny |
| Runs as root | deny | deny |
| Writable root filesystem | deny | deny |
| A cluster admin scales a deployment | deny | deny |
| A cluster admin swaps an image | deny | deny |
| A cluster admin edits a setting | deny | deny |
| A cluster admin runs a job | deny | deny |
| Argo CD pointed at an unmerged branch | deny | deny |
| Argo CD given a patch of its own | deny | deny |
| The policies moved, to prune them | deny | deny |
| Break-glass scales a deployment, and Argo CD undoes it | undone | undone |

15 of 15 as expected. The rules are in `deploy/k8s/policies` (decisions 95 and 97).
