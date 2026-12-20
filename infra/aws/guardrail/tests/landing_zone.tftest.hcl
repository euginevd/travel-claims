# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project     = "tcla"
  environment = "test"
}

run "landing_zone" {
  command = plan

  assert {
    condition     = aws_bedrock_guardrail.claims.name == "tcla-test-claims"
    error_message = "The guardrail carries the app code and environment."
  }
}
