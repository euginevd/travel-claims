variable "project" {
  description = "Project name; on the landing zone, the app code (tcla)"
  type        = string
}

variable "environment" {
  type = string
}

variable "standalone" {
  description = "true: this repo's own bootstrap and settings, for an account with no landing zone; false: what the landing zone vends"
  type        = bool

  validation {
    condition     = !var.standalone || var.environment == "dev"
    error_message = "test and prod need the landing zone: standalone is one sandbox account, dev."
  }
}

variable "needs" {
  description = "Which parts the unit uses, so a unit never looks up one it doesn't: boundary, key, network, models"
  type        = set(string)

  validation {
    condition     = length(setsubtract(var.needs, ["boundary", "key", "network", "models"])) == 0
    error_message = "needs takes boundary, key, network and models."
  }
}

variable "permissions_boundary_arn" {
  type    = string
  default = ""
}

variable "vpc_id" {
  type    = string
  default = ""
}

variable "subnet_ids" {
  type    = list(string)
  default = []
}

variable "encryption_keys" {
  description = "Standalone only"
  type        = string
  default     = "aws"
}

variable "network" {
  description = "Standalone only"
  type        = string
  default     = "public"
}
