# The road to a private-only storage account.
#
# secure-storage (v0.1) makes the account unreachable from the public
# network by construction. This module is the other half of that
# decision: a private endpoint plus its DNS registration, created as ONE
# resource graph, because the endpoint whose DNS registration lives in
# somebody's backlog is the classic configured-but-unreachable failure.

resource "azurerm_private_endpoint" "this" {
  name                = "pe-${var.storage_account_name}"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = var.subnet_id

  private_service_connection {
    name                           = "psc-${var.storage_account_name}"
    private_connection_resource_id = var.storage_account_id
    subresource_names              = ["blob"]
    is_manual_connection           = false
  }

  # Not optional, not a separate resource, not a follow-up ticket.
  private_dns_zone_group {
    name                 = "pdnszg-${var.storage_account_name}"
    private_dns_zone_ids = var.private_dns_zone_ids
  }

  tags = {
    owner               = var.owner
    cost_centre         = var.cost_centre
    data_classification = var.data_classification
    reachable_via       = "private-endpoint-only"
  }

  lifecycle {
    precondition {
      condition     = try(split("/", var.storage_account_id)[8], "") == var.storage_account_name
      error_message = "storage_account_id and storage_account_name disagree - the road would be built to a different door than the one named"
    }
  }
}

# The runbook's verification artifact: the IP a consumer's DNS answer
# must match. Reading it from the NIC because the endpoint resource
# itself does not export it.
data "azurerm_network_interface" "primary" {
  name                = basename(tolist(azurerm_private_endpoint.this.network_interface)[0])
  resource_group_name = var.resource_group_name
}
