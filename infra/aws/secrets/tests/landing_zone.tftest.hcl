# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project     = "tcla"
  environment = "test"
}

run "landing_zone_uses_the_vended_key" {
  command = plan

  assert {
    condition     = local.data_key == "arn:aws:kms:ap-southeast-2:111122223333:key/vended"
    error_message = "The settings are encrypted with the landing zone's key."
  }
}

run "standalone_uses_aws_keys" {
  command = plan

  variables {
    environment = "dev"
    standalone  = true
  }

  assert {
    condition     = local.data_key == null
    error_message = "With no landing zone: AWS's own key, unless the platform's is asked for."
  }
}
