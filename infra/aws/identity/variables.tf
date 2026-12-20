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

# Who signs staff in (decision 81). entra is reference code, never switched on here.
variable "staff_sign_in" {
  description = "cognito: handlers and engineers sign in with their own pool's accounts; entra: with the company's Microsoft Entra ID"
  type        = string
  default     = "cognito"

  validation {
    condition     = contains(["cognito", "entra"], var.staff_sign_in)
    error_message = "staff_sign_in is cognito or entra."
  }

  validation {
    condition     = var.staff_sign_in != "entra" || alltrue([for v in [var.staff_saml_metadata_url, var.staff_sign_in_urls, var.staff_sso_group_ids] : v != ""])
    error_message = "entra needs staff_saml_metadata_url, staff_sign_in_urls and staff_sso_group_ids."
  }
}

variable "staff_saml_metadata_url" {
  description = "The Entra ID enterprise application's federation metadata URL; read only with staff_sign_in = entra"
  type        = string
  default     = ""
}

variable "staff_sign_in_urls" {
  description = "Comma-separated addresses the dashboard and console come back to after a company sign-in"
  type        = string
  default     = ""
}

variable "staff_sso_group_ids" {
  description = "Comma-separated id=group pairs naming Entra ID's group object IDs as the apps' groups (handlers, engineers): it sends IDs, not names"
  type        = string
  default     = ""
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
