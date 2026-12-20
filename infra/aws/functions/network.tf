# Where this unit's code runs: the landing zone's private subnets, reaching AWS through VPC endpoints and
# anything else through the platform's egress. A standalone account may have no VPC (decisions 36 and 80).

# Nothing comes in; out, only HTTPS (through the endpoints or the egress) and PostgreSQL to DSQL's endpoint.
# trivy:ignore:AWS-0104 out through the platform's egress, which an enterprise inspects centrally
resource "aws_security_group" "workload" {
  #checkov:skip=CKV2_AWS_5: attached to the functions through a dynamic block the check can't follow
  count = local.private ? 1 : 0

  name        = "${var.project}-${var.environment}-functions"
  description = "Outbound HTTPS and PostgreSQL for the ${var.project} functions"
  vpc_id      = module.vended.vpc_id

  egress {
    description = "HTTPS to AWS services and the app URLs"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "PostgreSQL to the Aurora DSQL endpoint"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = [module.vended.vpc_cidr]
  }
}
