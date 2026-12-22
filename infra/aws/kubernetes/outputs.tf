output "cluster_name" {
  description = "The EKS cluster's name, or null when the unit is off"
  value       = one(aws_eks_cluster.app[*].name)
}

output "cluster_endpoint" {
  description = "The cluster's private API endpoint, or null when the unit is off"
  value       = one(aws_eks_cluster.app[*].endpoint)
}
