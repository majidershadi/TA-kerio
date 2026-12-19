# Changelog

## 1.0.0

Initial validated release for the observed Kerio Control Web Proxy format.

- Extract seven fields at search time for `kerio:syslog`.
- Expose `src`, `url` and `http_method` through `ASNEW` aliases.
- Preserve an existing user and treat a raw `-` as unknown.
- Retain HTTP version `0.0`, raw status `0` and both zero and dash byte tokens.
- Leave repeated-message notices unmatched by the Web Proxy expression.
