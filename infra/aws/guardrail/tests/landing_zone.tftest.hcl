# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project     = "tcla"
  environment = "test"
  tags        = { "app-code" = "tcla", "environment" = "test", "cost-centre" = "cc-4810" }
}

run "landing_zone" {
  command = plan

  assert {
    condition     = aws_bedrock_guardrail.claims.name == "tcla-test-claims"
    error_message = "The guardrail carries the app code and environment."
  }

  assert {
    condition = alltrue([for model in ["claude-sonnet-5-5", "claude-haiku-5-5"] :
      aws_bedrock_inference_profile.own[model].name == "tcla-test-syd-${model}" &&
      strcontains(aws_bedrock_inference_profile.own[model].model_source[0].copy_from, "inference-profile/au.anthropic.${model}")
    ])
    error_message = "Each model gets its own profile, named for the app and copied from Australia's."
  }

  assert {
    condition = alltrue([for p in aws_bedrock_inference_profile.own :
      p.tags["app-code"] == "tcla" && p.tags["environment"] == "test" && p.tags["cost-centre"] == "cc-4810"
    ])
    error_message = "The landing zone refuses a profile without the account's cost tags."
  }
}

run "standalone" {
  command = plan

  variables {
    environment = "dev"
    standalone  = true
    tags        = {}
  }

  assert {
    condition     = length(aws_bedrock_inference_profile.own) == 0
    error_message = "A standalone account calls Australia's profiles directly."
  }
}
