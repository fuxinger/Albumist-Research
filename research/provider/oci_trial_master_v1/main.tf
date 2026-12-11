# PLAN REVIEW ONLY. Do not Apply until owner approves exact plan, costs and teardown.
terraform {
  required_version = ">= 1.5.0, < 2.0.0"
  required_providers {
    oci = {
      source  = "oracle/oci"
      version = "= 7.32.0"
    }
  }
}

variable "tenancy_ocid" { type = string }
variable "compartment_ocid" { type = string }
variable "region" {
  type = string
  default = "eu-frankfurt-1"
  validation {
    condition = var.region == "eu-frankfurt-1"
    error_message = "Frankfurt only."
  }
}

provider "oci" { region = var.region }

data "oci_core_vcns" "existing" {
  compartment_id = var.compartment_ocid
  display_name = "albumist-research-vcn"
  state = "AVAILABLE"
}

locals {
  vcn = one(data.oci_core_vcns.existing.virtual_networks)
  tags = {
    project = "Albumist-Research"
    trial_cleanup_deadline = "2027-01-06"
    scope = "master-v1"
  }
}

data "oci_core_subnets" "existing" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
  state = "AVAILABLE"
}

data "oci_core_service_gateways" "existing" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
}

data "oci_core_nat_gateways" "existing" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
}

data "oci_core_services" "regional" {}

locals {
  service = one([for s in data.oci_core_services.regional.services : s if can(regex("^All .* Services In Oracle Services Network$", s.name))])
}

data "oci_identity_availability_domains" "regional" {
  compartment_id = var.tenancy_ocid
}

data "oci_core_images" "arm" {
  compartment_id = var.compartment_ocid
  operating_system = "Oracle Linux"
  operating_system_version = "9"
  shape = "VM.Standard.A2.Flex"
  state = "AVAILABLE"
  sort_by = "TIMECREATED"
  sort_order = "DESC"
  filter {
    name = "display_name"
    values = ["^Oracle-Linux-9.*aarch64.*"]
    regex = true
  }
}

resource "oci_core_nat_gateway" "master" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
  display_name = "albumist-trial-v1-nat"
  block_traffic = false
  freeform_tags = local.tags
  lifecycle {
    precondition {
      condition = var.compartment_ocid == var.tenancy_ocid && contains(local.vcn.cidr_blocks, "10.42.0.0/16")
      error_message = "Expected root compartment and existing Albumist VCN."
    }
    precondition {
      condition = length([for g in data.oci_core_nat_gateways.existing.nat_gateways : g if g.state != "TERMINATED" && g.display_name != "albumist-trial-v1-nat"]) == 0
      error_message = "Existing NAT gateway: review and reuse rather than duplicate."
    }
  }
}

resource "oci_core_service_gateway" "master" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
  display_name = "albumist-trial-v1-services"
  services {
    service_id = local.service.id
  }
  freeform_tags = local.tags
  lifecycle {
    precondition {
      condition = length([for g in data.oci_core_service_gateways.existing.service_gateways : g if g.state != "TERMINATED" && g.display_name != "albumist-trial-v1-services"]) == 0
      error_message = "Existing service gateway: review and reuse rather than duplicate."
    }
  }
}

resource "oci_core_route_table" "master" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
  display_name = "albumist-trial-v1-private-routes"
  freeform_tags = local.tags
  route_rules {
    destination = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"
    network_entity_id = oci_core_nat_gateway.master.id
  }
  route_rules {
    destination = local.service.cidr_block
    destination_type = "SERVICE_CIDR_BLOCK"
    network_entity_id = oci_core_service_gateway.master.id
  }
}

resource "oci_core_security_list" "master" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
  display_name = "albumist-trial-v1-no-inbound"
  freeform_tags = local.tags
  egress_security_rules {
    protocol = "6"
    destination = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"
    stateless = false
    tcp_options {
      min = 443
      max = 443
    }
  }
}

resource "oci_core_subnet" "master" {
  compartment_id = var.compartment_ocid
  vcn_id = local.vcn.id
  cidr_block = "10.42.2.0/24"
  display_name = "albumist-trial-v1-private"
  dns_label = "albresearch"
  prohibit_public_ip_on_vnic = true
  route_table_id = oci_core_route_table.master.id
  security_list_ids = [oci_core_security_list.master.id]
  freeform_tags = local.tags
  lifecycle {
    precondition {
      condition = tolist([for s in data.oci_core_subnets.existing.subnets : s.cidr_block if s.display_name != "albumist-trial-v1-private"]) == tolist(["10.42.1.0/24"])
      error_message = "Existing subnet inventory differs: review before creating private subnet."
    }
  }
}

resource "oci_core_instance" "master" {
  compartment_id = var.compartment_ocid
  availability_domain = sort([for a in data.oci_identity_availability_domains.regional.availability_domains : a.name])[0]
  display_name = "Albumist-Research-Trial-Master-v1"
  shape = "VM.Standard.A2.Flex"
  shape_config {
    ocpus = 4
    memory_in_gbs = 48
  }
  source_details {
    source_type = "image"
    source_id = data.oci_core_images.arm.images[0].id
    boot_volume_size_in_gbs = 100
    boot_volume_vpus_per_gb = 10
  }
  create_vnic_details {
    subnet_id = oci_core_subnet.master.id
    assign_public_ip = false
    assign_private_dns_record = true
  }
  agent_config {
    is_management_disabled = false
    plugins_config {
      name = "Compute Instance Run Command"
      desired_state = "ENABLED"
    }
  }
  preserve_boot_volume = false
  freeform_tags = local.tags
}

resource "oci_identity_dynamic_group" "master" {
  compartment_id = var.tenancy_ocid
  name = "AlbumistTrialMasterRunCommandV1"
  description = "Only this specific trial master"
  matching_rule = "ALL {instance.id = '${oci_core_instance.master.id}'}"
  freeform_tags = local.tags
}

resource "oci_identity_policy" "master" {
  compartment_id = var.tenancy_ocid
  name = "AlbumistTrialMasterRunCommandV1"
  description = "Allow this instance to retrieve its own Run Command tasks"
  statements = [
    "Allow dynamic-group id ${oci_identity_dynamic_group.master.id} to use instance-agent-command-execution-family in tenancy where request.instance.id = target.instance.id"
  ]
  freeform_tags = local.tags
}

output "image_name" { value = data.oci_core_images.arm.images[0].display_name }
output "master_shape" { value = oci_core_instance.master.shape }
output "master_availability_domain" { value = oci_core_instance.master.availability_domain }
output "master_instance_id" {
  value = oci_core_instance.master.id
  sensitive = true
}
# No worker, bucket, automatic research execution, public IP, or broad IAM.
# Deadline tags are NOT shutdown automation. Cost and teardown gates before Apply.
