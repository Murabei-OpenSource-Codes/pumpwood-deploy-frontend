# pumpwood-deploy-frontend

Satellite deploy package for **Pumpwood Frontend** containers on Kubernetes.
It renders Secret and Deployment/Service manifests and applies them through
[`pumpwood-deploy`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy).

Developed by [Murabei Data Science](https://murabei.com). BSD-3-Clause.

<p align="center" width="60%">
  <img src="static_doc/sitelogo-horizontal.png" /> <br>

  <a href="https://en.wikipedia.org/wiki/Cecropia">
    Pumpwood is a native Brazilian tree
  </a> with a symbiotic relation to ants (Murabei)
</p>

---

## Objective and motivation

This library turns deploy-script parameters into Kubernetes YAML for Pumpwood
UI images. Operators register one shared frontend microservice secret, then
add one or more frontends (image tag, public API URL, route path) without
forking manifest templates.

### Why this exists

Pumpwood frontends were bundled inside the monolithic ``pumpwood-deploy``
tree. Extracting them keeps image tags and routes configurable per project
while reusing the same orchestrator, Kong proxy, and auth stack.

### How it is used

A deploy project constructs ``DeployPumpWood``, registers
``PumpwoodFrontEndSecret`` once, then registers each
``PumpwoodFrontEndMicroservice``. Generated files are applied with the same
flow as other Pumpwood microservice packages.

### Scope

Owned: frontend Secret template, Jinja Deployment/Service, Python deploy
classes. Out of scope: ingress, auth, API gateway (separate deploy packages).

---

## What it deploys

| Class | Manifest name | Kubernetes resources |
|-------|---------------|----------------------|
| ``PumpwoodFrontEndSecret`` | ``pumpwood_frontend__secrets`` | Secret ``pumpwood-frontend-react`` (shared) |
| ``PumpwoodFrontEndMicroservice`` | ``pumpwood_frontend__deploy`` | Deployment + Service ``pumpwood-frontend-{frontend_name}`` |

Default ``frontend_name="react"`` matches the historical
``pumpwood-frontend-react`` image and resource names. Every pod receives
``FRONTEND_NAME``, ``FRONTEND_ROUTE``, gateway URLs, and
``MICROSERVICE_PASSWORD`` from the shared Secret.

```mermaid
flowchart LR
    subgraph pkg [pumpwood-deploy-frontend]
        SEC[PumpwoodFrontEndSecret]
        A[PumpwoodFrontEndMicroservice]
    end
    subgraph core [pumpwood-deploy]
        B[DeployPumpWood]
    end
    subgraph cluster [Cluster]
        S[pumpwood-frontend-react Secret]
        APP["pumpwood-frontend-{frontend_name}"]
        LB[load-balancer / Kong]
    end
    SEC --> B
    A --> B
    B --> S
    B --> APP
    APP --> LB
```

---

## Prerequisites

This package does **not** stand alone. Before frontend pods can start,
the cluster should already provide:

| Resource | Provided by |
|----------|-------------|
| API gateway / ingress | [`pumpwood-deploy-ingress-api-gateway`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-ingress-api-gateway) or AWS ALB |
| Internal REST proxy | Kong ``load-balancer`` service (port 8000) |
| Auth (typical) | [`pumpwood-deploy-auth`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-auth) |

The pod sets:

- ``NEXT_PUBLIC_APP_API_URL`` from ``gateway_public_ip`` (public URL)
- ``API_URL`` to ``http://load-balancer:8000/rest`` (in-cluster Kong)

No Postgres or storage ConfigMap is required for the frontend pod.

---

## Installation

```bash
pip install pumpwood-deploy-frontend
```

Requires ``pumpwood-deploy`` and ``jinja2`` (declared as package dependencies).

---

## Quick start

```python
import os
import simplejson as json
from dotenv import load_dotenv
from pumpwood_deploy.deploy import DeployPumpWood
from pumpwood_deploy_frontend import (
    PumpwoodFrontEndMicroservice, PumpwoodFrontEndSecret)

with open("secrets/production.json", "r") as file:
    secrets = json.loads(file.read())
load_dotenv()

deploy = DeployPumpWood(
    model_user_password=secrets["microservices--model"],
    rabbitmq_secret=secrets["rabbitmq_secret"],
    hash_salt=secrets["hash_salt"],
    k8_provider="aws",
    k8_deploy_args={
        "region": "us-east-1",
        "cluster_name": "my-cluster",
    },
    k8_namespace="pumpwood",
)

deploy.add_microservice(
    PumpwoodFrontEndSecret(
        microservice_password=secrets["microservice--frontend"]))
deploy.add_microservice(
    PumpwoodFrontEndMicroservice(
        version=os.getenv("PUMPWOOD_FRONTEND"),
        gateway_public_ip="https://pumpwood.example.com",
        repository="my-registry.example.com",
        frontend_name="react",
        frontend_route="/gui/main/",
        debug="FALSE",
    ))

deploy.create_deploy_files()
deploy.deploy_microservices()
```

### Deploy-time environment variables

```bash
PUMPWOOD_FRONTEND=2.1.0
```

If the rendered manifest matches what is already on the cluster, `kubectl
apply` produces no changes — safe for rolling image updates.

---

## Configuration reference

### ``PumpwoodFrontEndSecret``

| Parameter | Default | Description |
|-----------|---------|-------------|
| ``microservice_password`` | ``microservice--frontend`` | Password for the ``microservice--frontend`` service user (stored base64 in the Secret). |

### ``PumpwoodFrontEndMicroservice`` — required

| Parameter | Description |
|-----------|-------------|
| ``version`` | Image tag for ``pumpwood-frontend-{frontend_name}`` |
| ``gateway_public_ip`` | Public URL or IP for ``NEXT_PUBLIC_APP_API_URL`` |

### ``PumpwoodFrontEndMicroservice`` — optional

| Parameter | Default | Description |
|-----------|---------|-------------|
| ``frontend_name`` | ``react`` | Suffix for image and Kubernetes resource names |
| ``frontend_route`` | ``/gui/main/`` | Base path injected as ``FRONTEND_ROUTE`` |
| ``env_vars`` | ``{}`` | Extra container environment variables |
| ``debug`` | ``FALSE`` | Debug flag (``TRUE`` / ``FALSE``) |
| ``repository`` | GCR default | Docker registry hosting frontend images |

Register multiple ``PumpwoodFrontEndMicroservice`` instances with different
``frontend_name`` / ``frontend_route`` values; use a single
``PumpwoodFrontEndSecret``.

---

## Migration note

**Imports** — monolithic package to satellite:

```python
# Before
from pumpwood_deploy.microservices.frontend.deploy import (
    PumpwoodFrontEndMicroservice)

# After
from pumpwood_deploy_frontend import (
    PumpwoodFrontEndMicroservice, PumpwoodFrontEndSecret)
```

**Secrets (0.0.2+)** — stop passing ``microservice_password`` into
``PumpwoodFrontEndMicroservice``. Register ``PumpwoodFrontEndSecret`` once,
then add each frontend microservice as in the quick start.

---

## Related packages

| Package | Role |
|---------|------|
| [`pumpwood-deploy`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy) | Orchestrator, Kong, RabbitMQ |
| [`pumpwood-deploy-auth`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-auth) | Authorization microservice |
| [`pumpwood-deploy-ingress-api-gateway`](https://github.com/Murabei-OpenSource-Codes/pumpwood-deploy-ingress-api-gateway) | NGINX API gateway |

---

## Development

```bash
pip install -e ../pumpwood-deploy
pip install -e .

PYTHONPATH="src:../pumpwood-deploy/src" \
  python3 -m unittest discover \
  -s src/pumpwood_deploy_frontend/tests -p "test_*.py" -v

ruff check src/
```

---

## License

BSD-3-Clause — see [LICENSE](LICENSE).