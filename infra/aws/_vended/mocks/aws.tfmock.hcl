# A made-up account, as the landing zone leaves it, for each unit's tests (tests/*.tftest.hcl). The tests only
# plan: nothing is created, no AWS credentials are needed, and the units' scripts never run.
mock_data "aws_caller_identity" {
  defaults = { account_id = "111122223333" }
}

mock_data "aws_partition" {
  defaults = { partition = "aws", dns_suffix = "amazonaws.com" }
}

mock_data "aws_region" {
  defaults = { region = "ap-southeast-2", name = "ap-southeast-2" }
}

# The landing zone's key, alias/tcla-<env>.
mock_data "aws_kms_alias" {
  defaults = { target_key_arn = "arn:aws:kms:ap-southeast-2:111122223333:key/vended" }
}

mock_data "aws_vpc" {
  defaults = { cidr_block = "10.20.0.0/22" }
}

# Australia's own profiles, and the landing zone's copy of one.
mock_data "aws_bedrock_inference_profiles" {
  defaults = {
    inference_profile_summaries = [
      { inference_profile_id = "au.anthropic.claude-haiku-5-5-v1:0", inference_profile_name = "AU Claude Haiku 5.5", inference_profile_arn = "arn:aws:bedrock:ap-southeast-2:111122223333:inference-profile/au.anthropic.claude-haiku-5-5-v1:0" },
      { inference_profile_id = "au.anthropic.claude-sonnet-5-5-v1:0", inference_profile_name = "AU Claude Sonnet 5.5", inference_profile_arn = "arn:aws:bedrock:ap-southeast-2:111122223333:inference-profile/au.anthropic.claude-sonnet-5-5-v1:0" },
      { inference_profile_id = "global.anthropic.claude-sonnet-5-5-v1:0", inference_profile_name = "Global Claude Sonnet 5.5", inference_profile_arn = "arn:aws:bedrock:ap-southeast-2:111122223333:inference-profile/global.anthropic.claude-sonnet-5-5-v1:0" },
      { inference_profile_id = "vendedtest", inference_profile_name = "tcla-test-syd", inference_profile_arn = "arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/vendedtest" },
      { inference_profile_id = "vendedprod", inference_profile_name = "tcla-prod-syd", inference_profile_arn = "arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/vendedprod" },
    ]
  }
}

# What another unit has already made.
mock_data "aws_cognito_user_pools" {
  defaults = { ids = ["ap-southeast-2_mock"] }
}

mock_data "aws_cognito_user_pool_clients" {
  defaults = { client_ids = ["mockclient"], client_names = ["web"] }
}

mock_data "aws_ecr_repository" {
  defaults = { arn = "arn:aws:ecr:ap-southeast-2:111122223333:repository/tcla/app", repository_url = "111122223333.dkr.ecr.ap-southeast-2.amazonaws.com/tcla/app" }
}

mock_data "aws_ecr_image" {
  defaults = { image_digest = "sha256:0000000000000000000000000000000000000000000000000000000000000000" }
}

mock_data "aws_lambda_function_url" {
  defaults = { function_url = "https://mock.lambda-url.ap-southeast-2.on.aws/" }
}

mock_data "aws_lambda_function" {
  defaults = { arn = "arn:aws:lambda:ap-southeast-2:111122223333:function:tcla-test-context" }
}
