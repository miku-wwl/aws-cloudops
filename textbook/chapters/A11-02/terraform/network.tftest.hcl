mock_provider "aws" {
  mock_resource "aws_vpc" {
    defaults = { id = "vpc-0a111111111111111" }
  }
  mock_resource "aws_subnet" {
    defaults = { id = "subnet-0b222222222222222" }
  }
  mock_resource "aws_route_table" {
    defaults = { id = "rtb-0c333333333333333" }
  }
}

run "planned_spoke_is_private" {
  command = plan
  assert {
    condition     = aws_subnet.app.cidr_block == "10.80.4.0/24" && !aws_subnet.app.map_public_ip_on_launch
    error_message = "The workload subnet should be private and inside the spoke allocation."
  }
}

run "subnet_has_explicit_table" {
  command = apply
  assert {
    condition     = aws_route_table_association.app.route_table_id == aws_route_table.isolated.id && aws_route_table_association.app.subnet_id == aws_subnet.app.id
    error_message = "The subnet must explicitly use the workload table."
  }
}
