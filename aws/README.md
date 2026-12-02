# AWS

WeWatch reads your AWS account through an IAM role you create, named `WeWatchAccessRole`.

| Part | File | Required |
|---|---|---|
| Trust policy: only WeWatch's customer-access roles can assume the role, with your external ID | [`policies/trust-policy.json`](policies/trust-policy.json) | Yes |
| AWS managed policy `ReadOnlyAccess` | [`policies/managed-policies.json`](policies/managed-policies.json) | Yes |
| Inline deny policy `WeWatchDenyDataAndSecrets`: blocks reading your data and secrets | [`policies/deny-policy.json`](policies/deny-policy.json) | Optional, recommended |

The role is **read-only**. It can't create, modify, delete, start or stop anything in your account.
Why each permission exists: [`PERMISSIONS.md`](PERMISSIONS.md).

You need your **external ID** for every option below. WeWatch shows it under
**Integrations → AWS → Add Connection**. The role must be named exactly `WeWatchAccessRole`.

## Option 1: AWS console

1. In IAM, choose **Roles → Create role → Custom trust policy**, paste
   [`policies/trust-policy.json`](policies/trust-policy.json) and replace `<YOUR_EXTERNAL_ID>`.
2. Attach the AWS managed policy `ReadOnlyAccess`. Set **Filter by Type** to
   **AWS managed - job function** to find it.
3. Name the role `WeWatchAccessRole` and create it.
4. Optional, recommended: open the role, choose **Add permissions → Create inline policy → JSON**,
   paste [`policies/deny-policy.json`](policies/deny-policy.json), and name it exactly
   `WeWatchDenyDataAndSecrets`.
5. Paste the role ARN into WeWatch and choose **Verify**.

## Option 2: CloudFormation

Template: [`cloudformation/wewatch-role.yaml`](cloudformation/wewatch-role.yaml)

```sh
aws cloudformation deploy \
  --stack-name WeWatch-Access \
  --template-file cloudformation/wewatch-role.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides ExternalId=<YOUR_EXTERNAL_ID>
```

The deny policy is attached by default. To leave it out, add `AttachDenyPolicy=false`.
The stack output `RoleArn` is the ARN to paste into WeWatch.

## Option 3: Terraform

Module: [`terraform/`](terraform/)

```hcl
module "wewatch" {
  source = "git::https://github.com/WeWatchAI/permissions.git//aws/terraform?ref=aws-v1.0.0"

  external_id = "<YOUR_EXTERNAL_ID>"

  # Optional
  # attach_deny_policy = true   # default
  # tags               = { team = "platform" }
}

output "wewatch_role_arn" {
  value = module.wewatch.role_arn
}
```

The module reads the policy JSON straight from [`policies/`](policies/), so what it creates is exactly
what this repository publishes. Pin `ref` to a tag so upgrades are deliberate.

## After creating the role

- WeWatch shows **Data & secret access blocked ✓** once it detects `WeWatchDenyDataAndSecrets`.
- Every call WeWatch makes appears in your CloudTrail under `WeWatchAccessRole`, with session names
  starting `wewatch-`.
- The CloudFormation and Terraform options tag the role with `wewatch:permissions-version`, so you can
  see which version you deployed.
- To revoke access, delete the role (or the stack). Access ends immediately.
