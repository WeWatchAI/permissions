# AWS permissions

Every permission in the WeWatch role, and why it's there.

## Trust policy

[`policies/trust-policy.json`](policies/trust-policy.json)

| Element | Value | Why |
|---|---|---|
| `Principal` | `arn:aws:iam::298166646254:root` | WeWatch's AWS account, the only account that can assume the role |
| `Action` | `sts:AssumeRole` | Lets WeWatch get short-lived credentials for the role |
| `Condition` | `sts:ExternalId` = your external ID | Unique to your organization. Prevents the confused-deputy problem: another WeWatch customer can't trick WeWatch into using your role |
| `Condition` | `aws:PrincipalArn` like `arn:aws:iam::298166646254:role/wewatch-customer-access-*` | Only WeWatch's dedicated customer-access roles can assume your role. Any other user or role in WeWatch's account is refused, even with the right external ID |

The trust policy names WeWatch's account and then narrows it with `aws:PrincipalArn`, instead of listing
role ARNs as principals. AWS pins an ARN principal to the role's internal ID, so if WeWatch recreated a role,
your trust policy would silently stop working. The prefix condition survives that and still refuses every
other identity.

## Managed policy: `ReadOnlyAccess`

[`policies/managed-policies.json`](policies/managed-policies.json) ·
[AWS reference](https://docs.aws.amazon.com/aws-managed-policy/latest/reference/ReadOnlyAccess.html)

An AWS-maintained policy that grants read-only (`Describe*`, `List*`, `Get*`) access across AWS
services. It grants no write actions.

What WeWatch uses it for:

| Use | Examples |
|---|---|
| **Topology:** mapping your resources and how they connect | EC2, ECS, EKS, Lambda, RDS, DynamoDB, S3, SQS, SNS, API Gateway, ELB, VPC, IAM, Route 53, CloudFront (describe and list only) |
| **Investigations:** finding the cause of an alert or incident | CloudWatch metrics and alarms, CloudWatch Logs queries, CloudTrail event lookups, X-Ray traces |
| **Configuration checks:** spotting misconfigurations | Function, task, cluster, load balancer and database configuration |

Why WeWatch uses this AWS-maintained policy instead of a custom list: AWS keeps it current as services
add new read APIs, so WeWatch's coverage doesn't break silently.

Because `ReadOnlyAccess` also allows some reads of your **data** (not just configuration), we publish
the optional deny policy below.

## Optional inline policy: `WeWatchDenyDataAndSecrets`

[`policies/deny-policy.json`](policies/deny-policy.json)

Blocks reading your data and secrets, even though `ReadOnlyAccess` would allow it.
**Adding it has no impact on WeWatch: WeWatch doesn't use any of these APIs.**

### `DenySecrets`

| Action | Blocks |
|---|---|
| `secretsmanager:GetSecretValue` | Secret values. Secret metadata (names, rotation dates) stays readable |
| `kms:Decrypt` | Decrypting anything with your KMS keys |
| `ssm:GetParameter`, `ssm:GetParameters`, `ssm:GetParametersByPath` | Parameter Store values, including SecureStrings |
| `ssm:GetParameterHistory` | Past Parameter Store values |
| `ec2:GetPasswordData` | Windows instance administrator passwords |
| `iam:PassRole` | Handing your roles to other AWS services. `ReadOnlyAccess` doesn't grant this; it's denied as defense in depth |

### `DenyDataPlaneReads`

| Action | Blocks |
|---|---|
| `s3:GetObject*` | Contents, tags, attributes, ACLs and torrents of S3 objects. Bucket configuration and object listing stay readable |
| `dynamodb:GetItem`, `dynamodb:BatchGetItem`, `dynamodb:Query`, `dynamodb:Scan` | Items in your tables. Table configuration and metrics stay readable |
| `kinesis:GetRecords` | Records in your streams |
| `sqs:ReceiveMessage` | Messages in your queues. Queue attributes and depth stay readable |
| `athena:GetQueryResults` | Results of Athena queries |
| `rds-data:*` | Running SQL against Aurora through the Data API |
| `lambda:GetFunction` | Function code (the response includes a code download link). `lambda:GetFunctionConfiguration` stays allowed |

## Scoping down further

You can attach your own `Deny` statements to the role. Explicit denies always win. If you remove
access WeWatch needs, the affected feature stops working for that account. The rest of WeWatch keeps working.

## Future permissions

Any future feature that needs access beyond this role will be **opt-in**, scoped as narrowly as possible,
released as a new minor version, and described in [`CHANGELOG.md`](../CHANGELOG.md).
