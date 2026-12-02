# WeWatch permissions

Everything WeWatch can access in the tools you connect, published so you can review each permission
before you grant it and see every change afterwards.

| Integration | What WeWatch gets | Current version | Details |
|---|---|---|---|
| AWS | A read-only IAM role in your account, with an optional deny policy that blocks your data and secrets | [`aws/VERSION`](aws/VERSION) | [`aws/`](aws/) |

All changes are listed in [`CHANGELOG.md`](CHANGELOG.md), tagged by integration.

## Versioning

Each integration is versioned separately with [semantic versioning](https://semver.org/) and tagged
`<integration>-v<version>`, for example `aws-v1.0.0`. Compare any two tags on GitHub to see the exact diff.

- **Major:** you must update what you granted for WeWatch to keep working.
- **Minor:** a new optional permission. What you already granted keeps working.
- **Patch:** documentation or clarifications only. No permission changes.

WeWatch will never require a new permission without a new version and a changelog entry here.

## Docs

- AWS: https://docs.wewatchai.com/integrations/aws-permissions
- Trust Center: https://trust.wewatchai.com

## Contact

Security questions or reports: security@wewatchai.com
