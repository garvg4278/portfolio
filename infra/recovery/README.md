# Release recovery lab

This is a Terraform design exercise for a private AWS S3 release archive. The public portfolio runs on Cloudflare Pages. No AWS credentials or deployment are required for the tests.

## Scenario

A release overwrites a known good build. The design assumes that a release process writes a verified bundle to the same key, `releases/portfolio.zip`, and records its S3 version ID and a SHA-256 digest in an independent release log. The module models the bucket policies and retention only.

- Block public access, require default server-side encryption and leave forced deletion disabled.
- Preserve earlier versions for 30 days by default. Validate the configured window between 7 and 90 whole days.
- Expire only previous versions under `releases/`. Abort incomplete multipart uploads after a day.

## Exercise

Use Terraform 1.12.2 from this directory. Initialization downloads the provider pinned in the lock file. The four test runs use a mocked provider and plan mode only.

```sh
terraform fmt -check
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

The assertions check access controls, encryption, versioning, customized retention and invalid inputs. They cannot establish real AWS permissions, object retrievability, recovery time or cost.

## Recovery procedure to test in a future sandbox

1. Identify the prior known-good commit in the independent release log.
2. Retrieve its exact version into a separate staging directory. Reject it if the digest or embedded revision differs.
3. Serve the staged files locally and run the [browser smoke test](../../scripts/qa-release.py) against that URL.
4. After review, promote the verified bundle as a new version. Retain the failed version for diagnosis.

Production recovery uses the [Cloudflare runbook](../../docs/DEPLOYMENT.md).
