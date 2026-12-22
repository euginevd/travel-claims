# Set by the pipeline from repository variables: TF_VAR_project and TF_VAR_environment.
variable "project" {
  description = "Project name, the prefix for every resource name"
  type        = string
}

variable "environment" {
  description = "Deployment target: dev, test or prod"
  type        = string
}

variable "region" {
  description = "AWS region"
  type        = string
  default     = "ap-southeast-2"
}

# Decision 97: implemented, not deployed. The cluster costs money whether or not anything runs on it (the control
# plane and at least one node), so it exists only when a decision turns it on; off, the unit plans nothing.
variable "enabled" {
  description = "true: the EKS cluster for the app's Kubernetes runtime (decision 97); false: nothing is created"
  type        = bool
  default     = false

  validation {
    condition     = !var.enabled || !var.standalone || var.network == "private"
    error_message = "The cluster runs in private subnets: a standalone account needs network = private."
  }
}

variable "kubernetes_version" {
  description = "The cluster's Kubernetes minor version, the one the CI cluster runs (deploy/k8s/kind/cluster.yaml)"
  type        = string
  default     = "1.35"

  validation {
    condition     = can(regex("^1\\.[0-9]+$", var.kubernetes_version))
    error_message = "kubernetes_version is a minor version, such as 1.35."
  }
}

variable "break_glass_role_arn" {
  description = "An IAM role whose holders join the cluster's undercover:break-glass group (deploy/k8s/policies/break-glass.yaml); empty: none"
  type        = string
  default     = ""

  validation {
    condition     = var.break_glass_role_arn == "" || can(regex("^arn:aws:iam::[0-9]{12}:role/${var.project}-", var.break_glass_role_arn))
    error_message = "break_glass_role_arn is one of the project's IAM roles (<project>-...), as the deploy role may map only those, or empty."
  }
}

# The cluster and node roles run AWS's managed Auto Mode policies, which launch instances, volumes and load
# balancers, so they carry the bootstrap's EKS boundary, not the project's (decision 97).
variable "eks_permissions_boundary_arn" {
  description = "The landing zone's boundary for the EKS cluster and node roles; unused when standalone, where the bootstrap's <project>-eks-boundary is"
  type        = string
  default     = ""

  validation {
    condition     = var.eks_permissions_boundary_arn == "" || can(regex("^arn:aws:iam::[0-9]{12}:policy/${var.project}-eks-boundary$", var.eks_permissions_boundary_arn))
    error_message = "eks_permissions_boundary_arn is the <project>-eks-boundary policy, or empty when standalone."
  }
}

