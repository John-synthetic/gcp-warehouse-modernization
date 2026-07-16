terraform {
  required_version = ">= 1.6"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_bigquery_dataset" "raw" {
  dataset_id = "raw"
  location   = var.location
}

resource "google_bigquery_dataset" "analytics" {
  dataset_id = "analytics"
  location   = var.location
}

resource "google_storage_bucket" "landing" {
  name                        = "${var.project_id}-data-landing"
  location                    = var.location
  uniform_bucket_level_access = true
  versioning {
    enabled = true
  }
}

resource "google_pubsub_topic" "migration_events" {
  name = "migration-events"
}
