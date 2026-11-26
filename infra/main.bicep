// Block 3: the storage of a small data platform, as code (Infrastructure as Code).
// Build (no Azure account needed):  bicep build main.bicep   → main.json (an ARM template)
// All names are invented. Nothing is deployed in this training.

@description('Environment: dev, test or prod')
@allowed(['dev', 'test', 'prod'])
param env string = 'dev'

@description('Azure region')
param location string = 'westeurope'

@description('Short name of the team, small letters only')
@minLength(2)
@maxLength(8)
param team string = 'dfcd'

var storageName = 'st${team}${env}data'      // storage names: 3-24 small letters and digits
var layers = ['bronze', 'silver', 'gold']    // the Medallion layers of Block 1

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: { name: env == 'prod' ? 'Standard_ZRS' : 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true                 // hierarchical namespace = Azure Data Lake Storage Gen2
    minimumTlsVersion: 'TLS1_2'        // encryption in transit
    allowBlobPublicAccess: false       // nobody reads data without permission
    supportsHttpsTrafficOnly: true
  }
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: storage
  name: 'default'
}

// TODO A4: one container per layer (bronze, silver, gold), with a for loop over `layers`.
//   Type: 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01'
//   parent: blobService · name: the layer · properties: { publicAccess: 'None' }

resource containers 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = [for layer in layers: {
  parent: blobService
  name: layer
  properties: {
    publicAccess: 'None'
  }
}]

// TODO A5: use the module keyvault.bicep (a Bicep file that you call from another Bicep file).
//   Name of the vault: 'kv-${team}-${env}' · location: location

module vault 'keyvault.bicep' = {
  name: 'vault'
  params: {
    name: 'kv-${team}-${env}'
    location: location
  }
}

output storageAccountName string = storage.name
output containerNames array = layers
