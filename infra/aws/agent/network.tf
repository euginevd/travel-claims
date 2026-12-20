# Where this unit's code runs: the landing zone's private subnets, reaching AWS through VPC endpoints and
# anything else through the platform's egress. A standalone account may have no VPC (decisions 36 and 80).

# Nothing comes in; out, only HTTPS, through the endpoints or the egress.
# trivy:ignore:AWS-0104 out through the platform's egress, which an enterprise inspects centrally
resource "aws_security_group" "workload" {
  #checkov:skip=CKV2_AWS_5: attached to the agent's runtime through a dynamic block the check can't follow
  count = local.private ? 1 : 0

  name        = "${var.project}-${var.environment}-agent"
  description = "Outbound HTTPS for the ${var.project} agent"
  vpc_id      = module.vended.vpc_id

  egress {
    description = "HTTPS to AWS services and the app URLs"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

}

# Lookup programs reach only the VPC endpoints (the gateway among them), never the internet, so a
# program can't send out what the model has read (R24).
resource "aws_security_group" "programs" {
  #checkov:skip=CKV2_AWS_5: attached to Code Interpreter through a dynamic block the check can't follow
  count = local.private && var.code_execution ? 1 : 0

  name        = "${var.project}-${var.environment}-programs"
  description = "HTTPS to the VPC endpoints only, for the ${var.project} lookup programs"
  vpc_id      = module.vended.vpc_id

  egress {
    description = "HTTPS to the VPC endpoints"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [module.vended.vpc_cidr]
  }
}
