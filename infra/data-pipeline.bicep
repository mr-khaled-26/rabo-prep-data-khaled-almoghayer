param location string = 'northeurope'
param imageTag string = '0.1.0'

var acrServer = 'acrdfcdzbyijcmjgki66.azurecr.io'

resource environment 'Microsoft.App/managedEnvironments@2024-03-01' existing = {
  name: 'cae-dfcd-dev'
}

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' existing = {
  name: 'stdfcddevdata'
}

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-dfcd-dev-pipeline'
  location: location
}

module acrAccess 'acr-role.bicep' = {
  name: 'assign-pipeline-acr-pull'
  scope: resourceGroup('rg-dfcd-shared')
  params: {
    acrName: 'acrdfcdzbyijcmjgki66'
    principalId: identity.properties.principalId
  }
}

resource storageAccess 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storage.id, identity.id, 'StorageBlobDataContributor')
  scope: storage
  properties: {
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      'ba92f5b4-2d11-453d-a403-e96b0029c9fe'
    )
  }
}

resource job 'Microsoft.App/jobs@2024-03-01' = {
  name: 'job-dfcd-dev-pipeline'
  location: location
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${identity.id}': {}
    }
  }
  properties: {
    environmentId: environment.id
    configuration: {
      triggerType: 'Manual'
      replicaTimeout: 300
      replicaRetryLimit: 1
      manualTriggerConfig: {
        parallelism: 1
        replicaCompletionCount: 1
      }
      registries: [
        {
          server: acrServer
          identity: identity.id
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'delivery-data-pipeline'
          image: '${acrServer}/delivery-data-pipeline:${imageTag}'
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            {
              name: 'AZURE_CLIENT_ID'
              value: identity.properties.clientId
            }
          ]
        }
      ]
    }
  }
  dependsOn: [
    acrAccess
    storageAccess
  ]
}

output jobName string = job.name
output pipelineIdentityClientId string = identity.properties.clientId