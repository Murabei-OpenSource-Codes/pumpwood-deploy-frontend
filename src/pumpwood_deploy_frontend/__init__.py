"""Kubernetes deployment package for the Pumpwood Frontend microservice.

Use ``PumpwoodFrontEndMicroservice`` with ``DeployPumpWood`` from
``pumpwood-deploy`` to generate and apply frontend manifests.

Example:
    ```python
    from pumpwood_deploy_frontend import PumpwoodFrontEndMicroservice

    frontend = PumpwoodFrontEndMicroservice(
        version="1.0",
        gateway_public_ip="https://pumpwood.example.com",
    )
    deploy.add_microservice(frontend)
    ```

Deploy after API gateway / ingress and auth are available. The frontend
reads the public gateway URL and registers routes using the
``microservice--frontend`` service user.
"""
from .deploy import PumpwoodFrontEndMicroservice

__all__ = [
    PumpwoodFrontEndMicroservice
]
