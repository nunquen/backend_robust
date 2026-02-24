output "langsmith_secret_arn" {
  description = "ARN of the LangSmith credentials secret"
  value       = aws_secretsmanager_secret.langsmith.arn
}

output "langsmith_secret_id" {
  description = "ID of the LangSmith credentials secret"
  value       = aws_secretsmanager_secret.langsmith.id
}

output "openai_secret_arn" {
  description = "ARN of the OpenAI credentials secret"
  value       = aws_secretsmanager_secret.openai.arn
}

output "openai_secret_id" {
  description = "ID of the OpenAI credentials secret"
  value       = aws_secretsmanager_secret.openai.id
}
