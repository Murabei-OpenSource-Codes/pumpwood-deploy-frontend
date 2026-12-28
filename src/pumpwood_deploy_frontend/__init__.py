"""Kubernetes deployment package for the Pumpwood Frontend microservice.

Use ``PumpwoodFrontEndSecret`` and ``PumpwoodFrontEndMicroservice`` with
``DeployPumpWood`` from ``pumpwood-deploy`` to generate and apply
frontend manifests.

Example:
    ```python
    from pumpwood_deploy_frontend import (
        PumpwoodFrontEndMicroservice, PumpwoodFrontEndSecret)

    deploy.add_microservice(
        PumpwoodFrontEndSecret(
            microservice_password=secrets["microservice--frontend"]))
    deploy.add_microservice(
        PumpwoodFrontEndMicroservice(
            version="1.0",
            gateway_public_ip="https://pumpwood.example.com",
        ))
    ```

Deploy the secret once, then one microservice per frontend. Deploy after
API gateway / ingress and auth are available.
"""
from .deploy import PumpwoodFrontEndMicroservice, PumpwoodFrontEndSecret

__all__ = [
    PumpwoodFrontEndMicroservice,
    PumpwoodFrontEndSecret,
]
