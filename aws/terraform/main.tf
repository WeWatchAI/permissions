# Creates WeWatchAccessRole from the policy files in ../policies, so the role
# is exactly what github.com/WeWatchAI/permissions publishes.

locals {
  # WeWatch looks the role up by this name; it isn't configurable.
  role_name = "WeWatchAccessRole"
  version   = trimspace(file("${path.module}/../VERSION"))

  trust_policy = replace(
    file("${path.module}/../policies/trust-policy.json"),
    "<YOUR_EXTERNAL_ID>",
    var.external_id,
  )
}

data "aws_partition" "current" {}

resource "aws_iam_role" "wewatch" {
  name                 = local.role_name
  description          = "Read-only access for WeWatch (https://github.com/WeWatchAI/permissions)"
  assume_role_policy   = local.trust_policy
  max_session_duration = 3600

  tags = merge(var.tags, {
    "wewatch:permissions-version" = local.version
  })
}

resource "aws_iam_role_policy_attachment" "read_only" {
  role       = aws_iam_role.wewatch.name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/ReadOnlyAccess"
}

resource "aws_iam_role_policy" "deny_data_and_secrets" {
  count = var.attach_deny_policy ? 1 : 0

  # WeWatch checks for this exact name.
  name   = "WeWatchDenyDataAndSecrets"
  role   = aws_iam_role.wewatch.id
  policy = file("${path.module}/../policies/deny-policy.json")
}
