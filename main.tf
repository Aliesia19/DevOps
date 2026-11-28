
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }

    minio = {
      source  = "aminueza/minio"
      version = "3.46.4"
    }

    kind = {
      source  = "tehcyx/kind"
      version = "0.11.0"
    }
  }
}

# Docker provider for Windows Docker Desktop
provider "docker" {
  host = "npipe:////.//pipe//docker_engine"
}

# MinIO provider
provider "minio" {
  minio_server   = "localhost:9000"
  minio_user     = var.minio_user
  minio_password = var.minio_password
  minio_ssl      = false

  max_retries    = 10
  retry_delay_ms = 2000
}

# Kubernetes kind provider
provider "kind" {}

# Docker images

resource "docker_image" "nginx" {
  name         = "nginx:latest"
  keep_locally = true
}

resource "docker_image" "postgres" {
  name         = "postgres:16"
  keep_locally = true
}

resource "docker_image" "minio" {
  name         = "docker.io/pgsty/silo:RELEASE.2026-11-12T00-00-00Z"
  keep_locally = true
}

# Docker networks

resource "docker_network" "public" {
  name     = "public-network"
  driver   = "bridge"
  internal = false

  ipam_config {
    subnet = "172.20.0.0/24"
  }
}

resource "docker_network" "private" {
  name     = "private-network"
  driver   = "bridge"
  internal = true

  ipam_config {
    subnet = "172.21.0.0/24"
  }
}

# Three separate Nginx web services

locals {
  nginx_services = {
    nginx_1 = 8081
    nginx_2 = 8082
    nginx_3 = 8083
  }
}

resource "docker_container" "nginx_services" {
  for_each = local.nginx_services

  name  = each.key
  image = docker_image.nginx.image_id

  ports {
    internal = 80
    external = each.value
  }

  networks_advanced {
    name = docker_network.public.name
  }

  restart = "unless-stopped"
}

# Additional Nginx container on port 8080

resource "docker_container" "nginx_main" {
  name  = "nginx-main"
  image = docker_image.nginx.image_id

  ports {
    internal = 80
    external = 8080
  }

  networks_advanced {
    name = docker_network.public.name
  }

  restart = "unless-stopped"
}

# PostgreSQL container

resource "docker_container" "postgres" {
  name  = "postgres-db"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_DB=${var.postgres_db}",
    "POSTGRES_USER=${var.postgres_user}",
    "POSTGRES_PASSWORD=${var.postgres_password}"
  ]

  ports {
    internal = 5432
    external = 5432
  }

  networks_advanced {
    name = docker_network.private.name
  }

  restart = "unless-stopped"
}

# MinIO container

resource "docker_container" "minio" {
  name  = "minio-storage"
  image = docker_image.minio.image_id

  command = [
    "server",
    "/data",
    "--console-address",
    ":9001"
  ]

  env = [
    "MINIO_ROOT_USER=${var.minio_user}",
    "MINIO_ROOT_PASSWORD=${var.minio_password}"
  ]

  ports {
    internal = 9000
    external = 9000
  }

  ports {
    internal = 9001
    external = 9001
  }

  networks_advanced {
    name = docker_network.public.name
  }

  restart = "unless-stopped"
}

# MinIO buckets

resource "minio_s3_bucket" "bucket_1" {
  bucket = "student-bucket-1"
  acl    = "private"

  depends_on = [
    docker_container.minio
  ]
}

resource "minio_s3_bucket" "bucket_2" {
  bucket = "student-bucket-2"
  acl    = "private"

  depends_on = [
    docker_container.minio
  ]
}

# Kubernetes cluster using kind

resource "kind_cluster" "local" {
  name           = "terraform-lab"
  wait_for_ready = true

  kind_config {
    kind        = "Cluster"
    api_version = "kind.x-k8s.io/v1alpha4"

    # One control-plane node

    node {
      role = "control-plane"
    }

    # Two medium worker nodes

    node {
      role = "worker"

      kubeadm_config_patches = [
        <<-EOT
        kind: JoinConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            node-labels: "node-size=medium"
        EOT
      ]
    }

    node {
      role = "worker"

      kubeadm_config_patches = [
        <<-EOT
        kind: JoinConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            node-labels: "node-size=medium"
        EOT
      ]
    }

    # Two large worker nodes

    node {
      role = "worker"

      kubeadm_config_patches = [
        <<-EOT
        kind: JoinConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            node-labels: "node-size=large"
        EOT
      ]
    }

    node {
      role = "worker"

      kubeadm_config_patches = [
        <<-EOT
        kind: JoinConfiguration
        nodeRegistration:
          kubeletExtraArgs:
            node-labels: "node-size=large"
        EOT
      ]
    }
  }
}
