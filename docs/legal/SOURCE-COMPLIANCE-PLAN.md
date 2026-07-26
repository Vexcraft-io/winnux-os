# Corresponding-source compliance plan

## Status

This is an implementation plan. No source offer or ISO distribution is
approved by this document.

## Collection

For the exact release candidate:

1. export the installed RPM inventory with version, architecture, declared
   license, source RPM, vendor, and repository provenance;
2. retain every corresponding source RPM and verify its checksum;
3. retain Winnux patches and all scripts needed to configure and build the
   distributed form;
4. inventory non-RPM content including boot artifacts, firmware, fonts,
   Flatpaks, application resources, and generated files;
5. map every binary component to its source and license text;
6. record anything that cannot be mapped as a release blocker.

## Delivery

Corresponding source must be controlled by Winnux for the required retention
period and be no harder for an artifact recipient to obtain than the applicable
license permits. A moving upstream URL is provenance context, not the sole
delivery mechanism.

The release page must place source instructions and notices beside the binary
artifact. Checksums bind the binary, inventory, notices, and source bundle to
the same reviewed release revision.

## Verification

An isolated auditor tests the published instructions without maintainer
credentials. The auditor verifies that:

- every shipped source-requiring binary maps to available corresponding source;
- patches, configuration, and build/install information are present when
  required;
- license texts and notices match the inventory;
- no source archive contains secrets, personal data, signing keys, or embargoed
  vulnerability material;
- unknown and blocked finding counts are zero.

## Retention

The exact retention period is an open legal decision. No release may substitute
an assumed period. Removal of source or notices is a release-management action
requiring human approval and evidence that all obligations have expired.
