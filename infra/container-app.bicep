param location string = 'northeurope'
param env string = 'dev'
param imageTag string = '0.1.0'

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-dfcd-${env}-api'
  location: location
}

module acrAccess 'acr-role.bicep' = {
  name: 'assign-acr-pull'
  scope: resourceGroup('rg-dfcd-shared')
  params: {
    acrName: 'acrdfcdzbyijcmjgki66'
    principalId: identity.properties.principalId
  }
}
resource appEnvironment 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: 'cae-dfcd-${env}'
  location: location
  properties: {
    workloadProfiles: [
      {
        name: 'Consumption'
        workloadProfileType: 'Consumption'
      }
    ]
  }
}

resource containerApp 'Microsoft.App/containerApps@2024-03-01' = {
  name: 'ca-dfcd-${env}-api'
  location: location

  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${identity.id}': {}
    }
  }

  properties: {
    managedEnvironmentId: appEnvironment.id

    configuration: {
      activeRevisionsMode: 'Single'

      ingress: {
        external: true
        targetPort: 8000
        allowInsecure: false
      }

      registries: [
        {
          server: 'acrdfcdzbyijcmjgki66.azurecr.io'
          identity: identity.id
        }
      ]
    }

    template: {
      containers: [
        {
          name: 'delivery-insights-api'
          image: 'acrdfcdzbyijcmjgki66.azurecr.io/delivery-insights-api:${imageTag}'
          env: [
      {
        name: 'AZURE_BLOB_URL'
        value: '${storage.properties.primaryEndpoints.blob}gold/gold_deployments_per_week.csv'      }
      {
        name: 'AZURE_CLIENT_ID'
        value: identity.properties.clientId
      }
    ]

          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
        }
      ]

      scale: {
        minReplicas: 0
        maxReplicas: 1
      }
    }
  }

  dependsOn: [
    acrAccess
  ]
}


resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' existing = {
  name: 'stdfcddevdata'
}

resource goldContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' existing = {
  name: '${storage.name}/default/gold'
}

resource goldReadRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(goldContainer.id, identity.id, 'StorageBlobDataReader')
  scope: goldContainer
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '2a2b9908-6ea1-4ae2-8e65-a410df84e7d1')
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

output identityId string = identity.id
output principalId string = identity.properties.principalId
output apiUrl string = 'https://${containerApp.properties.configuration.ingress.fqdn}'