resource "azurerm_subscription_policy_exemption" "forever" {
  name                 = "floor-forever"
  subscription_id      = "/subscriptions/00000000-0000-0000-0000-000000000000"
  policy_assignment_id = "/subscriptions/00000000-0000-0000-0000-000000000000/providers/Microsoft.Authorization/policyAssignments/floor"
  exemption_category   = "Waiver"
}
