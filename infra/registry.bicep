param location string = resourceGroup().location

param acrName string = 'acrdfcd${uniqueString(resourceGroup().id)}'

resource acr 'Microsoft.ContainerRegistry/registries@2025-04-01' = {
  name: acrName
  location: location
  sku: {
    name: 'Basic'
  }
  properties: {
    adminUserEnabled: false
  }
}

output registryName string = acr.name
output loginServer string = acr.properties.loginServer