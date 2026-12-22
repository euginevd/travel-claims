# The shared lookups themselves: each missing piece stops the plan by name. Plans only, on a made-up account.
mock_provider "aws" {
  source = "./mocks"
}

variables {
  project                  = "tcla"
  environment              = "test"
  standalone               = false
  needs                    = ["boundary", "key", "network", "models"]
  permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-test-boundary"
  vpc_id                   = "vpc-0aa"
  subnet_ids               = ["subnet-0aa", "subnet-0bb"]
}

run "landing_zone" {
  command = plan

  assert {
    condition     = output.data_key == "arn:aws:kms:ap-southeast-2:111122223333:key/vended" && output.private && output.vpc_cidr == "10.20.0.0/22"
    error_message = "The key and network are the landing zone's."
  }

  assert {
    condition     = output.deploy_role_arn == "arn:aws:iam::111122223333:role/tcla-test-deploy"
    error_message = "The landing zone's deploy role empties the buckets at tear-down."
  }

  assert {
    condition     = alltrue([for id in values(output.models) : id == "" || startswith(id, "au.")])
    error_message = "Only Australian profiles are ever offered."
  }

  assert {
    condition     = output.model_profiles == "claude-haiku-5-5=arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/testhaiku,claude-sonnet-5-5=arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/testsonnet" && length(output.model_profile_arns) == 2
    error_message = "Each model goes to this environment's own profile, and no other environment's."
  }

  assert {
    condition     = output.models["claude-fable-5-2"] == ""
    error_message = "The landing zone doesn't approve Fable, so it's never offered there."
  }
}

run "standalone" {
  command = plan

  variables {
    environment              = "dev"
    standalone               = true
    permissions_boundary_arn = ""
    vpc_id                   = ""
    subnet_ids               = []
  }

  assert {
    condition     = output.boundary_arn == "arn:aws:iam::111122223333:policy/tcla-boundary" && output.deploy_role_arn == "arn:aws:iam::111122223333:role/tcla-github-deploy"
    error_message = "The boundary and deploy role are the bootstrap's."
  }

  assert {
    condition     = output.data_key == null && !output.private && output.model_profiles == ""
    error_message = "With no landing zone: no key, network or profile of its own."
  }
}

run "standalone_on_the_platforms_network_and_key" {
  command = plan

  variables {
    environment     = "dev"
    standalone      = true
    network         = "private"
    encryption_keys = "platform"
  }

  override_data {
    target = data.aws_ssm_parameter.subnets
    values = { insecure_value = "subnet-1,subnet-2" }
  }

  override_data {
    target = data.aws_ssm_parameter.data_key
    values = { insecure_value = "arn:aws:kms:ap-southeast-2:111122223333:key/platform" }
  }

  assert {
    condition     = output.data_key == "arn:aws:kms:ap-southeast-2:111122223333:key/platform" && length(output.subnet_ids) == 2
    error_message = "The platform's published key and subnets are used when asked for."
  }
}

run "no_boundary" {
  command = plan

  variables {
    permissions_boundary_arn = ""
  }

  expect_failures = [terraform_data.found]
}

run "another_environments_boundary" {
  command = plan

  variables {
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-dev-boundary"
  }

  expect_failures = [terraform_data.found]
}

run "no_network" {
  command = plan

  variables {
    vpc_id = ""
  }

  expect_failures = [terraform_data.found]
}

run "no_profile" {
  command = plan

  # The made-up account has test's and prod's profiles, not dev's.
  variables {
    environment              = "dev"
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-dev-boundary"
  }

  expect_failures = [terraform_data.found]
}

run "no_standalone_prod" {
  command = plan

  variables {
    environment              = "prod"
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-prod-boundary"
    standalone               = true
  }

  expect_failures = [var.standalone]
}

run "no_standalone_test" {
  command = plan

  variables {
    environment = "test"
    standalone  = true
  }

  expect_failures = [var.standalone]
}
