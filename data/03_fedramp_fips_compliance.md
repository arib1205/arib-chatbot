# Arib Patel: FedRAMP and FIPS Security Compliance Work at Citrix

As part of the Citrix Secure Private Access (SPA) team, Arib Alimuddin Patel led security and compliance initiatives aimed at supporting FedRAMP.

## FIPS compliance for the first SPA service

- Led the implementation of FIPS compliance for the first SPA service and its container image.
- This supported FedRAMP requirements and enabled the SPA cloud to be offered to customers who require FedRAMP-level security.

## Reusable FIPS Docker image pattern

- Developed a reusable Docker image pattern that integrates the OpenSSL 3 FIPS provider on Ubuntu 22.04.
- Added automated checks that verify FIPS mode is active and reject non-approved algorithms such as MD5.
- The pattern was adopted by about 12 services.

## Why it matters

FedRAMP-level customers (for example, government-related organizations) require validated cryptography. A reusable, tested image pattern let many teams get FIPS-compliant containers without redoing the work for each service.

## Related skills

FIPS, FedRAMP, OpenSSL, Docker, Ubuntu (Linux), CVE remediation, security and compliance engineering.
