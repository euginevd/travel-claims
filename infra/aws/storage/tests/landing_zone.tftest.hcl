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

run "landing_zone_uses_the_vended_key" {
  command = plan

  variables {
    malware_scanning = true
  }

  assert {
    condition     = one(one(aws_s3_bucket_server_side_encryption_configuration.receipts.rule).apply_server_side_encryption_by_default).kms_master_key_id == "arn:aws:kms:ap-southeast-2:111122223333:key/vended"
    error_message = "Receipts are encrypted with the landing zone's key."
  }

  assert {
    condition     = one(one(aws_s3_bucket_server_side_encryption_configuration.audit.rule).apply_server_side_encryption_by_default).kms_master_key_id == "arn:aws:kms:ap-southeast-2:111122223333:key/vended"
    error_message = "The audit seals are encrypted with the landing zone's key."
  }

  assert {
    condition     = aws_iam_role.malware[0].permissions_boundary == var.permissions_boundary_arn
    error_message = "The scan's role has the vended boundary."
  }
}

run "standalone_uses_its_own" {
  command = plan

  variables {
    environment              = "dev"
    standalone               = true
    permissions_boundary_arn = ""
    malware_scanning         = true
  }

  assert {
    condition     = one(one(aws_s3_bucket_server_side_encryption_configuration.receipts.rule).apply_server_side_encryption_by_default).sse_algorithm == "AES256"
    error_message = "With no landing zone, S3's own keys unless the platform's are asked for."
  }

  assert {
    condition     = aws_iam_role.malware[0].permissions_boundary == "arn:aws:iam::111122223333:policy/tcla-boundary"
    error_message = "The scan's role has the bootstrap's boundary."
  }
}

run "test_can_be_torn_down" {
  command = plan

  assert {
    condition     = aws_s3_bucket.audit.force_destroy && one(one(aws_s3_bucket_object_lock_configuration.audit.rule).default_retention).mode == "GOVERNANCE"
    error_message = "A test environment's seals can be emptied."
  }
}

run "prod_keeps_its_audit_seals" {
  command = plan

  variables {
    environment              = "prod"
    permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-prod-boundary"
  }

  assert {
    condition     = !aws_s3_bucket.audit.force_destroy && !aws_s3_bucket.receipts.force_destroy
    error_message = "Nothing on prod is deleted with its bucket."
  }

  assert {
    condition     = one(one(aws_s3_bucket_object_lock_configuration.audit.rule).default_retention).mode == "COMPLIANCE" && one(one(aws_s3_bucket_object_lock_configuration.audit.rule).default_retention).years == 7
    error_message = "Prod's seals are locked for seven years."
  }
}
