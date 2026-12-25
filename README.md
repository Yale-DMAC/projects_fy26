# SCMS FY26 Project Repo
Last updated 12/25/2026 by Will Nyarko

## Overview
These are projects and tasks worked on by the SCMS unit during the Fiscal Year July 2025 - June 2026.  
- Please use the [Documentation Template](Doc_Template.md) as a README.md in your project folder for the creation of Project Documentation.
- Please add basic details about your project folders down below.

## Directory
| Name | Contributors | System | Notes |
| ---- | ------------ | ------ | ---- |
| [Digital Object Reports](/digital_object_reports) | Kylene Hutchinson | ArchivesSpace | A custom report for the ArchivesSpace report jobs |
| [Expired Access Notes Report](/expired_access_notes_report) | Kylene Hutchinson | ArchivesSpace | A custom report for the ArchivesSpace report jobs |
| [Papyri Top Containers](/papyri_top_containers) | Kylene Hutchinson | ArchivesSpace | Adds top containers and updates archival objects based on a csv | 
| [Google Drive Digital Objects](/google_drive_digital_objects) | Kylene Hutchinson | ArchivesSpace | A report of all digital objects with a google drive url |
| [Preservica DCS Report](/preservica_dcs_report) | Kylene Hutchinson | ArchivesSpace | A custom report for the ArchivesSpace report jobs |
| [Single Item Manuscripts](/single_item_manuscripts) | Kylene Hutchinson | Alma | Update of selected single item manuscripts. |
| [Local Access Restriction Notes Report](/local_access_restriction_notes_report) | Kylene Hutchinson | ArchivesSpace | Report of Collection level records with a local access restriction. |
| [YCBA Instances](/ycba_instances) | Kylene Hutchinson | ArchivesSpace | Reads a csv and creates top containers to attach to relevant archival objects. |
| [Divinity Adhoc Update](/divinity_adhoc) | Kylene Hutchinson | ArchivesSpace | Create a report of digital objects with the old adhoc url then update digital objects with new adhoc url. |
| [Resource Report](/resource_report) | Kylene Hutchinson | ArchivesSpace | Creates a report about a specific resource. |
| [Goobi Export Report](/goobi_export_report) | Kylene Hutchinson | ArchivesSpace | Recreates the Goobi Export report but with certain fields fixed. |
| [DBText Migration](/dbtext) | Kylene Hutchinson | ArchivesSpace | Migrates XML records in ArchivesSpace for DBText. |
| [Label Generator — Boxes without folders](/label_generator_boxes_without_folders) | Will Nyarko | Label Generator (ArchivesSpace) | RITM0431484. Leave folder details off box labels by default, show numbers or ranges, or show a count. The choice leaves folder labels unchanged. |
| [Label Generator — Code access and staff instructions](/label_generator_code_access_and_instructions) | Will Nyarko | Label Generator (ArchivesSpace) | INC3225881. Find out when the guided tool asks about folder numbering. Includes links to the source code and staff guides for both interfaces. |
| [Finding Aid Validation](/finding_aid_validation) | Will Nyarko | ArchivesSpace / EAD3 | RITM0416134. Corrected a scope note and restored nightly publication of all 262 components of the Pugin family archive (MSS 44). |
| [Yale Custom Spreadsheet Errors — Haas](/yale_custom_spreadsheet_errors_haas) | Will Nyarko | Excel / oXygen / ArchivesSpace | RITM0410969. Diagnosed a nonbreaking space that blocked Excel-to-EAD conversion and showed how missing template names cause a second failure. |
| [Fini Correspondence](/fini_correspondence) | Will Nyarko | Excel / oXygen / ArchivesSpace | RITM0425765. Scans workbooks and XML for nonbreaking spaces in date fields and missing hierarchy levels that can leave titles out of EAD. |
| [Missing Subseries Title — Lex Hixon Papers](/missing_subseries_title) | Will Nyarko | ArchivesSpace / EAD3 | RITM0423834. Traced a missing subseries title from its child record, restored it through the ArchivesSpace API and verified that the surrounding description remained unchanged. |
| [Title Tag Remediation — Lex Hixon Papers](/title_tag_remediation) | Will Nyarko | ArchivesSpace / EAD3 / Python | RITM0423783. Removed inline title markup from 86 archival object titles to restore breadcrumb text. Includes a Python utility for comparing titles and hierarchy across EAD3 exports. |
| [Agent Record Name Headings](/agent_record_name_headings) | Will Nyarko | ArchivesSpace / ArchivesSpace API | RITM0417336. Traced how dates enter automatically generated personal name headings and verified that archivists can maintain a shorter Sort Name while preserving Dates of Existence. |
| [PDF Request Functionality](/pdf_request_functionality) | Will Nyarko | EAD / oXygen / Apache FOP / Aeon / Python | RITM0418641. Investigated Aeon links in PDF finding aids. Includes an offline utility that counts request destinations and flags missing routing fields without displaying request data. |
| [Bibliographic Book Size Analysis](/bibliographic_book_size_analysis) | Will Nyarko | Alma / MARCXML / Python | RITM0417097. Identified unusually small and large books for an exhibition using MARC 300 `$c` dimensions. Includes an offline Python tool, sample records and tests. |
| [Analytic Record Location](/analytic_record_location) | Will Nyarko | Alma / MARC Holdings | RITM0410633. Investigated why a search for 76 analytic records returned 80 holdings. Includes a checklist for verifying record scope and location codes before a batch change. |
| [YCBA Born-Digital Extents](/ycba_born_digital_extents) | Will Nyarko | ArchivesSpace / Python | RITM0389013. Reported collection-level extents for YCBA Institutional Archives. Includes an offline tool and fictional examples showing how to distinguish recorded digital size from born-digital content. |
| [Osborn Collection Metadata](/osborn_collection_metadata) | Will Nyarko, Alicia Detelich | Voyager / Alma / ArchivesSpace / Python | RITM0408305. Compared bibliographic records, collection descriptions and accessions for the Osborn Collection. Includes an offline tool and fictional examples for checking finding-aid links and ambiguous call numbers. |
| [MSSA and BRBL Microfilm Report](/mssa_brbl_microfilm_report) | Will Nyarko | ArchivesSpace / Python | RITM0415051. Identified 280 collection descriptions for review of microfilm access and reproduction instructions. Includes an offline search tool and fictional examples that preserve each note’s wording and field. |
| [Rights and Wrongs — Bulk Archival Object Updates (MS 1821)](/rights_and_wrongs_bulk_archival_object_updates) | Will Nyarko | ArchivesSpace / EAD3 / Python | INC3249050. Compared 2,135 archival objects with a legacy tape inventory. Includes an offline example showing how to review descriptions and item barcodes separately. Updates remain pending. |
| [Fortunoff — Restoring Personal Names Across ArchivesSpace, Alma and Discovery Systems](/fortunoff_agent_records) | Will Nyarko | ArchivesSpace / Alma / Quicksearch / Python | RITM0414138. Follow a name correction through agent merges, related citations, catalog fields and search. Two offline checkers use fictional records to show what must survive a correction and when to pause for review. |
| [Reviewing ArchivesSpace Digital Object Documentation](/archivespace_digital_object_documentation_review) | Will Nyarko | ArchivesSpace / Preservica | INC3240395. Reviewed two manual sections on creating and linking Digital Objects. Includes a guide for checking when staff should edit a record and when to follow a synchronization workflow. |
