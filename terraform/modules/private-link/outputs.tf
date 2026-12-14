output "private_endpoint_id" {
  description = "The endpoint resource id, for evidence linking in change records."
  value       = azurerm_private_endpoint.this.id
}

output "network_interface_ids" {
  description = "NIC(s) the endpoint created - where the private IP actually lives."
  value       = tolist(azurerm_private_endpoint.this.network_interface)
}

output "private_ip_address" {
  description = "The IP that privatelink DNS must answer with. A consumer resolving the account name and getting anything else means the road is broken somewhere upstream of them."
  value       = data.azurerm_network_interface.primary.private_ip_address
}
