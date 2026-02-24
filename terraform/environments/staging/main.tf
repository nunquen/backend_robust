# AWS Provider
provider "aws" {
  region  = var.aws_region
  # Only use profile if specified (empty in CI/CD, set locally)
  profile = var.aws_profile != "" ? var.aws_profile : null

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

# Random Provider (required for RDS password generation)
provider "random" {}

# Networking Module - Creates VPC, Subnets, NAT, IGW
module "networking" {
  source = "../../modules/networking"

  project_name         = var.project_name
  environment          = var.environment
  vpc_cidr            = var.vpc_cidr
  availability_zones   = var.availability_zones
  public_subnet_cidrs  = var.public_subnet_cidrs
  private_subnet_cidrs = var.private_subnet_cidrs
}

# ECR Module - Container Registry
module "ecr" {
  source = "../../modules/ecr"

  project_name = var.project_name
  environment  = var.environment
}

# ALB Module - Application Load Balancer
module "alb" {
  source = "../../modules/alb"

  project_name       = var.project_name
  environment        = var.environment
  vpc_id            = module.networking.vpc_id
  public_subnet_ids = module.networking.public_subnet_ids

  container_port              = var.container_port
  health_check_path          = var.health_check_path
  certificate_arn            = var.certificate_arn
  enable_deletion_protection = var.alb_deletion_protection

  depends_on = [module.networking]
}

# RDS Module - Creates PostgreSQL database
module "rds" {
  source = "../../modules/rds"

  project_name              = var.project_name
  environment               = var.environment
  vpc_id                   = module.networking.vpc_id
  private_subnet_ids        = module.networking.private_subnet_ids
  allowed_security_groups   = []

  engine_version           = var.db_engine_version
  instance_class           = var.db_instance_class
  allocated_storage        = var.db_allocated_storage
  database_name            = var.db_database_name
  master_username          = var.db_master_username
  multi_az                 = var.db_multi_az
  backup_retention_period  = var.db_backup_retention_period
  skip_final_snapshot      = var.db_skip_final_snapshot
  deletion_protection      = var.db_deletion_protection

  depends_on = [module.networking]
}

# Secrets Module - Manages LangSmith and OpenAI credentials
module "secrets" {
  source = "../../modules/secrets"

  project_name          = var.project_name
  environment           = var.environment
  langsmith_api_key     = var.langsmith_api_key
  openai_api_key        = var.openai_api_key
}

# ECS Module - Container orchestration
module "ecs" {
  source = "../../modules/ecs"

  project_name           = var.project_name
  environment            = var.environment
  aws_region             = var.aws_region
  vpc_id                 = module.networking.vpc_id
  private_subnet_ids     = module.networking.private_subnet_ids
  alb_security_group_id  = module.alb.alb_security_group_id
  target_group_arn       = module.alb.target_group_arn
  ecr_repository_url     = module.ecr.repository_url

  image_tag                    = var.ecs_image_tag
  container_port               = var.container_port
  health_check_path            = var.health_check_path
  task_cpu                     = var.ecs_task_cpu
  task_memory                  = var.ecs_task_memory
  desired_count                = var.ecs_desired_count
  log_level                    = var.ecs_log_level
  stand_alone_mode             = var.stand_alone_mode
  log_retention_days           = var.ecs_log_retention_days
  enable_container_insights    = var.ecs_enable_container_insights
  enable_execute_command       = var.ecs_enable_execute_command
  db_secret_arn                = module.rds.secret_arn
  langsmith_secret_arn         = module.secrets.langsmith_secret_arn
  openai_secret_arn            = module.secrets.openai_secret_arn
  extra_environment_variables  = var.ecs_extra_env_vars

  depends_on = [module.networking, module.alb, module.ecr, module.rds, module.secrets]
}

# Security Group Rule - Allow ECS to access RDS
resource "aws_security_group_rule" "rds_from_ecs" {
  type                     = "ingress"
  description              = "PostgreSQL from ECS tasks"
  from_port                = 5432
  to_port                  = 5432
  protocol                 = "tcp"
  security_group_id        = module.rds.db_security_group_id
  source_security_group_id = module.ecs.ecs_security_group_id
}
