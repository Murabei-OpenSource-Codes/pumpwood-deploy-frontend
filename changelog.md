# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.0.2] - 2026-12-28

### Added

- ``PumpwoodFrontEndSecret`` — deploy shared Secret ``pumpwood-frontend-react``.
- ``frontend_name``, ``frontend_route``, and ``env_vars`` on
  ``PumpwoodFrontEndMicroservice``.
- Jinja manifest ``deploy__app.jinja``; direct ``jinja2`` dependency.

### Changed

- **Breaking:** ``microservice_password`` removed from
  ``PumpwoodFrontEndMicroservice``; register ``PumpwoodFrontEndSecret`` once
  per cluster instead.
- Deployment and Service names use ``pumpwood-frontend-{frontend_name}``;
  all frontends still read ``MICROSERVICE_PASSWORD`` from the same Secret.

## [0.0.1] - 2026-06-16

### Added

- Initial ``pumpwood-deploy-frontend`` package: ``PumpwoodFrontEndMicroservice``
  with secrets and ``pumpwood-frontend-react`` Deployment/Service manifests.
- Unit tests and README quick start for ``DeployPumpWood`` integration.