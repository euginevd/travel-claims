# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project                  = "tcla"
  environment              = "test"
  permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-test-boundary"
}

run "landing_zone_uses_the_vended_boundary" {
  command = plan

  variables {
    staff_saml_metadata_url = "https://idp.example.com/metadata"
    staff_sign_in_urls      = "https://claims.example.com/"
  }

  assert {
    condition     = aws_iam_role.sso_groups[0].permissions_boundary == var.permissions_boundary_arn && aws_iam_role.sso_groups[0].name == "tcla-test-sso-groups"
    error_message = "The trigger's role has the vended boundary, and a name the deploy role may make."
  }
}

run "standalone_uses_its_own" {
  command = plan

  variables {
    environment              = "dev"
    standalone               = true
    permissions_boundary_arn = ""
    staff_saml_metadata_url  = "https://idp.example.com/metadata"
    staff_sign_in_urls       = "https://claims.example.com/"
  }

  assert {
    condition     = aws_iam_role.sso_groups[0].permissions_boundary == "arn:aws:iam::111122223333:policy/tcla-boundary"
    error_message = "The trigger's role has the bootstrap's boundary."
  }
}

run "prod_has_no_test_accounts" {
  command = plan

  variables {
    environment              = "prod"
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-prod-boundary"
    test_sign_in             = false
  }

  assert {
    condition     = length(aws_cognito_user.test) == 0
    error_message = "Nobody can sign in to prod with a shared account."
  }

  assert {
    condition     = alltrue([for pool in aws_cognito_user_pool.audience : pool.deletion_protection == "ACTIVE"])
    error_message = "Prod's pools can't be deleted."
  }
}

run "test_accounts_are_refused_on_prod" {
  command = plan

  variables {
    environment              = "prod"
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-prod-boundary"
  }

  expect_failures = [var.test_sign_in]
}
