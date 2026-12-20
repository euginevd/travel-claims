# Bedrock's model invocation logs. The setting is one per account, so on the landing zone it's the landing zone's,
# with the logs in its archive; a standalone account gets its own (../_model_logs).
module "model_logs" {
  source = "../_model_logs"
  count  = var.standalone ? 1 : 0

  project     = var.project
  environment = var.environment
}
