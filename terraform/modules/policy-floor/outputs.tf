output "assignment_ids" {
  description = "The floor's assignment ids, for evidence linking in change records and for the enforcement flip's diff."
  value = {
    storage_shared_key     = azurerm_subscription_policy_assignment.storage_shared_key.id
    storage_public_network = azurerm_subscription_policy_assignment.storage_public_network.id
  }
}

output "enforcement_mode" {
  description = "The mode the floor is in. 'DoNotEnforce' is audit - the intended state until the enforcement decision's date passes (see DR-0008)."
  value       = var.enforce ? "Default (refuse)" : "DoNotEnforce (audit)"
}
