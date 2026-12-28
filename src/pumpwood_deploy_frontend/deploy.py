"""Kubernetes deployment manifests for the Pumpwood Frontend microservice.

This module builds Secret, Deployment, and Service YAML files for
Pumpwood frontend containers. Manifests are registered with
``DeployPumpWood.add_microservice`` from ``pumpwood-deploy``.

Deploy ``PumpwoodFrontEndSecret`` once before any frontend. Add one
``PumpwoodFrontEndMicroservice`` per frontend image and route.
"""
import base64
from importlib import resources

from jinja2 import Template
from pumpwood_deploy.abc import BasePumpwoodDeployMicroservice
from pumpwood_deploy.type import (
    PumpwoodDeploy, PumpwoodDeploySecret, PumpwoodDeployDeployment)


secrets_tmp = resources.files('pumpwood_deploy_frontend')\
    .joinpath('resources/secrets.yml')\
    .read_text(encoding='utf-8')
deploy_app = resources.files('pumpwood_deploy_frontend')\
    .joinpath('resources/deploy__app.jinja')\
    .read_text(encoding='utf-8')


class PumpwoodFrontEndSecret(BasePumpwoodDeployMicroservice):
    """Deploy Kubernetes Secret shared by all Pumpwood frontend pods.

    The secret holds the base64-encoded password for the
    ``microservice--frontend`` service user. Frontend deployments
    reference this secret as ``pumpwood-frontend-react``.

    Example:
        ```python
        from pumpwood_deploy_frontend import PumpwoodFrontEndSecret

        deploy.add_microservice(
            PumpwoodFrontEndSecret(
                microservice_password=secrets["microservice--frontend"],
            ))
        ```
    """

    def __init__(self,
                 microservice_password: str = "microservice--frontend"):
        """Initialize Frontend secret deployment configuration.

        Args:
            microservice_password (str):
                Password for the ``microservice--frontend`` service
                user. Defaults to ``microservice--frontend``.
        """
        self._microservice_password = base64.b64encode(
            microservice_password.encode()).decode()

    def create_deployment_file(self) -> list[PumpwoodDeploy]:
        """Build Kubernetes manifests for Frontend secrets.

        Returns:
            list[PumpwoodDeploy]:
                Secret ``pumpwood_frontend__secrets``.
        """
        secrets_text_f = secrets_tmp.format(
            microservice_password=self._microservice_password)

        return [
            PumpwoodDeploySecret(
                name='pumpwood_frontend__secrets',
                content=secrets_text_f)
        ]


class PumpwoodFrontEndMicroservice(BasePumpwoodDeployMicroservice):
    """Deploy one Pumpwood frontend (Deployment and Service).

    Renders manifests for ``pumpwood-frontend-{frontend_name}``. Deploy
    ``PumpwoodFrontEndSecret`` before adding frontend manifests.

    Example:
        ```python
        import os
        from pumpwood_deploy_frontend import PumpwoodFrontEndMicroservice

        deploy.add_microservice(
            PumpwoodFrontEndMicroservice(
                version=os.getenv("PUMPWOOD_FRONTEND"),
                gateway_public_ip="https://pumpwood.example.com",
            ))
        ```
    """

    def __init__(self,
                 version: str,
                 gateway_public_ip: str,
                 env_vars: dict[str, str] = {},
                 frontend_name: str = "react",
                 frontend_route: str = "/gui/main/",
                 debug: str = "FALSE",
                 repository: str = "gcr.io/repositorio-geral-170012"):
        """Initialize Frontend deployment configuration.

        Deploy ``PumpwoodFrontEndSecret`` before frontend manifests.

        Args:
            version (str):
                Container image tag for ``pumpwood-frontend-{frontend_name}``.
            gateway_public_ip (str):
                Public URL or IP of the API gateway. Injected as
                ``NEXT_PUBLIC_APP_API_URL`` for browser requests.
            env_vars (dict[str, str]):
                Extra container environment variables.
            frontend_name (str):
                Suffix for image and Kubernetes resource names.
                Defaults to ``react``.
            frontend_route (str):
                Base URL path for the frontend application.
                Defaults to ``/gui/main/``.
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
        self.frontend_name = frontend_name
        self.frontend_route = frontend_route
        self.env_vars = env_vars

    def create_deployment_file(self) -> list[PumpwoodDeploy]:
        """Build Kubernetes manifests for one Pumpwood frontend.

        Returns:
            list[PumpwoodDeploy]:
                Deployment and Service ``pumpwood_frontend__deploy``.
        """
        deployment_text_f = Template(deploy_app).render(
            repository=self.repository,
            gateway_public_ip=self.gateway_public_ip,
            debug=self.debug,
            version=self.version,
            frontend_name=self.frontend_name,
            frontend_route=self.frontend_route,
            env_vars=self.env_vars)

        return [
            PumpwoodDeployDeployment(
                name='pumpwood_frontend__deploy',
                content=deployment_text_f),
        ]