# Decision 97: the EKS cluster for the app's Kubernetes runtime, the AWS twin of the kind cluster CI proves the app
# on. EKS Auto Mode runs the nodes, storage and load balancers, so the unit holds no node groups or add-ons. The
# API endpoint is private, sign-in is by IAM access entries only, and the control plane's API, audit and sign-in
# logs go to CloudWatch. Argo CD and Kyverno go on from their pinned manifests (scripts/cluster-platform.sh),
# then Argo CD syncs deploy/argocd/eks. Implemented, not deployed: nothing is made unless var.enabled is true.
locals {
  on   = var.enabled ? 1 : 0
  name = "${var.project}-${var.environment}"
}


data "aws_partition" "current" {}

data "aws_caller_identity" "current" {}

# The control plane's role, with the policies Auto Mode needs to run nodes, volumes, load balancers and networking.
resource "aws_iam_role" "cluster" {
  count = local.on

  name                 = "${local.name}-eks-cluster"
  permissions_boundary = local.eks_boundary

  lifecycle {
    precondition {
      condition     = local.eks_boundary != ""
      error_message = "On the landing zone, the cluster needs eks_permissions_boundary_arn (EKS_PERMISSIONS_BOUNDARY_ARN)."
    }
  }
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "eks.amazonaws.com" }
      Action    = ["sts:AssumeRole", "sts:TagSession"]
    }]
  })
}

resource "aws_iam_role_policy_attachment" "cluster" {
  for_each = var.enabled ? toset([
    "AmazonEKSClusterPolicy",
    "AmazonEKSComputePolicy",
    "AmazonEKSBlockStoragePolicy",
    "AmazonEKSLoadBalancingPolicy",
    "AmazonEKSNetworkingPolicy",
  ]) : toset([])

  role       = aws_iam_role.cluster[0].name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/${each.key}"
}

# The nodes' role: join the cluster and pull images, nothing more.
resource "aws_iam_role" "node" {
  count = local.on

  name                 = "${local.name}-eks-node"
  permissions_boundary = local.eks_boundary
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "node" {
  for_each = var.enabled ? toset([
    "AmazonEKSWorkerNodeMinimalPolicy",
    "AmazonEC2ContainerRegistryPullOnly",
  ]) : toset([])

  role       = aws_iam_role.node[0].name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/${each.key}"
}

# Made before the cluster, so its logs land encrypted and expire.
resource "aws_cloudwatch_log_group" "cluster" {
  count = local.on

  name              = "/aws/eks/${local.name}/cluster"
  retention_in_days = 365
  kms_key_id        = local.data_key
}

resource "aws_eks_cluster" "app" {
  #checkov:skip=CKV_AWS_58: Kubernetes secrets are envelope-encrypted by default; the vended key is used when there is one
  count = local.on

  name     = local.name
  version  = var.kubernetes_version
  role_arn = aws_iam_role.cluster[0].arn

  # Auto Mode: EKS runs the nodes, storage and load balancers, and the add-ons they need.
  bootstrap_self_managed_addons = false
  compute_config {
    enabled       = true
    node_pools    = ["general-purpose"]
    node_role_arn = aws_iam_role.node[0].arn
  }
  kubernetes_network_config {
    elastic_load_balancing {
      enabled = true
    }
  }
  storage_config {
    block_storage {
      enabled = true
    }
  }

  # Reached only from inside the VPC, as the platform's runners and the break-glass role do.
  vpc_config {
    subnet_ids              = local.subnets
    endpoint_private_access = true
    endpoint_public_access  = false
  }

  # IAM access entries only: no aws-auth ConfigMap, and the role that made the cluster isn't an admin by default.
  access_config {
    authentication_mode                         = "API"
    bootstrap_cluster_creator_admin_permissions = false
  }

  dynamic "encryption_config" {
    for_each = local.data_key == null ? [] : [local.data_key]
    content {
      resources = ["secrets"]
      provider {
        key_arn = encryption_config.value
      }
    }
  }

  enabled_cluster_log_types = ["api", "audit", "authenticator"]

  upgrade_policy {
    support_type = "STANDARD"
  }

  depends_on = [aws_iam_role_policy_attachment.cluster, aws_cloudwatch_log_group.cluster]
}

# The pipeline's deploy role installs Argo CD and Kyverno; after that, Argo CD's controller changes the app.
resource "aws_eks_access_entry" "deploy" {
  count = local.on

  cluster_name  = aws_eks_cluster.app[0].name
  principal_arn = module.vended.deploy_role_arn
}

resource "aws_eks_access_policy_association" "deploy" {
  count = local.on

  cluster_name  = aws_eks_cluster.app[0].name
  principal_arn = aws_eks_access_entry.deploy[0].principal_arn
  policy_arn    = "arn:${data.aws_partition.current.partition}:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy"

  access_scope {
    type = "cluster"
  }
}

# Break-glass: the role's holders join the group the namespace's policies let through (break-glass.yaml). No
# access policy: the RoleBinding there gives the group edit on undercover, and nothing else.
resource "aws_eks_access_entry" "break_glass" {
  count = var.enabled && var.break_glass_role_arn != "" ? 1 : 0

  cluster_name      = aws_eks_cluster.app[0].name
  principal_arn     = var.break_glass_role_arn
  kubernetes_groups = ["undercover:break-glass"]
}

# Kyverno reads each image's signature and attestations from ECR (deploy/k8s/eks/policies), with a role of its own
# through EKS Pod Identity: pull the project's images, nothing else.
resource "aws_iam_role" "kyverno" {
  count = local.on

  name                 = "${local.name}-eks-kyverno"
  permissions_boundary = local.boundary
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "pods.eks.amazonaws.com" }
      Action    = ["sts:AssumeRole", "sts:TagSession"]
    }]
  })
}

