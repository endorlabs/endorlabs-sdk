# Create/Update payload reference (generated)

Auto-generated from `RESOURCE_REGISTRY`, builder return types,
and payload models.
Model sync contract: `src/endorlabs/generated/registry_contract.py` (59 resources, 59 canonical entities).

## Model-sync coverage snapshot

- facade contract resources: `59`
- canonical entities (union): `59`

## Create payload/builders

| Resource | SDK create support | Builder | Payload model | Required fields | Optional fields |
|----------|--------------------|---------|---------------|-----------------|-----------------|
| AISastCustomerContext | yes | build_create_payload | CreateAISastCustomerContextPayload | meta, spec | propagate |
| APIKey | yes | build_create_payload | CreateAPIKeyPayload | meta, spec | propagate |
| AgentHookEvent | no | build_create_payload | CreateAgentHookEventPayload | meta, spec | none |
| AgentHookPolicyDefinition | yes | build_create_payload | CreateAgentHookPolicyDefinitionPayload | meta, spec | propagate |
| AgentHookSettings | yes | build_create_payload | CreateAgentHookSettingsPayload | meta, spec | none |
| ArtifactSignature | no | build_create_payload | CreateArtifactSignaturePayload | meta, spec | none |
| AsyncJob | yes | build_create_payload | CreateAsyncJobPayload | meta, spec | tenant_meta |
| AuditLog | no | build_create_payload | CreateAuditLogPayload | meta, spec | propagate |
| AuthenticationLog | no | N/A | N/A | N/A | N/A |
| AuthorizationPolicy | yes | build_create_payload | CreateAuthorizationPolicyPayload | meta, spec | propagate |
| CodeOwners | yes | build_create_payload | CreateCodeOwnersPayload | meta, spec | none |
| DependencyMetadata | yes | build_create_payload | CreateDependencyMetadataPayload | meta, spec | none |
| EndorIgnoreEntry | yes | build_create_payload | CreateEndorIgnoreEntryPayload | meta, spec | context |
| EndorLicense | no | N/A | N/A | N/A | N/A |
| Finding | no | build_create_payload | CreateFindingPayload | context, meta, spec | none |
| FindingLog | no | build_create_payload | CreateFindingLogPayload | context, meta, spec | none |
| HuggingFaceOrganization | no | build_create_payload | CreateHuggingFaceOrganizationPayload | meta, spec | none |
| IdentityProvider | no | build_create_payload | CreateIdentityProviderPayload | meta, spec | none |
| ImportedSBOM | yes | build_create_payload | CreateImportedSBOMPayload | meta, spec | context, tenant_meta |
| Installation | yes | build_create_payload | CreateInstallationPayload | meta, spec | none |
| Invitation | yes | build_create_payload | CreateInvitationPayload | meta, spec | none |
| LinterResult | no | build_create_payload | CreateLinterResultPayload | meta, spec | none |
| Malware | no | N/A | N/A | N/A | N/A |
| MalwareExposure | no | build_create_payload | CreateMalwareExposurePayload | meta, spec | none |
| MalwareExposureQuery | yes | build_create_payload | CreateMalwareExposureQueryPayload | meta, spec | none |
| Metric | no | build_create_payload | CreateMetricPayload | meta, spec | none |
| Namespace | yes | build_create_payload | CreateNamespacePayload | meta | none |
| NotificationTarget | yes | build_create_payload | CreateNotificationTargetPayload | meta, spec | propagate |
| PRCommentConfig | yes | build_create_payload | CreatePRCommentConfigPayload | meta, spec | propagate |
| PackageFirewallLog | no | build_create_payload | CreatePackageFirewallLogPayload | meta, spec | none |
| PackageFirewallPolicy | yes | build_create_payload | CreatePackageFirewallPolicyPayload | meta, spec | propagate |
| PackageLicense | yes | build_create_payload | CreatePackageLicensePayload | meta, spec | none |
| PackageManager | yes | build_create_payload | CreatePackageManagerPayload | meta, spec | propagate |
| PackageVersion | no | build_create_payload | CreatePackageVersionPayload | meta, spec | none |
| Policy | yes | build_create_payload | CreatePolicyPayload | meta, spec | propagate |
| PolicyTemplate | no | N/A | N/A | N/A | N/A |
| Project | yes | build_create_payload | CreateProjectPayload | meta, namespace_uuid | none |
| ProvisioningResult | no | build_create_payload | CreateProvisioningResultPayload | meta, spec | none |
| Query | yes | build_create_payload | CreateQueryPayload | meta, spec | none |
| QueryMalware | yes | build_create_payload | CreateQueryMalwarePayload | meta, spec | none |
| QuerySimilarPackages | yes | build_create_payload | CreateQuerySimilarPackagesPayload | meta, spec | none |
| QueryVulnerability | yes | build_create_payload | CreateQueryVulnerabilityPayload | meta, spec | none |
| Repository | no | build_create_payload | CreateRepositoryPayload | meta, spec | none |
| RepositoryVersion | no | build_create_payload | CreateRepositoryVersionPayload | meta, spec | none |
| SBOMExport | yes | build_create_payload | CreateSBOMExportPayload | meta, spec | tenant_meta |
| SavedQuery | no | build_create_payload | CreateSavedQueryPayload | meta, spec | none |
| ScanLogRequest | yes | N/A | N/A | N/A | N/A |
| ScanProfile | yes | build_create_payload | CreateScanProfilePayload | meta, spec | propagate |
| ScanResult | no | build_create_payload | CreateScanResultPayload | context, meta, spec | none |
| ScanWorkflow | no | N/A | N/A | N/A | N/A |
| ScanWorkflowResult | no | N/A | N/A | N/A | N/A |
| SecretRule | yes | build_create_payload | CreateSecretRulePayload | meta, spec | propagate |
| SemgrepRule | yes | build_create_payload | CreateSemgrepRulePayload | meta, spec | disabled, propagate |
| SystemConfig | no | build_create_payload | CreateSystemConfigPayload | meta, spec | propagate |
| VEXExport | yes | build_create_payload | CreateVEXExportPayload | meta, spec | tenant_meta |
| VectorStore | no | N/A | N/A | N/A | N/A |
| VectorStoreQuery | yes | build_create_payload | CreateVectorStoreQueryPayload | meta, spec | none |
| VersionUpgrade | no | N/A | N/A | N/A | N/A |
| Vulnerability | no | N/A | N/A | N/A | N/A |

