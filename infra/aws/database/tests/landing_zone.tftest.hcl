# The landing zone's parts with standalone off, this repo's own with it on (decisions 79 and 82). Plans only, on a
# made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project     = "tcla"
  environment = "test"
  vpc_id      = "vpc-0aa"
  subnet_ids  = ["subnet-0aa", "subnet-0bb"]
}

run "landing_zone_is_private_on_the_vended_key" {
  command = plan

  assert {
    condition     = aws_dsql_cluster.records.kms_encryption_key == "arn:aws:kms:ap-southeast-2:111122223333:key/vended"
    error_message = "The records are encrypted with the landing zone's key."
  }

  assert {
    condition     = aws_vpc_endpoint.dsql[0].vpc_id == "vpc-0aa" && length(aws_vpc_endpoint.dsql[0].subnet_ids) == 2
    error_message = "The database is reached through the vended subnets."
  }
}

run "standalone_is_its_own" {
  command = plan

  variables {
    environment = "dev"
    standalone  = true
    vpc_id      = ""
    subnet_ids  = []
  }

  assert {
    condition     = local.data_key == null && length(aws_vpc_endpoint.dsql) == 0
    error_message = "With no landing zone: AWS's own key and no VPC, unless they're asked for."
  }
}

run "prod_cant_be_deleted" {
  command = plan

  variables {
    environment = "prod"
  }

  assert {
    condition     = aws_dsql_cluster.records.deletion_protection_enabled && aws_dynamodb_table.checkpoints.deletion_protection_enabled && aws_dynamodb_table.copilot.deletion_protection_enabled
    error_message = "Prod's data can't be deleted by a plan."
  }
}
