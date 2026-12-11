# Empty supporting resources only. No job run, model deployment or data upload.
# Plan-only draft; confirm all charges and IAM before apply.
variable "prepare_data_science" {
  type = bool
  default = true
}
variable "prepare_object_storage" {
  type = bool
  default = true
}

resource "oci_datascience_project" "research" {
  count = var.prepare_data_science ? 1 : 0
  compartment_id = var.compartment_ocid
  display_name = "Albumist-Research-Trial-v1"
  description = "Empty project; jobs require separate budget and scientific authorization."
  freeform_tags = local.tags
}

data "oci_objectstorage_namespace" "research" {
  count = var.prepare_object_storage ? 1 : 0
  compartment_id = var.compartment_ocid
}

resource "oci_objectstorage_bucket" "research" {
  count = var.prepare_object_storage ? 1 : 0
  compartment_id = var.compartment_ocid
  namespace = data.oci_objectstorage_namespace.research[0].namespace
  name = "albumist-research-trial-v1"
  access_type = "NoPublicAccess"
  storage_tier = "Standard"
  versioning = "Disabled"
  auto_tiering = "Disabled"
  object_events_enabled = false
  freeform_tags = local.tags
}
# No blanket bucket permissions. Grant exact required access after review.
# Export and verify authorized objects before removing the bucket; no automatic purge.

output "data_science_project_id" {
  value = var.prepare_data_science ? oci_datascience_project.research[0].id : null
  sensitive = true
}
output "private_bucket_name" {
  value = var.prepare_object_storage ? oci_objectstorage_bucket.research[0].name : null
}
