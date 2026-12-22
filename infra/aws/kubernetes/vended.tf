# The landing zone or a standalone account (decisions 79 and 82). The pipeline passes what the landing zone
# vends into the GitHub environment; ../_vended looks up the rest by name.
variable "standalone" {
  description = "true: an account with no landing zone, on this repo's own bootstrap; false: what the landing zone vends"
  type        = bool
  default     = false
}

variable "tags" {
  description = "The landing zone's mandatory tags (TAGS_JSON); unused when standalone"
  type        = map(string)
  default     = {}
}

variable "permissions_boundary_arn" {
  description = "The landing zone's permissions boundary (PERMISSIONS_BOUNDARY_ARN); unused when standalone"
  type        = string
  default     = ""
}

variable "vpc_id" {
  description = "The landing zone's VPC (VPC_ID); unused when standalone"
  type        = string
  default     = ""
}

variable "subnet_ids" {
  description = "The VPC's private subnets (SUBNET_IDS_JSON); unused when standalone"
  type        = list(string)
  default     = []
}

variable "network" {
  description = "Standalone only. private: the platform's published subnets (decision 36); public: no VPC. On the landing zone it's always private"
  type        = string
  default     = "public"
  validation {
    condition     = contains(["private", "public"], var.network)
    error_message = "network is private or public."
  }
}

variable "encryption_keys" {
  description = "Standalone only. platform: the platform's published KMS key (decision 45); aws: AWS-managed or AWS-owned keys. On the landing zone it's always the vended key"
  type        = string
  default     = "aws"
  validation {
    condition     = contains(["aws", "platform"], var.encryption_keys)
    error_message = "encryption_keys is aws or platform."
  }
}

module "vended" {
  source                   = "../_vended"
  project                  = var.project
  environment              = var.environment
  standalone               = var.standalone
  needs                    = concat(["boundary", "key", "network"], var.enabled ? ["models"] : [])
  permissions_boundary_arn = var.permissions_boundary_arn
  vpc_id                   = var.vpc_id
  subnet_ids               = var.subnet_ids
  network                  = var.network
  encryption_keys          = var.encryption_keys
}

locals {
  eks_boundary = (var.standalone
    ? "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:policy/${var.project}-eks-boundary"
  : var.eks_permissions_boundary_arn)
  boundary = module.vended.boundary_arn
  data_key = module.vended.data_key
  subnets  = module.vended.subnet_ids
}
