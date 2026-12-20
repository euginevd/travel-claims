# What the landing zone vends into each account (decisions 79 and 82), in one place for every unit that
# needs it: the permissions boundary, network, KMS key and Claude's inference profiles. With standalone on
# (the sandbox account, no landing zone) the same names come from this repo's own bootstrap stack and settings.
terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}

locals {
  lz      = !var.standalone
  account = data.aws_caller_identity.current.account_id
  prefix  = "${var.project}-${var.environment}"
  needs   = { for part in ["boundary", "key", "network", "models"] : part => contains(var.needs, part) }
}

# The permissions boundary ---------------------------------------------------------------------------------------
locals {
  boundary = (local.lz
    ? var.permissions_boundary_arn
  : "arn:${data.aws_partition.current.partition}:iam::${local.account}:policy/${var.project}-boundary")
}

# Who may empty a bucket at tear-down: the role the pipeline applies with.
locals {
  deploy_role = "arn:${data.aws_partition.current.partition}:iam::${local.account}:role/${local.lz ? "${local.prefix}-deploy" : "${var.project}-github-deploy"}"
}

# The KMS key ----------------------------------------------------------------------------------------------------
# Vended: always the account's own key. Standalone: AWS-owned keys, or the platform's published one (decision 45).
data "aws_kms_alias" "workload" {
  count = local.lz && local.needs.key ? 1 : 0
  name  = "alias/${local.prefix}"
}

data "aws_ssm_parameter" "data_key" {
  count = !local.lz && local.needs.key && var.encryption_keys == "platform" ? 1 : 0
  name  = "/platform/kms/data-key-arn"
}

locals {
  data_key = (local.lz
    ? one(data.aws_kms_alias.workload[*].target_key_arn)
  : one(data.aws_ssm_parameter.data_key[*].insecure_value))
}

# The network ----------------------------------------------------------------------------------------------------
# Vended: always the account's private subnets (decision 80). Standalone: none, or the published ones (decision 36).
data "aws_ssm_parameter" "vpc" {
  count = !local.lz && local.needs.network && var.network == "private" ? 1 : 0
  name  = "/platform/network/vpc-id"
}

data "aws_ssm_parameter" "subnets" {
  count = !local.lz && local.needs.network && var.network == "private" ? 1 : 0
  name  = "/platform/network/private-subnet-ids"
}

locals {
  private = local.needs.network && (local.lz || var.network == "private")
  vpc_id  = local.lz ? var.vpc_id : one(data.aws_ssm_parameter.vpc[*].insecure_value)
  subnets = local.lz ? var.subnet_ids : split(",", coalesce(one(data.aws_ssm_parameter.subnets[*].insecure_value), "none"))
}

data "aws_vpc" "workload" {
  count = local.private ? 1 : 0
  id    = local.vpc_id
}

# Claude, on Bedrock in Australia only (decision 78) -------------------------------------------------------------
data "aws_bedrock_inference_profiles" "australia" {
  count = local.needs.models ? 1 : 0
  type  = "SYSTEM_DEFINED"
}

# Application profiles have generated IDs, so the vended one is found by its name.
data "aws_bedrock_inference_profiles" "app" {
  count = local.lz && local.needs.models ? 1 : 0
  type  = "APPLICATION"
}

locals {
  available = flatten(data.aws_bedrock_inference_profiles.australia[*].inference_profile_summaries[*].inference_profile_id)
  # Each model's Australian profile, or "" where Australia doesn't offer it.
  models = { for name in ["claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5", "claude-fable-5-2"] :
    name => try(sort([for id in local.available : id if startswith(id, "au.anthropic.${name}")])[0], "")
  }
  app_profile = one([
    for p in flatten(data.aws_bedrock_inference_profiles.app[*].inference_profile_summaries) : p.inference_profile_arn
    if p.inference_profile_name == "${local.prefix}-syd"
  ])
}

# A missing piece fails the plan with its name, rather than an apply halfway through.
resource "terraform_data" "found" {
  input = local.prefix

  lifecycle {
    precondition {
      condition     = !local.lz || !local.needs.boundary || can(regex("^arn:aws:iam::[0-9]{12}:policy/${local.prefix}-boundary$", var.permissions_boundary_arn))
      error_message = "permissions_boundary_arn isn't ${local.prefix}-boundary: the landing zone passes PERMISSIONS_BOUNDARY_ARN. No landing zone? Set standalone."
    }
    precondition {
      condition     = !local.lz || !local.needs.network || (startswith(var.vpc_id, "vpc-") && length(var.subnet_ids) >= 2)
      error_message = "vpc_id or subnet_ids is empty: the landing zone passes VPC_ID and SUBNET_IDS_JSON. No landing zone? Set standalone."
    }
    precondition {
      condition     = !local.lz || !local.needs.models || local.app_profile != null
      error_message = "The landing zone's inference profile ${local.prefix}-syd wasn't found."
    }
    precondition {
      condition     = !local.needs.models || (local.models["claude-sonnet-5-5"] != "" && local.models["claude-haiku-5-5"] != "")
      error_message = "No Australian inference profile for Claude Sonnet 5.5 or Haiku 5.5 here: turn on model access in the Bedrock console."
    }
  }
}
