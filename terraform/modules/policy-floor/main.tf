# The policy floor: what the estate detects, the platform now also refuses.
#
# The modules prevent at creation time, the queries detect after the
# fact. Neither refuses a change made outside them. The floor is the
# third layer: the two Azure built-ins, assigned at subscription
# scope, auditing first. The reasoning is docs/decisions/0008.

# DR-0001. Detected by queries/kql/storage-shared-key-enabled.kql.
resource "azurerm_subscription_policy_assignment" "storage_shared_key" {
  name                 = "floor-storage-shared-key"
  policy_definition_id = "/providers/Microsoft.Authorization/policyDefinitions/8c6a50c6-9ffd-4ae7-986f-5fa6111f9a54"
  subscription_id      = var.subscription_id
  display_name         = "Floor: storage refuses shared keys"
  description          = "Audit assignment of the shared-key built-in. The module builds accounts without keys; the floor catches everything that did not come from the module."
  # the provider argument is `enforce` and its DEFAULT is true (refuse);
  # audit mode must be explicit or the floor ships enforcing
  enforce = var.enforce
}

# DR-0004. Detected by queries/kql/storage-public-network-access.kql.
resource "azurerm_subscription_policy_assignment" "storage_public_network" {
  name                 = "floor-storage-public-network"
  policy_definition_id = "/providers/Microsoft.Authorization/policyDefinitions/b2982f36-99f2-4db5-8eff-283140c09693"
  subscription_id      = var.subscription_id
  display_name         = "Floor: storage is private-only"
  description          = "Audit assignment of the public-network-access built-in. The module ships private-only by construction; the floor catches every account that arrived some other way."
  # the provider argument is `enforce` and its DEFAULT is true (refuse);
  # audit mode must be explicit or the floor ships enforcing
  enforce = var.enforce
}

# The escape hatch, with the expiry that makes it an escape hatch.
# DR-0008: every exemption carries an end date. This one exists to show
# the shape, scoped to the legacy migration account group, and it dies on
# the date the variable names.
resource "azurerm_subscription_policy_exemption" "legacy_migration" {
  name                 = "floor-legacy-migration-window"
  subscription_id      = var.subscription_id
  policy_assignment_id = azurerm_subscription_policy_assignment.storage_shared_key.id
  display_name         = "Legacy migration window (expires)"
  description          = "Shared-key still on for the legacy extract jobs until they move to Entra auth. Expires; the queries keep counting it."
  exemption_category   = "Waiver"
  expires_on           = var.legacy_exemption_expires
}
