# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

mock_provider "aws" {
  alias  = "us_east_1"
  source = "../_vended/mocks"
}

variables {
  project     = "tcla"
  environment = "test"
}

run "a_test_site_can_be_torn_down" {
  command = plan

  assert {
    condition     = alltrue([for bucket in aws_s3_bucket.web : bucket.force_destroy])
    error_message = "A test environment's sites go with their buckets."
  }
}

run "prod_keeps_its_sites" {
  command = plan

  variables {
    environment = "prod"
  }

  assert {
    condition     = !anytrue([for bucket in aws_s3_bucket.web : bucket.force_destroy])
    error_message = "Nothing on prod is deleted with its bucket."
  }
}
