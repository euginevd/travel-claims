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
    condition     = aws_ecr_repository.app["agent"].name == "tcla/agent"
    error_message = "The repository carries the app code."
  }
}

# Decision 95: only commit-tagged images count, so the signatures and attestations beside them never push the
# images themselves out.
run "lifecycle_counts_only_commit_images" {
  command = plan

  assert {
    condition     = jsondecode(aws_ecr_lifecycle_policy.app["api"].policy).rules[0].selection.tagStatus == "tagged" && length(jsondecode(aws_ecr_lifecycle_policy.app["api"].policy).rules[0].selection.tagPrefixList) == 16
    error_message = "The lifecycle rule counts only images tagged with a commit SHA."
  }

  assert {
    condition     = aws_ecr_repository.app["api"].image_tag_mutability == "IMMUTABLE"
    error_message = "Tags can't be moved to another image."
  }
}
