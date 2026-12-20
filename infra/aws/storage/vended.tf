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
  needs                    = ["boundary", "key"]
  permissions_boundary_arn = var.permissions_boundary_arn
  encryption_keys          = var.encryption_keys
}

locals {
  data_key = module.vended.data_key
}
