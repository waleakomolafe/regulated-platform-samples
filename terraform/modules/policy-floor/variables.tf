variable "subscription_id" {
  description = "The subscription the floor lands in. The management-group assignment variant of this resource cannot represent audit mode (the provider ships no enforcement argument and the API default is to enforce), so a floor you can flip in code is a subscription-scoped one."
  type        = string

  validation {
    condition     = can(regex("^/subscriptions/", var.subscription_id))
    error_message = "subscription_id must be a subscription resource id"
  }
}

variable "enforce" {
  description = "Flip the floor from audit (DoNotEnforce) to refuse (Default). Default false, and flipping it is a change through the pull request, not a variable somebody edits on a Friday."
  type        = bool
  default     = false

  validation {
    condition     = can(tostring(var.enforce) == tostring(var.enforce))
    error_message = "enforce must be a bool"
  }
}

variable "legacy_exemption_expires" {
  description = "RFC3339 date the one legacy exemption dies. An exemption without an end date is a policy nobody believed in."
  type        = string

  validation {
    condition     = can(regex("^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z$", var.legacy_exemption_expires))
    error_message = "legacy_exemption_expires must be an RFC3339 date-time (e.g. 2027-06-30T00:00:00Z) - open-ended exemptions are refused"
  }
}
