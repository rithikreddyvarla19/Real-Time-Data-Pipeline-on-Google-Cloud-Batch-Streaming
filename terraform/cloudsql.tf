resource "google_sql_database_instance" "postgres" {
  name             = "${local.name_prefix}-postgres"
  database_version = "POSTGRES_16"
  region           = var.region

  settings {
    tier              = "db-f1-micro"
    availability_type = "ZONAL"
    disk_size         = 20
    disk_type         = "PD_SSD"
    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
    }
    ip_configuration {
      ipv4_enabled = false
    }
  }

  deletion_protection = true
}

resource "google_sql_database" "pipeline" {
  name     = "pipeline"
  instance = google_sql_database_instance.postgres.name
}

resource "google_sql_user" "pipeline_user" {
  name     = "pipeline_user"
  instance = google_sql_database_instance.postgres.name
  password = var.db_password
}

