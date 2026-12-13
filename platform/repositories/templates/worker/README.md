# worker

A background worker that reads messages from a queue or a topic and has no public HTTP endpoint,
deployed as a container to the team's Kubernetes namespace.

Generic example of an organization's template repository, used by ADAP's simulation and tests.
A real organization keeps its own `template-worker` repository, marked as template on GitHub.

## What a new repository gets

- `.github/workflows/ci.yaml`: lint, tests and a container build on every pull request.
- `.github/workflows/cd.yaml`: on `main`, builds and pushes the image. It signs in to Azure with
  the identity in the `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`
  variables of the repository's `production` environment, set by whoever operates the platform.

## What the team fills in

The message handler, its tests and the `Dockerfile`.
