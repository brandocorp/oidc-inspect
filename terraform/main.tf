terraform {
  cloud {
    organization = "brandocorp-test"

    workspaces {
      name = "countersign-demo"
    }
  }

  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "3.2.4"
    }
  }
}

resource "null_resource" "demo" {
  triggers = {
    message = "countersign demo, signed update"
  }
}
