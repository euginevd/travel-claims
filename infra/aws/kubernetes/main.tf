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
  permissions_boundary = local.boundary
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
  permissions_boundary = local.boundary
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
