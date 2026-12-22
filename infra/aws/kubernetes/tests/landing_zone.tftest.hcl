# Decision 97. Plans only, on a made-up account (../_vended/mocks): no AWS, and nothing is created.
mock_provider "aws" {
  source = "../_vended/mocks"
}

variables {
  project                  = "tcla"
  environment              = "test"
  permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-test-boundary"
  vpc_id                   = "vpc-0aa"
  subnet_ids               = ["subnet-0aa", "subnet-0bb"]
}

# Implemented, not deployed: off unless a decision turns it on, so a merge never starts paying for a cluster.
run "off_makes_nothing" {
  command = plan

  assert {
    condition     = length(aws_eks_cluster.app) == 0 && length(aws_iam_role.cluster) == 0 && length(aws_eks_access_entry.deploy) == 0
    error_message = "With enabled false, the unit makes nothing."
  }
}

run "the_cluster_is_private_and_signs_in_by_iam" {
  command = plan

  variables {
    enabled                      = true
    break_glass_role_arn         = "arn:aws:iam::111122223333:role/tcla-break-glass"
    eks_permissions_boundary_arn = "arn:aws:iam::111122223333:policy/tcla-eks-boundary"
  }

  assert {
    condition     = one(aws_eks_cluster.app[0].vpc_config).endpoint_public_access == false && one(aws_eks_cluster.app[0].vpc_config).endpoint_private_access == true
    error_message = "The API endpoint is private."
  }

  assert {
    condition     = toset(one(aws_eks_cluster.app[0].vpc_config).subnet_ids) == toset(var.subnet_ids)
    error_message = "The cluster runs in the vended private subnets."
  }

  assert {
    condition     = one(aws_eks_cluster.app[0].access_config).authentication_mode == "API" && one(aws_eks_cluster.app[0].access_config).bootstrap_cluster_creator_admin_permissions == false
    error_message = "Sign-in is by access entries only, and the creator isn't an admin by default."
  }

  assert {
    condition     = toset(aws_eks_cluster.app[0].enabled_cluster_log_types) == toset(["api", "audit", "authenticator"])
    error_message = "The control plane's API, audit and sign-in logs are kept."
  }

  assert {
    condition     = one(one(aws_eks_cluster.app[0].encryption_config).provider).key_arn == "arn:aws:kms:ap-southeast-2:111122223333:key/vended"
    error_message = "Kubernetes secrets are encrypted with the landing zone's key."
  }

  assert {
    condition     = aws_iam_role.cluster[0].permissions_boundary == var.eks_permissions_boundary_arn && aws_iam_role.node[0].permissions_boundary == var.eks_permissions_boundary_arn
    error_message = "The cluster and node roles have the EKS boundary, which allows what Auto Mode's managed policies do."
  }

  assert {
    condition     = toset(keys(aws_eks_pod_identity_association.model_caller)) == toset(["api", "agent", "copilot"]) && alltrue([for r in aws_iam_role.model_caller : r.permissions_boundary == var.permissions_boundary_arn])
    error_message = "Only the api, the agent and the Copilot get an AWS role, each under the project's boundary."
  }

  assert {
    condition     = !strcontains(aws_iam_role_policy.model_caller["api"].policy, "bedrock:") && strcontains(aws_iam_role_policy.model_caller["agent"].policy, "bedrock:InvokeModel")
    error_message = "Only the model callers may call Bedrock; the api reads its settings and nothing more."
  }

  assert {
    condition     = alltrue([for name, r in aws_iam_role.model_caller : jsondecode(r.assume_role_policy).Statement[0].Condition.StringEquals["aws:RequestTag/kubernetes-service-account"] == name && jsondecode(r.assume_role_policy).Statement[0].Condition.StringEquals["aws:RequestTag/kubernetes-namespace"] == "undercover"])
    error_message = "Each role trusts only its own service account in the undercover namespace."
  }

  assert {
    condition     = jsondecode(aws_ssm_parameter.models["agent"].value).MODEL_PROVIDER == "bedrock" && aws_ssm_parameter.models["agent"].name == "/tcla/test/k8s/agent"
    error_message = "The agent reads Bedrock's model settings from its own parameter."
  }

  assert {
    condition     = one(aws_eks_cluster.app[0].compute_config).enabled == true && aws_eks_cluster.app[0].version == "1.35"
    error_message = "Auto Mode runs the nodes, on the version CI proves."
  }

  assert {
    condition     = aws_eks_pod_identity_association.kyverno[0].service_account == "kyverno-admission-controller" && aws_iam_role.kyverno[0].permissions_boundary == var.permissions_boundary_arn
    error_message = "Kyverno reads signatures from ECR with its own role, under the boundary."
  }

  assert {
    condition     = toset(aws_eks_access_entry.break_glass[0].kubernetes_groups) == toset(["undercover:break-glass"])
    error_message = "The break-glass role joins the group the namespace's policies let through."
  }
}

run "a_public_standalone_account_cant_have_a_cluster" {
  command = plan

  variables {
    environment = "dev"
    enabled     = true
    standalone  = true
    network     = "public"
  }

  expect_failures = [var.enabled]
}

run "the_landing_zone_must_name_the_eks_boundary" {
  command = plan

  variables {
    enabled = true
  }

  expect_failures = [aws_iam_role.cluster]
}
