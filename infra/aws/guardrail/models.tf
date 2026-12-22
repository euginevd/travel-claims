# One inference profile of our own per Claude model, copied from Australia's, so Bedrock's bill splits by app,
# environment, cost centre and model (decision 100). The landing zone refuses one without its cost tags,
# and checks the name's prefix. A standalone account calls Australia's profiles directly.
data "aws_bedrock_inference_profiles" "australia" {
  count = var.standalone ? 0 : 1
  type  = "SYSTEM_DEFINED"
}

locals {
  australia = flatten(data.aws_bedrock_inference_profiles.australia[*].inference_profile_summaries)
  # The models the landing zone approves (its GR-13), where Australia offers them; ../_vended finds them by these names.
  own_models = { for name in ["claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"] :
    name => sort([for p in local.australia : p.inference_profile_arn if startswith(p.inference_profile_id, "au.anthropic.${name}")])[0]
    if anytrue([for p in local.australia : startswith(p.inference_profile_id, "au.anthropic.${name}")])
  }
}

resource "aws_bedrock_inference_profile" "own" {
  for_each    = local.own_models
  name        = "${local.prefix}-syd-${each.key}"
  description = "${each.key} for ${local.prefix}, in Australia"
  tags        = var.tags # the defaults already carry these; named here so the plan's check can read them

  model_source {
    copy_from = each.value
  }
}
