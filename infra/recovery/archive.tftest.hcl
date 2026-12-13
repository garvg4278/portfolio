mock_provider "aws" {}

variables {
  bucket_name = "portfolio-test-archive"
}

run "private_encrypted_archive" {
  command = plan
  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.private.block_public_acls,
      aws_s3_bucket_public_access_block.private.block_public_policy,
      aws_s3_bucket_public_access_block.private.ignore_public_acls,
      aws_s3_bucket_public_access_block.private.restrict_public_buckets,
      !aws_s3_bucket.archive.force_destroy
    ])
    error_message = "Release artifacts must stay private and protected against forced emptying."
  }
  assert {
    condition     = one(aws_s3_bucket_server_side_encryption_configuration.encrypted.rule).apply_server_side_encryption_by_default[0].sse_algorithm == "AES256"
    error_message = "Encrypt stored versions."
  }
}

run "recover_previous_builds" {
  command = plan
  variables {
    noncurrent_days = 14
  }
  assert {
    condition     = aws_s3_bucket_versioning.history.versioning_configuration[0].status == "Enabled" && aws_s3_bucket_lifecycle_configuration.retention.rule[0].noncurrent_version_expiration[0].noncurrent_days == 14
    error_message = "Keep previous versions for the chosen recovery period."
  }
  assert {
    condition     = length(aws_s3_bucket_lifecycle_configuration.retention.rule[0].expiration) == 0
    error_message = "Never expire the current release."
  }
}

run "reject_short_window" {
  command = plan
  variables {
    noncurrent_days = 1
  }
  expect_failures = [var.noncurrent_days]
}

run "reject_invalid_name" {
  command = plan
  variables {
    bucket_name = "Bad_Name"
  }
  expect_failures = [var.bucket_name]
}
