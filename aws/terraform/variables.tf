variable "external_id" {
  description = "External ID shown in WeWatch under Integrations -> AWS -> Add Connection."
  type        = string

  validation {
    condition     = length(var.external_id) >= 2 && length(var.external_id) <= 1224 && can(regex("^[A-Za-z0-9_+=,.@:/-]+$", var.external_id))
    error_message = "external_id must be the external ID shown in WeWatch."
  }
}

variable "attach_deny_policy" {
  description = "Attach WeWatchDenyDataAndSecrets, which blocks reading your data and secrets. Recommended; has no impact on WeWatch features."
  type        = bool
  default     = true
}

variable "tags" {
  description = "Extra tags for the role."
  type        = map(string)
  default     = {}
}
