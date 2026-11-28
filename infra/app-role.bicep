param principalId string
param appName string = 'ca-dfcd-dev-api'

resource app 'Microsoft.App/containerApps@2024-03-01' existing = {
  name: appName
}

resource appRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(app.id, principalId, 'ContainerAppsContributor')
  scope: app
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '358470bc-b998-42bd-ab17-a7e34c199c0f')
    principalId: principalId
    principalType: 'ServicePrincipal'
  }
}