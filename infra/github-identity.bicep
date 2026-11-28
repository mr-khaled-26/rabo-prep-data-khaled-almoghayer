
param location string = resourceGroup().location

resource githubIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-dfcd-github-deploy'
  location: location
}

resource githubCredential 'Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials@2023-01-31' = {
  parent: githubIdentity
  name: 'github-azure-deployment'
  properties: {
    issuer: 'https://token.actions.githubusercontent.com'
    subject: 'repo:mr-khaled-26@287940958/rabo-prep-data-khaled-almoghayer@1472905846:ref:refs/heads/azure-deployment'
    audiences: [
      'api://AzureADTokenExchange'
    ]
  }
}

resource acr 'Microsoft.ContainerRegistry/registries@2025-04-01' existing = {
  name: 'acrdfcdzbyijcmjgki66'
}

resource acrPushRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(acr.id, githubIdentity.id, 'AcrPush')
  scope: acr
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '8311e382-0749-4cb8-b61a-304f252e45ec')
    principalId: githubIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

module appAccess 'app-role.bicep' = {
  name: 'assign-app-contributor'
  scope: resourceGroup('rg-dfcd-dev-data')
  params: {
    principalId: githubIdentity.properties.principalId
  }
}

output clientId string = githubIdentity.properties.clientId
output principalId string = githubIdentity.properties.principalId
output tenantId string = tenant().tenantId
output subscriptionId string = subscription().subscriptionId
