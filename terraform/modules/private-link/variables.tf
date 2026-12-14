variable "storage_account_name" {
  description = "The private-only storage account this endpoint opens a road to (from terraform/modules/secure-storage)."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9]{3,24}$", var.storage_account_name))
    error_message = "storage account name must be 3-24 lowercase alphanumeric characters"
  }
}

variable "storage_account_id" {
  description = "Resource ID of the storage account. The endpoint is meaningless pointed at anything else."
  type        = string

  validation {
    condition     = can(regex("/providers/Microsoft\\.Storage/storageAccounts/", var.storage_account_id))
    error_message = "storage_account_id must be a storage account resource id"
  }
}

variable "resource_group_name" {
  description = "Resource group for the private endpoint. Usually the network-spoke group, not the storage one."
  type        = string
}

variable "location" {
  description = "Azure region. Must be the region of the subnet."
  type        = string
}

variable "subnet_id" {
  description = "Subnet that hosts the endpoint. Must already deny default egress (DR-0004); this module does not relax anything it finds."
  type        = string

  validation {
    condition     = can(regex("/subnets/", var.subnet_id))
    error_message = "subnet_id must be a subnet resource id"
  }
}

variable "private_dns_zone_ids" {
  description = "IDs of the privatelink.blob.core.windows.net zone(s). Registration into the zone is what makes the account resolvable; the module refuses any zone that is not the blob one."
  type        = list(string)

  validation {
    condition     = length(var.private_dns_zone_ids) > 0
    error_message = "at least one private DNS zone id is required - an endpoint without DNS registration is configured-but-unreachable"
  }

  validation {
    condition = alltrue([
      for z in var.private_dns_zone_ids :
      can(regex("privatelink\\.blob\\.core\\.windows\\.net$", z))
    ])
    error_message = "every zone id must be a privatelink.blob.core.windows.net zone - this module serves the blob subresource only"
  }
}

variable "owner" {
  description = "Accountable team or person. Same law as the storage module: an unowned resource does not pass change review."
  type        = string

  validation {
    condition     = length(var.owner) > 0
    error_message = "owner tag is mandatory"
  }
}

variable "cost_centre" {
  description = "Cost centre code for showback/chargeback."
  type        = string

  validation {
    condition     = can(regex("^CC-[0-9]{3,6}$", var.cost_centre))
    error_message = "cost_centre must match CC-<digits> (e.g. CC-4471)"
  }
}

variable "data_classification" {
  description = "Classification from the data policy. The road inherits the classification of what it reaches."
  type        = string

  validation {
    condition     = contains(["public", "internal", "confidential", "restricted"], var.data_classification)
    error_message = "data_classification must be one of: public, internal, confidential, restricted"
  }
}
