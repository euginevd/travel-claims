# Each role may use the data key only through the services that hold its data.
locals {
  key_grants = local.data_key == null ? [] : [{
    actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
    resources = [local.data_key]
    condition = { StringLike = { "kms:ViaService" = ["s3.*.amazonaws.com", "ssm.*.amazonaws.com", "dsql.*.amazonaws.com", "dynamodb.*.amazonaws.com"] } }
  }]
}
