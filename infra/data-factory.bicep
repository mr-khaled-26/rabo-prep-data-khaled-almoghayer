param location string = 'northeurope'

resource factory 'Microsoft.DataFactory/factories@2018-06-01' = {
  name: 'adf-dfcd-dev-${uniqueString(resourceGroup().id)}'
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    publicNetworkAccess: 'Enabled'
  }
}

resource pipelineJob 'Microsoft.App/jobs@2024-03-01' existing = {
  name: 'job-dfcd-dev-pipeline'
}

resource jobAccess 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(pipelineJob.id, factory.id, 'ContainerAppsJobsOperator')
  scope: pipelineJob
  properties: {
    principalId: factory.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      'b9a307c4-5aa3-4b52-ba60-2b17c136cd7b'
    )
  }
}

resource adfPipeline 'Microsoft.DataFactory/factories/pipelines@2018-06-01' = {
  parent: factory
  name: 'delivery-medallion-pipeline'
  properties: {
    concurrency: 1
    activities: [
      {
        name: 'StartDataProcessingJob'
        type: 'WebActivity'
        typeProperties: {
          method: 'POST'
          url: 'https://management.azure.com${pipelineJob.id}/start?api-version=2024-03-01'
          body: '{}'
          headers: {
            'Content-Type': 'application/json'
          }
          authentication: {
            type: 'MSI'
            resource: 'https://management.azure.com/'
          }
        }
      }
    ]
  }
  dependsOn: [
    jobAccess
  ]
}
output factoryName string = factory.name
output principalId string = factory.identity.principalId