# DR-0001. Detected by queries/kql/storage-shared-key-enabled.kql.
resource "azurerm_subscription_policy_assignment" "floor" {
  name                 = "floor-storage-shared-key"
  policy_definition_id = "/subscriptions/00000000-0000-0000-0000-000000000000/providers/Microsoft.Authorization/policyDefinitions/my-home-made-policy"
  subscription_id      = "/subscriptions/00000000-0000-0000-0000-000000000000"
  display_name         = "Floor: storage refuses shared keys"
  enforce              = false
}