resource "aws_iam_role_policy" "kyverno" {
  count = local.on

  name = "read-signatures"
  role = aws_iam_role.kyverno[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
        Resource = "arn:${data.aws_partition.current.partition}:ecr:${var.region}:${data.aws_caller_identity.current.account_id}:repository/${var.project}/*"
      },
      {
        Effect   = "Allow"
        Action   = "ecr:GetAuthorizationToken"
        Resource = "*"
      },
    ]
  })
}

resource "aws_eks_pod_identity_association" "kyverno" {
  count = local.on

  cluster_name    = aws_eks_cluster.app[0].name
  namespace       = "kyverno"
  service_account = "kyverno-admission-controller"
  role_arn        = aws_iam_role.kyverno[0].arn
}

# The app on EKS (deploy/k8s/eks/app): the api, the agent and the Copilot each read their settings from a parameter
# of their own (APP_SECRET) with a role of their own through Pod Identity, and the agent and the Copilot call Claude
# on Bedrock with it. The context layer and the database reach no AWS service, so they have none. Each role's trust
# names this cluster's namespace and service account, so no other pod can take it.
locals {
  sonnet    = module.vended.models["claude-sonnet-5-5"]
  haiku     = module.vended.models["claude-haiku-5-5"]
  opus      = module.vended.models["claude-opus-5-5"]
  fable     = module.vended.models["claude-fable-5-2"]
  audiences = { customers = "CUSTOMER", staff = "STAFF", engineering = "ENGINEERING" }
  # The settings each reads at start (APP_SECRET), beside what its manifest sets: names, IDs and profile ARNs,
  # never a secret. The api checks each audience's Cognito tokens, as on Lambda (functions unit).
  settings = {
    api = !var.enabled ? {} : merge(
      { for name, prefix in local.audiences : "${prefix}_TOKEN_ISSUER" => "https://cognito-idp.${var.region}.amazonaws.com/${one(data.aws_cognito_user_pools.audience[name].ids)}" },
      { for name, prefix in local.audiences : "${prefix}_TOKEN_AUDIENCE" => one(data.aws_cognito_user_pool_clients.audience[name].client_ids) },
      { OFFERED_MODELS = join(",", compact(["claude-sonnet-5-5", "claude-haiku-5-5", local.opus == "" ? "" : "claude-opus-5-5", local.fable == "" ? "" : "claude-fable-5-2"])) },
    )
    agent = {
      MODEL_PROVIDER   = "bedrock"
      AWS_REGION       = var.region
      CLAIM_MODEL      = local.sonnet
      IMPROVER_MODEL   = local.sonnet
      SCREENING_MODEL  = local.haiku
      SPECIALIST_MODEL = local.haiku
      DRAFTING_MODEL   = local.haiku
      MODEL_PROFILES   = module.vended.model_profiles
      EXTRA_MODELS     = join(",", compact([local.opus, local.fable]))
    }
    copilot = {
      MODEL_PROVIDER = "bedrock"
      AWS_REGION     = var.region
      COPILOT_MODEL  = local.sonnet
      MODEL_PROFILES = module.vended.model_profiles
    }
  }
  callers       = var.enabled ? toset(["api", "agent", "copilot"]) : toset([])
  model_callers = var.enabled ? toset(["agent", "copilot"]) : toset([])
}

