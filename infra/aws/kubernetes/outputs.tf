output "cluster_name" {
  description = "The EKS cluster's name, or null when the unit is off"
  value       = one(aws_eks_cluster.app[*].name)
}

output "cluster_endpoint" {
  description = "The cluster's private API endpoint, or null when the unit is off"
  value       = one(aws_eks_cluster.app[*].endpoint)
}

output "model_caller_roles" {
  description = "The api's, the agent's and the Copilot's Pod Identity roles by service account, or empty when the unit is off"
  value       = { for name, role in aws_iam_role.model_caller : name => role.arn }
}
