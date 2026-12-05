terraform {
  required_version = ">= 1.9.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.75.0"
    }
  }
}

# Offline test fixture. Run terraform test with the mock, never terraform apply.
provider "aws" {
  region = "ap-southeast-2"
}

resource "aws_vpc" "spoke" {
  cidr_block = "10.80.0.0/16"
  tags       = { Name = "foundations-mock-only" }
}

resource "aws_subnet" "app" {
  vpc_id                  = aws_vpc.spoke.id
  cidr_block              = "10.80.4.0/24"
  map_public_ip_on_launch = false
}

resource "aws_route_table" "isolated" {
  vpc_id = aws_vpc.spoke.id
}

resource "aws_route_table_association" "app" {
  subnet_id      = aws_subnet.app.id
  route_table_id = aws_route_table.isolated.id
}
