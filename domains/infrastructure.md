# infrastructure

Build and runtime infrastructure: containers, cloud platforms, and CI/CD.

## Detection signals

- `Dockerfile`, `docker-compose.yml`, or `Containerfile`
- Kubernetes manifests, Helm charts, Kustomize, operators
- Terraform/OpenTofu/Pulumi/CloudFormation/Bicep
- `.github/workflows`, `.gitlab-ci.yml`, `Jenkinsfile`, Argo/Flux configs

## Stack quick-map

- `Dockerfile` present → containers-k8s, supply-chain
- Kubernetes manifests/Helm → containers-k8s, cloud-network, sre-incidents, authorization-access-control
- IaC present → deployment-release, cloud-network
- CI config present → cicd-pipeline-security, supply-chain
- Kubernetes manifests, Helm, or host provisioning present → hardening-benchmarks
- Any deployable → observability
- Secrets referenced in manifests or IaC → secrets-crypto
- CI test gates present → testing-strategy
- MTA, relay, or mail-forwarding config present → email-security
- Edge proxy, WAF, or API gateway config present → web-api-security
- Shared clusters or per-tenant isolation → multi-tenancy
