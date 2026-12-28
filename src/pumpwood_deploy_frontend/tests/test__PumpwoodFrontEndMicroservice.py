"""Tests for Frontend deployment manifests."""
import unittest
from pumpwood_deploy.type import (
    PumpwoodDeployDeployment, PumpwoodDeploySecret)
from pumpwood_deploy_frontend.deploy import (
    PumpwoodFrontEndMicroservice, PumpwoodFrontEndSecret)


class TestPumpwoodFrontEndSecret(unittest.TestCase):
    """Validate generated frontend Kubernetes secret manifests."""

    def test__create_secret(self):
        """Ensure secret manifest is generated."""
        deploy_obj = PumpwoodFrontEndSecret(microservice_password="xxxx")
        results = deploy_obj.create_deployment_file()
        self.assertEqual(len(results), 1)
        self.assertIsInstance(results[0], PumpwoodDeploySecret)
        self.assertEqual(results[0].name, 'pumpwood_frontend__secrets')
        self.assertIn('apiVersion', results[0].content)
        self.assertIn('pumpwood-frontend-react', results[0].content)


class TestPumpwoodFrontEndMicroservice(unittest.TestCase):
    """Validate generated frontend Deployment and Service manifests."""

    def test__create_deployment(self):
        """Ensure app deploy manifest is generated."""
        deploy_obj = PumpwoodFrontEndMicroservice(
            version="xxxx",
            gateway_public_ip="https://example.com")
        results = deploy_obj.create_deployment_file()
        self.assertEqual(len(results), 1)
        self.assertIsInstance(results[0], PumpwoodDeployDeployment)
        self.assertEqual(results[0].name, 'pumpwood_frontend__deploy')
        item = results[0]
        self.assertTrue(hasattr(item, 'content'))
        self.assertTrue(len(item.content) > 0)
        self.assertIn('apiVersion', item.content)
        self.assertIn('pumpwood-frontend-react', item.content)