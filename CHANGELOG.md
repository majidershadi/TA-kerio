# Changelog

## 1.0.1

- Add package identity, publisher metadata and standard and high-resolution icons.
- Set the installation flag to indicate that no setup has run. No setup wizard is required.
- Include the Apache 2.0 license and installation, validation and rollback instructions in the archive.
- Verify icon dimensions, release metadata and the license during packaging.
- Retain the 1.0.0 extraction and permissions without changes.

## 1.0.0

Initial validated release for the observed Kerio Control Web Proxy format.

- Extract seven fields at search time for `kerio:syslog`.
- Expose `src`, `url` and `http_method` through `ASNEW` aliases.
- Preserve an existing user and treat a raw `-` as unknown.
- Retain HTTP version `0.0`, raw status `0` and both zero and dash byte tokens.
- Leave repeated-message notices unmatched by the Web Proxy expression.
