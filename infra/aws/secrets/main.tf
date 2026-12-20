# One SecureString parameter of JSON settings per environment (decision 30); written by script, so no value is in state.
locals {
  name   = "/${var.project}/${var.environment}/app"
  script = "${path.module}/../../../scripts/fill-secret.py"
}

# Deletes the parameter on destroy, and only then.
resource "terraform_data" "app" {
  input = local.name

  provisioner "local-exec" {
    when    = destroy
    command = "python3 ${path.module}/../../../scripts/fill-secret.py --delete ${self.input}"
  }
}

# Adds what's missing, never overwriting a value; the database unit creates the parameter. No shared agent
# key (decision 38), and no Anthropic key: the apps call Claude on Bedrock with their roles (decision 78). With ENCRYPTION_KEYS=platform it
# creates or re-encrypts it under the platform's key, which later writes keep (decision 45).
resource "terraform_data" "fill" {
  triggers_replace = [terraform_data.app.input, filesha256(local.script), coalesce(local.data_key, "aws")]

  provisioner "local-exec" {
    command     = "python3 ${local.script} ${terraform_data.app.input}"
    environment = local.data_key == null ? {} : { PARAMETER_KEY_ID = local.data_key }
  }
}
