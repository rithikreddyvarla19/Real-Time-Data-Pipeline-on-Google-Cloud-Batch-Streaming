variable "project_id" {
  description = "Google Cloud project ID."
  type        = string
}

variable "region" {
  description = "Primary Google Cloud region."
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Deployment environment name."
  type        = string
  default     = "prod"
}

variable "bucket_name" {
  description = "Globally unique data lake bucket name."
  type        = string
}

variable "db_password" {
  description = "Cloud SQL PostgreSQL password. Pass through a secret manager or TF_VAR_db_password."
  type        = string
  sensitive   = true
}

