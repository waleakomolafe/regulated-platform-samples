# Detected by queries/kql/storage-shared-key-enabled.kql.
resource "azurerm_subscription_policy_assignment" "floor" {
  name                 = "floor-storage-shared-key"
  policy_definition_id = "/providers/Microsoft.Authorization/policyDefinitions/8c6a50c6-9ffd-4ae7-986f-5fa6111f9a54"
  subscription_id      = "/subscriptions/00000000-0000-0000-0000-000000000000"
  display_name         = "Floor: storage refuses shared keys"
  enforce              = false
}