## Update mutable fields

| Resource | SDK update support | Mutable field paths (`get_mutable_fields_cls`) |
|----------|--------------------|----------------------------------------------|
| AISastCustomerContext | yes | meta.description, meta.tags |
| APIKey | no | meta.description, meta.tags |
| AgentHookEvent | no | meta.description, meta.tags |
| AgentHookPolicyDefinition | yes | meta.description, meta.tags |
| AgentHookSettings | yes | meta.description, meta.tags |
| ArtifactSignature | no | meta.description, meta.tags |
| AsyncJob | no | meta.description, meta.tags |
| AuditLog | no | meta.description, meta.tags |
| AuthenticationLog | no | meta.description, meta.tags |
| AuthorizationPolicy | yes | meta.description, meta.name, meta.tags, propagate, spec |
| CodeOwners | yes | meta.description, meta.tags |
| DependencyMetadata | no | meta.description, meta.name, meta.tags, spec |
| EndorIgnoreEntry | yes | meta.description, meta.tags |
| EndorLicense | no | meta.description, meta.tags |
| Finding | yes | context.tags, meta.tags, spec.dismiss, spec.finding_tags, spec.remediation |
| FindingLog | no | meta.description, meta.tags |
| HuggingFaceOrganization | no | meta.description, meta.tags |
| IdentityProvider | no | — |
| ImportedSBOM | yes | meta.description, meta.tags |
| Installation | yes | meta.description, meta.name, meta.tags, spec |
| Invitation | yes | meta.description, meta.tags |
| LinterResult | no | meta.description, meta.name, meta.tags, spec |
| Malware | no | meta.description, meta.tags |
| MalwareExposure | no | meta.description, meta.tags |
| MalwareExposureQuery | no | meta.description, meta.tags |
| Metric | no | meta.description, meta.name, meta.tags, spec |
| Namespace | yes | meta.description |
| NotificationTarget | yes | meta.description, meta.tags |
| PRCommentConfig | yes | meta.description, meta.tags |
| PackageFirewallLog | no | — |
| PackageFirewallPolicy | yes | meta.description, meta.tags |
| PackageLicense | yes | meta.description, meta.name, meta.tags, spec |
| PackageManager | yes | meta.description, meta.tags |
| PackageVersion | yes | meta.description, meta.name, meta.tags, spec |
| Policy | yes | meta.description, meta.name, meta.tags, propagate, spec.disable, spec.project_exceptions, spec.project_selector, spec.rule, spec.template_values |
| PolicyTemplate | no | meta.description, meta.tags |
| Project | yes | meta.description, meta.tags, processing_status.disable_automated_scan, processing_status.scan_state |
| ProvisioningResult | no | meta.description, meta.tags |
| Query | no | — |
| QueryMalware | no | meta.description, meta.tags |
| QuerySimilarPackages | no | — |
| QueryVulnerability | no | meta.description, meta.tags |
| Repository | yes | meta.description, meta.name, meta.tags, spec |
| RepositoryVersion | yes | meta.description, meta.name, meta.tags, spec |
| SBOMExport | no | meta.description, meta.tags |
| SavedQuery | no | — |
| ScanLogRequest | no | meta.description, meta.tags |
| ScanProfile | yes | meta.description, meta.name, meta.tags, spec |
| ScanResult | yes | meta.description, meta.name, meta.tags, spec |
| ScanWorkflow | no | meta.description, meta.tags |
| ScanWorkflowResult | no | meta.description, meta.tags |
| SecretRule | yes | meta.description, meta.tags |
| SemgrepRule | yes | meta.description, meta.name, meta.tags, spec |
| SystemConfig | yes | meta.description, meta.tags |
| VEXExport | no | meta.description, meta.tags |
| VectorStore | no | meta.description, meta.tags |
| VectorStoreQuery | no | meta.description, meta.tags |
| VersionUpgrade | no | meta.description, meta.tags |
| Vulnerability | no | meta.description, meta.tags |

