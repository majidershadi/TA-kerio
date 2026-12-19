# Splunkbase listing draft

## Listing fields

| Field | Suggested value |
| --- | --- |
| App name | Majid Ershadi Add-on for Kerio Control |
| Type | Add-on |
| Package ID | `TA-kerio` |
| Version | `1.0.1` |
| License | Apache License, Version 2.0 (Apache-2.0) |
| Category | Security, if available |
| Search terms | Kerio Control, Web Proxy, syslog, search-time extraction |
| Icon | `appIcon.png` (36 × 36, included in the package) |
| Listing splash | `splunkbase-splash.png` (623 × 350, synthetic example) |

## Short description

Extract seven fields from Kerio Control Web Proxy syslog at search time. Search by client, user, method and URL without adding a regular expression to every search.

## Summary

If you already index Kerio Control Web Proxy events as `kerio:syslog`, this add-on lets you search them by client, user, request method and target. It also exposes the HTTP version, status and byte tokens exactly as the proxy recorded them.

For example, the following search counts requests by client and target. Replace `YOUR_KERIO_INDEX` with your index name.

```spl
index=YOUR_KERIO_INDEX sourcetype=kerio:syslog kerio_http_method=GET
| stats count AS requests BY src url
| sort - requests
```

## Details

The add-on applies to the Kerio Control Web Proxy payload illustrated in the included README. It creates seven native fields and exposes `src`, `url` and `http_method` through non-overwriting aliases. It preserves any existing non-null `user` and ignores the unknown-user placeholder when calculating that field.

HTTP version `0.0`, status `0` and missing byte values remain distinguishable. A raw zero carries no assumed outcome. Repeated-message notices are left intact. The add-on does not collect data, change index routing, add dashboards or supply full CIM mappings. It has no setup wizard, external services or runtime library dependencies.

This is an independently developed add-on for use with Splunk® Enterprise. It is not affiliated with or endorsed by Kerio or Splunk.

## Installation

1. Confirm that the proxy events are already searchable under `kerio:syslog`. Review existing extractions, aliases and calculated fields. Back up the current app and overrides if upgrading.
2. Install the app package on the search heads through your supported app-management method. For a search head cluster, use the deployer. Follow the reload or restart instructions for your deployment.
3. Start a new search and compare the results with the expected event structure. The add-on has no launcher entry. The README in the package includes an acceptance search, field dictionary and rollback instructions.

```spl
index=YOUR_KERIO_INDEX sourcetype=kerio:syslog
| table _time kerio_src src kerio_user_raw user kerio_http_method http_method kerio_url url kerio_http_version kerio_status_raw kerio_bytes_raw
```

## Troubleshooting

If fields are missing, check the exact sourcetype and payload, then review the effective props stanza and knowledge object visibility. If a standard field differs from a native capture, check for pre-existing fields. Missing usernames can be legitimate. When sharing an example, use a synthetic record with fictional users and targets.

## Release notes

Version 1.0.1 adds app icons, publisher and package metadata, an Apache 2.0 license and offline documentation. The setup flag now reflects a fresh installation. Search-time extraction, field aliases, unknown-user handling and permissions are unchanged from 1.0.0.

---

## Publisher checklist

Keep this checklist out of the public listing.

- Confirm that `majidershadi` in `[launcher] author` matches the publishing Splunk.com username. It was taken from the GitHub account. Confirm rights to distribute the add-on under Apache-2.0 and to use the proposed listing name. Check availability of the name and ID on Splunkbase.
- Choose hosting and download access deliberately. The existing GitHub repository is private. Avoid linking it as the only source of public documentation, downloads or support. The installer includes the full README and LICENSE.
- Choose the support model you intend to provide. For developer support, supply the monitored contact route and response policy. No support address, SLA or public issue tracker has been assumed.
- Upload the app archive only. Use the separate splash graphic as listing media. Do not upload the developer ZIP, Git bundle, inspection reports or checksum as the application package.
- Test the packaged candidate on a non-production search head. Check the README acceptance search, a known and unknown user, a pre-existing user, status zero, missing bytes and a repeated-message notice. Test upgrade and rollback. Record exact Splunk and Kerio versions and claim only those verified.
- Review Cloud write permissions before claiming Cloud compatibility. Read access is global and write access stays limited to `admin`. Any additional write role requires a separate permission decision.
- Run the current online AppInspect checks and review the results before submission. A local scan cannot establish Splunkbase approval. If any file changes, rebuild, retest and regenerate checksums and reports.

## References

- [Splunkbase file standards](https://dev.splunk.com/enterprise/docs/releaseapps/splunkbase/approvalcriteria/)
- [Naming conventions](https://dev.splunk.com/enterprise/docs/releaseapps/splunkbase/namingguidelines/)
- [Listing and hosting choices](https://dev.splunk.com/enterprise/docs/releaseapps/splunkbase/submit-splunkbase-apps/configure-app-information/)
- [Release information](https://dev.splunk.com/enterprise/docs/releaseapps/splunkbase/submit-splunkbase-apps/configure-release-information/)
- [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
