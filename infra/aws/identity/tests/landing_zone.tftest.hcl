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
    staff_sign_in           = "entra"
    staff_saml_metadata_url = "https://idp.example.com/metadata"
    staff_sign_in_urls      = "https://claims.example.com/"
    staff_sso_group_ids     = "00000000-0000-0000-0000-000000000001=handlers"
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
    staff_sign_in            = "entra"
    staff_saml_metadata_url  = "https://idp.example.com/metadata"
    staff_sign_in_urls       = "https://claims.example.com/"
    staff_sso_group_ids      = "00000000-0000-0000-0000-000000000001=handlers"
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

run "customers_need_an_authenticator_from_the_first_sign_in" {
  command = plan

  assert {
    condition     = aws_cognito_user_pool.audience["customers"].mfa_configuration == "ON" && one(aws_cognito_user_pool.audience["customers"].software_token_mfa_configuration).enabled
    error_message = "The customer pool requires MFA, with authenticator app codes."
  }
}

run "staff_sign_in_with_cognito_until_the_flag_says_entra" {
  command = plan

  assert {
    condition     = length(aws_cognito_identity_provider.sso) == 0 && length(aws_lambda_function.sso_groups) == 0
    error_message = "With the default flag, nothing of Entra ID's is built."
  }
}

run "the_flag_picks_entra_for_staff_only" {
  command = plan

  variables {
    staff_sign_in           = "entra"
    staff_saml_metadata_url = "https://idp.example.com/metadata"
    staff_sign_in_urls      = "https://claims.example.com/"
    staff_sso_group_ids     = "00000000-0000-0000-0000-000000000001=handlers"
  }

  assert {
    condition     = toset(keys(aws_cognito_identity_provider.sso)) == toset(["staff", "engineering"])
    error_message = "Handlers and engineers sign in with Entra ID; customers never do."
  }

  assert {
    condition     = alltrue([for name in ["staff", "engineering"] : toset(aws_cognito_user_pool_client.web[name].supported_identity_providers) == toset(["EntraID"]) && !contains(aws_cognito_user_pool_client.web[name].explicit_auth_flows, "ALLOW_USER_PASSWORD_AUTH")]) && aws_lambda_function.sso_groups["staff"].environment[0].variables["PROVIDER"] == "EntraID"
    error_message = "Staff sign in with Entra ID only, never a pool password, and the groups trigger knows its name."
  }
}

run "entra_needs_its_settings" {
  command = plan

  variables {
    staff_sign_in = "entra"
  }

  expect_failures = [var.staff_sign_in]
}
