variable "name" {
  description = "A described variable long enough to satisfy the rule."
  type        = string

  validation {
    condition     = length(var.name) > 0
    error_message = "name must not be empty"
  }
}
