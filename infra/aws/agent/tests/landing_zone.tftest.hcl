# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

mock_provider "awscc" {}

override_data {
  target = data.aws_cognito_user_pool_clients.pool
  values = { client_ids = ["api", "agent", "api", "agent"], client_names = ["tcla-test-api", "tcla-test-agent", "tcla-dev-api", "tcla-dev-agent"] }
}

variables {
  project                  = "tcla"
  environment              = "test"
  permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-test-boundary"
  vpc_id                   = "vpc-0aa"
  subnet_ids               = ["subnet-0aa", "subnet-0bb"]
  image_digests            = { agent = "sha256:4444444444444444444444444444444444444444444444444444444444444444" }
}

run "landing_zone_uses_vended_parts" {
  command = plan

  assert {
    condition     = aws_iam_role.agent.permissions_boundary == var.permissions_boundary_arn
    error_message = "The agent's role has the vended boundary."
  }

  assert {
    condition     = one(aws_bedrockagentcore_agent_runtime.agent.network_configuration).network_mode == "VPC"
    error_message = "The agent runs in the vended private subnets."
  }

  assert {
    condition     = aws_bedrockagentcore_agent_runtime.agent.environment_variables["MODEL_PROFILES"] == "claude-haiku-5-5=arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/testhaiku,claude-sonnet-5-5=arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/testsonnet"
    error_message = "The agent calls the landing zone's profile."
  }
}

run "claude_is_on_bedrock_in_australia" {
  command = plan

  assert {
    condition     = aws_bedrockagentcore_agent_runtime.agent.environment_variables["MODEL_PROVIDER"] == "bedrock" && alltrue([for name in ["CLAIM_MODEL", "SCREENING_MODEL", "SPECIALIST_MODEL", "DRAFTING_MODEL", "IMPROVER_MODEL"] : startswith(aws_bedrockagentcore_agent_runtime.agent.environment_variables[name], "au.anthropic.claude-")])
    error_message = "Every model call is to Claude on Bedrock, by an Australian profile."
  }

  assert {
    condition     = !can(aws_bedrockagentcore_agent_runtime.agent.environment_variables["ANTHROPIC_KEY_PROVIDER"])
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
    condition     = aws_iam_role.agent.permissions_boundary == "arn:aws:iam::111122223333:policy/tcla-boundary"
    error_message = "The agent's role has the bootstrap's boundary."
  }

  assert {
    condition     = one(aws_bedrockagentcore_agent_runtime.agent.network_configuration).network_mode == "PUBLIC" && aws_bedrockagentcore_agent_runtime.agent.environment_variables["MODEL_PROFILES"] == ""
    error_message = "With no landing zone: no VPC unless it's asked for, and Australia's profile itself."
  }
}

run "receipts_stay_in_australia" {
  command = plan

  variables {
    receipt_reader = "data-automation"
  }

  expect_failures = [var.receipt_reader]
}

# Decision 95: the agent runs the digest that passed the release check, and nothing else.
run "the_agent_runs_the_checked_digest" {
  command = plan

  assert {
    condition     = one(one(aws_bedrockagentcore_agent_runtime.agent.agent_runtime_artifact).container_configuration).container_uri == "111122223333.dkr.ecr.ap-southeast-2.amazonaws.com/tcla/app@sha256:4444444444444444444444444444444444444444444444444444444444444444"
    error_message = "The agent runs the digest it was given."
  }
}

run "the_agent_cannot_deploy_a_tag" {
  command = plan

  variables {
    image_digests = { agent = "sha256:latest" }
  }

  expect_failures = [var.image_digests]
}
