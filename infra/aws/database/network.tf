# DSQL through its own endpoint in the platform's private subnets (decision 38), so the api's
# connections never leave the network. The endpoint's hostname differs from the public one:
# <cluster>.<service id>.<region>.on.aws, with private DNS on. A standalone account with NETWORK_MODE=public uses the public one.
locals {
  # com.amazonaws.<region>.dsql-xxxx: the last part names the cluster's endpoint service.
  dsql_service = element(split(".", aws_dsql_cluster.records.vpc_endpoint_service_name), 3)
  dsql_host = (local.private
    ? "${aws_dsql_cluster.records.identifier}.${local.dsql_service}.${var.region}.on.aws"
  : "${aws_dsql_cluster.records.identifier}.dsql.${var.region}.on.aws")
}

# Only PostgreSQL, only from inside the network.
resource "aws_security_group" "dsql" {
  count = local.private ? 1 : 0

  name        = "${local.prefix}-dsql"
  description = "PostgreSQL to Aurora DSQL from the workload network"
  vpc_id      = module.vended.vpc_id

  ingress {
    description = "PostgreSQL from the workload network"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = [module.vended.vpc_cidr]
  }
}

resource "aws_vpc_endpoint" "dsql" {
  count = local.private ? 1 : 0

  vpc_id              = module.vended.vpc_id
  service_name        = aws_dsql_cluster.records.vpc_endpoint_service_name
  vpc_endpoint_type   = "Interface"
  subnet_ids          = module.vended.subnet_ids
  security_group_ids  = [aws_security_group.dsql[0].id]
  private_dns_enabled = true
  tags                = { Name = "${local.prefix}-dsql" }
}
