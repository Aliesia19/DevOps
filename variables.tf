
variable "postgres_db" {
  description = "PostgreSQL database name"
  type        = string
}

variable "postgres_user" {
  description = "PostgreSQL username"
  type        = string
}

variable "postgres_password" {
  description = "PostgreSQL password"
  type        = string
  sensitive   = true
}

variable "minio_user" {
  description = "MinIO root username"
  type        = string
}

variable "minio_password" {
  description = "MinIO root password"
  type        = string
  sensitive   = true
}
