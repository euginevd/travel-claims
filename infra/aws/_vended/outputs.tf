output "boundary_arn" {
  description = "The permissions boundary on every role the unit makes"
  value       = local.boundary
}

output "deploy_role_arn" {
  description = "The role the pipeline applies with, the only one that may empty the audit and model-log buckets"
  value       = local.deploy_role
}

output "data_key" {
  description = "The KMS key for the unit's data, or null for AWS-owned keys (standalone only)"
  value       = local.data_key
}

output "private" {
  description = "Whether the unit's code runs in private subnets"
  value       = local.private
}

output "vpc_id" {
  value = local.private ? local.vpc_id : null
}

output "vpc_cidr" {
  value = one(data.aws_vpc.workload[*].cidr_block)
}

output "subnet_ids" {
  value = local.private ? local.subnets : []
}

output "models" {
  description = "Each Claude model's Australian inference profile ID, or an empty string where Australia doesn't offer it"
  value       = local.models
}

output "model_profiles" {
  description = "The app's own profile for each model, as name=ARN pairs (MODEL_PROFILES); empty when standalone"
  value       = join(",", [for name, arn in local.own_profiles : "${name}=${arn}"])
}

output "model_profile_arns" {
  description = "The same profiles' ARNs, for the roles that call them"
  value       = values(local.own_profiles)
}
