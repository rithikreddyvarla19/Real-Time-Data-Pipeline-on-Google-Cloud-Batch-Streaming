terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  name_prefix = "rt-gcp-pipeline-${var.environment}"
  labels = {
    project     = "real-time-data-pipeline"
    environment = var.environment
    managed_by  = "terraform"
  }
}

