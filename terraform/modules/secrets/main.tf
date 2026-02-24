# LangSmith Secrets Manager
resource "aws_secretsmanager_secret" "langsmith" {
  name                    = "${var.project_name}-${var.environment}-langsmith-credentials"
  description             = "LangSmith API credentials for ${var.environment} environment"
  recovery_window_in_days = 7

  tags = {
    Name        = "${var.project_name}-${var.environment}-langsmith-credentials"
    Environment = var.environment
  }
}

resource "aws_secretsmanager_secret_version" "langsmith" {
  secret_id = aws_secretsmanager_secret.langsmith.id
  secret_string = jsonencode({
    langsmith_api_key = var.langsmith_api_key
  })
}

# OpenAI Secrets Manager
resource "aws_secretsmanager_secret" "openai" {
  name                    = "${var.project_name}-${var.environment}-openai-credentials"
  description             = "OpenAI API credentials for ${var.environment} environment"
  recovery_window_in_days = 7

  tags = {
    Name        = "${var.project_name}-${var.environment}-openai-credentials"
    Environment = var.environment
  }
}

resource "aws_secretsmanager_secret_version" "openai" {
  secret_id = aws_secretsmanager_secret.openai.id
  secret_string = jsonencode({
    openai_api_key = var.openai_api_key
  })
}
