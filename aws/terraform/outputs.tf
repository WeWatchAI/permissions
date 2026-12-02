output "role_arn" {
  description = "Paste this into WeWatch to verify the connection."
  value       = aws_iam_role.wewatch.arn
}

output "role_name" {
  description = "Name of the role (always WeWatchAccessRole)."
  value       = aws_iam_role.wewatch.name
}

output "deny_policy_attached" {
  description = "Whether WeWatchDenyDataAndSecrets was attached."
  value       = var.attach_deny_policy
}

output "permissions_version" {
  description = "Version of github.com/WeWatchAI/permissions this module deploys."
  value       = local.version
}