## Identity kwargs (`list()` helpers)

| Resource | Identity kwargs -> filter paths |
|----------|---------------------------------|
| AISastCustomerContext | name->meta.name |
| APIKey | — |
| AgentHookEvent | name->meta.name |
| AgentHookPolicyDefinition | name->meta.name |
| AgentHookSettings | name->meta.name |
| ArtifactSignature | name->meta.name |
| AsyncJob | — |
| AuditLog | — |
| AuthenticationLog | — |
| AuthorizationPolicy | name->meta.name |
| CodeOwners | name->meta.name |
| DependencyMetadata | — |
| EndorIgnoreEntry | name->meta.name |
| EndorLicense | — |
| Finding | name->meta.name |
| FindingLog | — |
| HuggingFaceOrganization | name->meta.name |
| IdentityProvider | — |
| ImportedSBOM | name->meta.name |
| Installation | name->meta.name |
| Invitation | name->meta.name |
| LinterResult | — |
| Malware | name->meta.name |
| MalwareExposure | — |
| MalwareExposureQuery | — |
| Metric | name->meta.name |
| Namespace | name->meta.name |
| NotificationTarget | name->meta.name |
| PRCommentConfig | name->meta.name |
| PackageFirewallLog | — |
| PackageFirewallPolicy | name->meta.name |
| PackageLicense | — |
| PackageManager | name->meta.name |
| PackageVersion | name->meta.name |
| Policy | name->meta.name, policy_type->spec.policy_type |
| PolicyTemplate | — |
| Project | name->meta.name |
| ProvisioningResult | name->meta.name |
| Query | — |
| QueryMalware | — |
| QuerySimilarPackages | — |
| QueryVulnerability | — |
| Repository | git_url->spec.vcs_url, name->meta.name, vcs_url->spec.vcs_url |
| RepositoryVersion | name->meta.name |
| SBOMExport | — |
| SavedQuery | — |
| ScanLogRequest | — |
| ScanProfile | name->meta.name |
| ScanResult | name->meta.name |
| ScanWorkflow | — |
| ScanWorkflowResult | — |
| SecretRule | name->meta.name |
| SemgrepRule | name->meta.name |
| SystemConfig | name->meta.name |
| VEXExport | — |
| VectorStore | name->meta.name |
| VectorStoreQuery | — |
| VersionUpgrade | — |
| Vulnerability | name->meta.name |
