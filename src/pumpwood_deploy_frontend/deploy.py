"""Kubernetes deployment manifests for the Pumpwood Frontend microservice.

This module builds Secret, Deployment, and Service YAML files for
``pumpwood-frontend-react``. Manifests are registered with
``DeployPumpWood.add_microservice`` from ``pumpwood-deploy``.
"""
import base64
from importlib import resources
from pumpwood_deploy.abc import BasePumpwoodDeployMicroservice
from pumpwood_deploy.type import (
    PumpwoodDeploy, PumpwoodDeploySecret, PumpwoodDeployDeployment)


secrets_tmp = resources.files('pumpwood_deploy_frontend')\
    .joinpath('resources/secrets.yml')\
    .read_text(encoding='utf-8')
deploy_app = resources.files('pumpwood_deploy_frontend')\
    .joinpath('resources/deploy__app.yml')\
    .read_text(encoding='utf-8')


class PumpwoodFrontEndMicroservice(BasePumpwoodDeployMicroservice):
    """Deploy Kubernetes manifests for the Pumpwood Frontend microservice.

    The React frontend exposes the main Pumpwood UI. It registers with
    the platform using the ``microservice--frontend`` service user and
    reads the public API gateway URL from ``gateway_public_ip``.

    The deploy class renders two manifests: frontend secrets and the
    application (``pumpwood-frontend-react`` Deployment and Service).

    Example:
        ```python
        import os
        from pumpwood_deploy.deploy import DeployPumpWood
        from pumpwood_deploy_frontend import PumpwoodFrontEndMicroservice

        deploy.add_microservice(
            PumpwoodFrontEndMicroservice(
                version=os.getenv("PUMPWOOD_FRONTEND"),
                gateway_public_ip="https://pumpwood.example.com",
                microservice_password=secrets["microservice--frontend"],
            ))
        ```
    """

    def __init__(self,
                 version: str,
                 gateway_public_ip: str,
                 microservice_password: str = "microservice--frontend",
                 debug: str = "FALSE",
                 repository: str = "gcr.io/repositorio-geral-170012"):
        """Initialize Frontend deployment configuration.

        Args:
            version (str):
                Container image tag for ``pumpwood-frontend-react``.
            gateway_public_ip (str):
                Public URL or IP of the API gateway. Injected as
                ``NEXT_PUBLIC_APP_API_URL`` for browser requests.
            microservice_password (str):
                Password for the ``microservice--frontend`` service
                user. Defaults to ``microservice--frontend``.
            debug (str):
                Debug flag for the frontend. Accepts ``TRUE`` or
                ``FALSE``. Defaults to ``FALSE``.
            repository (str):
                Docker registry for the frontend image. Defaults to
                ``gcr.io/repositorio-geral-170012``.
        """
        self.repository = repository.rstrip("/")
        self.version = version
        self.gateway_public_ip = gateway_public_ip
        self.debug = debug
        self._microservice_password = base64.b64encode(
            microservice_password.encode()).decode()

    def create_deployment_file(self) -> list[PumpwoodDeploy]:
        """Build Kubernetes manifests for Pumpwood Frontend.

        Returns:
            list[PumpwoodDeploy]:
                Secret ``pumpwood_frontend__secrets`` and application
                deploy ``pumpwood_frontend__deploy``.
        """
        deployment_text_f = deploy_app.format(
            repository=self.repository,
            gateway_public_ip=self.gateway_public_ip,
            debug=self.debug,
            version=self.version)
        secrets_text_f = secrets_tmp.format(
            microservice_password=self._microservice_password)

        return [
            PumpwoodDeploySecret(
                name='pumpwood_frontend__secrets',
                content=secrets_text_f),
            PumpwoodDeployDeployment(
                name='pumpwood_frontend__deploy',
                content=deployment_text_f),
        ]
