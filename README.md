# BARRA2-Input-Data-Preparation

# Purpose 
This repository contains the Cylc workflow used to prepare input data required for BARRA-R2/RE2 regional reanalysis production.

The workflow automates the retrieval, processing, conversion and staging of input datasets into the formats and directory structures required by downstream BARRA-R2/RE2 workflows.

# Migration
This suite was migrated from u-cb289, https://code.metoffice.gov.uk/trac/roses-u/browser/c/b/2/8/9/trunk?rev=377337

# Workflow
The workflow can perform:
- Download ERA5 HRES land, sfc, pl, sstice data
- Download ERA5 EDA land, sfc, pl, sstice data
- Download and pre-processing IBTracs data
- Download ERA5 EDA for soil moisture data and reprocess the data
- Download ASCAT H29 soil moisture product from EUMETSAT
- Post-process downloaded ASCAT H29 SM product