data "aws_cognito_user_pools" "audience" {
  for_each = var.enabled ? local.audiences : {}

  name = "${local.name}-${each.key}"
}

data "aws_cognito_user_pool_clients" "audience" {
  for_each = var.enabled ? local.audiences : {}

  user_pool_id = one(data.aws_cognito_user_pools.audience[each.key].ids)
}

resource "aws_ssm_parameter" "models" {
  #checkov:skip=CKV2_AWS_34: model names and profile ARNs, not secrets; the app parameter keeps the secrets
  for_each = local.callers

  name  = "/${var.project}/${var.environment}/k8s/${each.key}"
  type  = "String"
  value = jsonencode(local.settings[each.key])
}

resource "aws_iam_role" "model_caller" {
  for_each = local.callers

  name                 = "${local.name}-eks-${each.key}"
  permissions_boundary = local.boundary
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "pods.eks.amazonaws.com" }
      Action    = ["sts:AssumeRole", "sts:TagSession"]
      Condition = {
        StringEquals = {
          "aws:SourceAccount"                         = data.aws_caller_identity.current.account_id
          "aws:RequestTag/eks-cluster-name"           = aws_eks_cluster.app[0].name
          "aws:RequestTag/kubernetes-namespace"       = "undercover"
          "aws:RequestTag/kubernetes-service-account" = each.key
        }
      }
    }]
  })
}

resource "aws_iam_role_policy" "model_caller" {
  for_each = local.callers

  name = "settings-and-models"
  role = aws_iam_role.model_caller[each.key].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat(contains(local.model_callers, each.key) ? [
      {
        Effect = "Allow"
        Action = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"]
        Resource = concat(module.vended.model_profile_arns, [
          # Australia only, as the agent unit: the au. profiles and the models in the two Regions they route to.
          "arn:${data.aws_partition.current.partition}:bedrock:ap-southeast-2::foundation-model/anthropic.claude-*",
          "arn:${data.aws_partition.current.partition}:bedrock:ap-southeast-4::foundation-model/anthropic.claude-*",
          "arn:${data.aws_partition.current.partition}:bedrock:${var.region}:${data.aws_caller_identity.current.account_id}:inference-profile/au.anthropic.claude-*",
        ])
      },
      ] : [], [
      {
        Effect   = "Allow"
        Action   = "ssm:GetParameter"
        Resource = "arn:${data.aws_partition.current.partition}:ssm:${var.region}:${data.aws_caller_identity.current.account_id}:parameter${aws_ssm_parameter.models[each.key].name}"
      },
    ])
  })
}

resource "aws_eks_pod_identity_association" "model_caller" {
  for_each = local.callers

  cluster_name    = aws_eks_cluster.app[0].name
  namespace       = "undercover"
  service_account = each.key
  role_arn        = aws_iam_role.model_caller[each.key].arn
}

