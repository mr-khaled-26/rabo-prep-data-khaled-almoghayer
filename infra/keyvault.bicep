// A Key Vault keeps secrets (passwords, keys) out of code and pipelines.
param name string
param location string

resource vault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: name
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: { family: 'A', name: 'standard' }
    enableRbacAuthorization: true      // access through Azure roles, not access policies
    enableSoftDelete: true             // a deleted secret can be restored for some days
    softDeleteRetentionInDays: 30   
    enablePurgeProtection: true
  }
}

output vaultUri string = vault.properties.vaultUri
