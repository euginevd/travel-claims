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

variable "code_execution" {
  description = "Whether the agent may run lookup programs on AgentCore Code Interpreter (plan phase 5); off until evaluated"
  type        = bool
  default     = false
}

variable "api_gateway" {
  description = "true: the api and Copilot are behind the functions unit's API Gateway; false: their function URLs"
  type        = bool
  default     = false
}

variable "receipt_reader" {
  description = "textract (Sydney only), none (images to Claude), or data-automation (Bedrock Data Automation, may process in Asia Pacific; needs an asynchronous project first, decision 50)"
  type        = string
  default     = "textract"

  validation {
    condition     = contains(["data-automation", "textract", "none"], var.receipt_reader)
    error_message = "receipt_reader is data-automation, textract or none."
  }

  # It may read a receipt outside Australia (receipts.tf), so only where the claims are made up.
  validation {
    condition     = var.receipt_reader != "data-automation" || var.environment == "dev"
    error_message = "receipt_reader = data-automation is for dev only: it may process a receipt outside Australia."
  }
}

variable "image_digests" {
  description = "The digest each app deploys: set by scripts/release-digests.sh once its signature, build record and SBOM pass the release check (decision 95)"
  type        = map(string)

  validation {
    condition     = alltrue([for app in ["agent"] : can(regex("^sha256:[0-9a-f]{64}$", lookup(var.image_digests, app, "")))])
    error_message = "image_digests needs a sha256 digest for the agent: a tag, or whatever image is newest, can't deploy."
  }
}
