# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

override_data {
  target = data.aws_cognito_user_pool_clients.services
  values = { client_ids = ["api", "agent", "api", "agent"], client_names = ["tcla-test-api", "tcla-test-agent", "tcla-dev-api", "tcla-dev-agent"] }
}

variables {
  project                  = "tcla"
  environment              = "test"
  permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-test-boundary"
  vpc_id                   = "vpc-0aa"
  subnet_ids               = ["subnet-0aa", "subnet-0bb"]
}

run "landing_zone_uses_vended_parts" {
  command = plan

  assert {
    condition     = alltrue([for role in aws_iam_role.function : role.permissions_boundary == var.permissions_boundary_arn])
    error_message = "Every function's role has the vended boundary."
  }

  assert {
    condition     = toset(one(aws_lambda_function.service["api"].vpc_config).subnet_ids) == toset(var.subnet_ids)
    error_message = "The api runs in the vended private subnets."
  }

  assert {
    condition     = aws_cloudwatch_log_group.function["api"].kms_key_id == "arn:aws:kms:ap-southeast-2:111122223333:key/vended"
    error_message = "Logs are encrypted with the landing zone's key."
  }

  assert {
    condition     = one(aws_lambda_function.copilot.environment).variables["MODEL_PROFILES"] == "claude-sonnet-5-5=arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/vendedtest"
    error_message = "The Copilot calls the landing zone's profile."
  }
}

run "claude_is_on_bedrock_in_australia" {
  command = plan

  assert {
    condition     = one(aws_lambda_function.copilot.environment).variables["MODEL_PROVIDER"] == "bedrock" && one(aws_lambda_function.copilot.environment).variables["COPILOT_MODEL"] == "au.anthropic.claude-sonnet-5-5-v1:0"
    error_message = "The Copilot calls Claude on Bedrock, by its Australian profile."
  }

  assert {
    condition     = !can(one(aws_lambda_function.copilot.environment).variables["ANTHROPIC_KEY_PROVIDER"])
    error_message = "No Anthropic key reaches AWS."
  }
}

run "standalone_uses_its_own" {
  command = plan

  variables {
    environment              = "dev"
    standalone               = true
    permissions_boundary_arn = ""
    vpc_id                   = ""
    subnet_ids               = []
  }

  assert {
    condition     = alltrue([for role in aws_iam_role.function : role.permissions_boundary == "arn:aws:iam::111122223333:policy/tcla-boundary"])
    error_message = "Every function's role has the bootstrap's boundary."
  }

  assert {
    condition     = length(aws_lambda_function.service["api"].vpc_config) == 0 && aws_cloudwatch_log_group.function["api"].kms_key_id == null
    error_message = "With no landing zone: no VPC and AWS's own keys, unless they're asked for."
  }

  assert {
    condition     = one(aws_lambda_function.copilot.environment).variables["MODEL_PROFILES"] == ""
    error_message = "The Copilot calls Australia's profile itself."
  }
}

run "test_sign_in_is_refused_on_prod" {
  command = plan

  variables {
    environment              = "prod"
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-prod-boundary"
  }

  override_data {
    target = data.aws_cognito_user_pool_clients.services
    values = { client_ids = ["api", "agent"], client_names = ["tcla-prod-api", "tcla-prod-agent"] }
  }

  expect_failures = [var.test_sign_in]
}
