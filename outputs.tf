
output "nginx_urls" {
  description = "URLs of the three Nginx services"

  value = {
    for name, port in local.nginx_services :
    name => "http://localhost:${port}"
  }
}

output "main_nginx_url" {
  value = "http://localhost:8080"
}

output "postgres_connection" {
  value = "localhost:5432"
}

output "minio_console" {
  value = "http://localhost:9001"
}

output "minio_api" {
  value = "http://localhost:9000"
}

output "minio_buckets" {
  value = [
    minio_s3_bucket.bucket_1.bucket,
    minio_s3_bucket.bucket_2.bucket
  ]
}

output "kubernetes_cluster" {
  value = kind_cluster.local.name
}

output "docker_networks" {
  value = [
    docker_network.public.name,
    docker_network.private.name
  ]
}
