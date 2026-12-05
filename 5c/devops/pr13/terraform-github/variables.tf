variable "github_owner" {
  type = string
}

variable "collaborator_login" {
  type = string
}

variable "webhook_url" {
  type      = string
  sensitive = true
}
