# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project     = "tcla"
  environment = "test"
}

run "landing_zone_logs_model_calls_itself" {
  command = plan

  assert {
    condition     = length(module.model_logs) == 0
    error_message = "Bedrock's logging setting is one per account, and here it's the landing zone's."
  }
}

run "standalone_logs_its_own" {
  command = plan

  variables {
    environment = "dev"
    standalone  = true
  }

  assert {
    condition     = length(module.model_logs) == 1
    error_message = "With no landing zone, the unit logs the model calls."
  }
}
