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

variable "database_app_role" {
  description = "true: the api serves requests through a DSQL role that can only read and write the app's tables, not admin"
  type        = bool
  default     = false
}

variable "test_sign_in" {
  description = "true: the demo's shared test accounts and their sign-in buttons; never on prod"
  type        = bool
  default     = true

  validation {
    condition     = !var.test_sign_in || var.environment != "prod"
    error_message = "test_sign_in must be false on prod: anyone could sign in as a claims handler."
  }
}
