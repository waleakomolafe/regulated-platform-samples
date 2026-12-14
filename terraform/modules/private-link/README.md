# private-link

The road to a private-only storage account. Module #2 in this estate,
the one that makes `secure-storage` usable: a private endpoint for the
blob subresource, registered into the `privatelink.blob.core.windows.net`
zone in the same resource graph. The reasoning is `docs/decisions/0007` -
the road ships with the wall.

What the module refuses:

- An empty `private_dns_zone_ids` list. An endpoint without DNS
  registration is configured-but-unreachable, and it fails at the
  consumer, not at the plan.
- A zone that is not the blob privatelink zone. This module serves the
  blob subresource; pointing it at a file or table zone registers
  DNS records that answer for the wrong door.
- A `storage_account_id` that is not a storage account resource id, or
  that disagrees with `storage_account_name` - the road gets built to
  the door that was named.
- Missing owner / cost centre / classification tags, for the same
  reasons the storage module refuses them.

What the module assumes: the subnet already enforces DR-0004 (default
deny egress). This module opens a road; it does not widen one.

Runbook pairing: the private IP output is the number the
`runbooks/restore-deleted-blob.md` verification step should see when a
consumer resolves the account - the restore is not done until a real
consumer reads the object over this road.
