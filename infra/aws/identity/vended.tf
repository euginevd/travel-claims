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

module "vended" {
  source                   = "../_vended"
  project                  = var.project
  environment              = var.environment
  standalone               = var.standalone
  needs                    = ["boundary"]
  permissions_boundary_arn = var.permissions_boundary_arn
}
