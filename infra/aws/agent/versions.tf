terraform {
  required_version = ">= 1.16"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
    # Cloud Control, for what the aws provider has no resource for yet (decision 50).
    awscc = {
      source  = "hashicorp/awscc"
      version = "1.112.0"
    }
  }

  # The pipeline passes the bucket, region and key at init, so no account ID is in the code.
  backend "s3" {
    region       = "ap-southeast-2"
    use_lockfile = true
    encrypt      = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    # One set or the other: IAM treats Environment and environment as the same tag.
    tags = var.standalone ? {
      Project     = var.project
      Unit        = "agent"
      Environment = var.environment
      ManagedBy   = "Terraform"
    } : merge(var.tags, { unit = "agent" })
  }
}

provider "awscc" {
  region = var.region
}
