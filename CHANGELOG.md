# Changelog

All changes to the access WeWatch requests, newest first. Each entry is tagged by integration and
says what changed, why, and whether you need to act. Versioning rules: [README](README.md#versioning).

## [aws] 1.0.0 - 2026-12-01

### Added
- Trust policy allowing only WeWatch's customer-access roles (`arn:aws:iam::298166646254:role/wewatch-customer-access-*`)
  to assume the role, and only with your unique `sts:ExternalId`.
- AWS managed policy `ReadOnlyAccess` for topology, investigations and configuration checks.
- Optional inline deny policy `WeWatchDenyDataAndSecrets`, which blocks reading secrets, S3 objects,
  DynamoDB items, queue messages, stream records, Athena results, Aurora Data API queries and Lambda code.
- CloudFormation template and Terraform module that create the role, with the deny policy attached by default.

### Action required
- None. This is the first published version.
