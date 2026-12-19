# Majid Ershadi Add-on for Kerio Control

TA-kerio 1.0.1 extracts Web Proxy fields from Kerio Control syslog events at search time. Search existing data with `sourcetype=kerio:syslog` and use the fields directly, without adding `rex` or `spath` to each search.

This custom add-on is independent of Kerio and Splunk. Prior field validation covered a specific Web Proxy format. Compatibility with other formats and versions is unverified. No certification, Splunkbase approval or full CIM compliance is claimed.

## Upgrade from 1.0.0

The package keeps the same app directory, sourcetype, extraction, aliases, calculated user field and permissions. Version 1.0.1 adds listing metadata, artwork, offline documentation and licensing. Back up any local overrides before upgrading in place. The packaged setup flag is false because no setup has run. There is no setup screen or navigation item. This add-on makes no outbound calls and stores no credentials.

## Input and scope

The events must already be indexed with the expected sourcetype. A syslog header can precede this synthetic payload.

```text
KerioControl - - -  client.example - - [04/Dec/2026:14:14:12 +0300] "GET http://portal.example/generate_204 HTTP/0.0" 0 0
```

The sample uses a fictional client token. The extraction looks for the literal KerioControl marker and three dashes, a client token, a dash, a user token, a bracketed timestamp, a quoted request, a status and a byte token. The method uses uppercase letters. Targets and user tokens cannot contain whitespace. The expression can match part of an event and does not validate addresses, URLs, HTTP versions or status codes. Repeated-message notices do not match this structure and remain separate events. The add-on does not reconstruct the original messages.

## Fields

| Native capture | Search field | Interpretation |
| --- | --- | --- |
| `kerio_src` | `src` | Client address token from the proxy message |
| `kerio_user_raw` | `user` | The raw dash means unknown. A non-null existing user takes precedence. |
| `kerio_http_method` | `http_method` | Request method, including CONNECT, GET and POST |
| `kerio_url` | `url` | Recorded target. A CONNECT 200 does not establish that a later web request succeeded. |
| `kerio_http_version` | — | Version token, including `0.0` |
| `kerio_status_raw` | — | Three digits or a single `0`. Keep zero as recorded without assigning an HTTP result or a failure. |
| `kerio_bytes_raw` | — | Digits or a literal `-`. Direction and precise meaning are unverified. |

The three `ASNEW` aliases preserve existing targets. The calculated field `EVAL-user` uses `coalesce` to keep the current user, falling back to a known proxy identity. With no existing user, a raw dash leaves the user null.

This version defines no mappings for `status`, `bytes`, `action`, `dest`, `url_domain` or `dest_port`. It never infers a destination IP. It supplies no inputs, routing, index-time parsing, event types, tags or data model membership.

## Install

1. Confirm you have app-management rights and search access to the indexed data. Check for an existing `TA-kerio` and preserve prior configuration. Review competing props, aliases, calculated fields and permissions. The included metadata exports objects system-wide with read access for all roles and write access for admin. On Splunk Cloud, review whether the available roles meet your administration needs.
2. Verify the archive checksum from the folder containing both release files with `sha256sum -c TA-kerio-1.0.1.tar.gz.sha256`. Inspect the contents with `tar -tzf TA-kerio-1.0.1.tar.gz`. Install the app archive only. A repository source ZIP also includes development files.
3. On a standalone search head, use the supported app installation workflow to install the archive. For a search head cluster, stage the extracted `TA-kerio/` on the deployer and use the supported cluster bundle workflow. Verify ownership and access for the Splunk service account.
4. Start a new search in an app context where the objects are visible. Follow the target installation's reload or restart requirements. Prior validation reported fields available without a restart. Requirements can differ by deployment.

In a typical distributed search deployment the search heads distribute applicable knowledge objects. This configuration alone requires no separate installation on dedicated heavy forwarders or indexers. A deployment server may store the package for controlled distribution.

## Validate

Replace `YOUR_KERIO_INDEX` with the target index. For a comparison, replace both relative time bounds with the same fixed start and end times in every run. The sample window moves each hour.

```spl
index=YOUR_KERIO_INDEX sourcetype=kerio:syslog earliest=-24h@h latest=@h
| eval message_family=case(
    match(_raw,"Last message repeated"),"Repeated Message",
    match(_raw,"\"[A-Z]+\\s+\\S+\\s+HTTP/[0-9.]+\""),"Web Proxy",
    true(),"Other")
| stats count AS total
    count(src) AS with_src
    count(user) AS with_user
    count(url) AS with_url
    count(http_method) AS with_method
    count(kerio_status_raw) AS with_status
    count(kerio_bytes_raw) AS with_bytes
    count(eval(kerio_status_raw="0")) AS zero_status
    values(http_method) AS methods
    BY message_family
| eval coverage=round(100*with_url/total,2)
```

The last column reports URL coverage only. Review each count separately. For the supported Web Proxy format, expect the client, target, method, raw status and raw byte fields on every matching event. User counts can be lower. Review other message families separately. A repeated-message notice should have no new Kerio captures.

If standard fields already exist, inspect the native values alongside them. Check for an existing non-null user that should survive, and verify that unrelated events retain their prior fields.

```spl
index=YOUR_KERIO_INDEX sourcetype=kerio:syslog earliest=-24h@h latest=@h
| table _time kerio_src src kerio_user_raw user kerio_http_method http_method kerio_url url kerio_http_version kerio_status_raw kerio_bytes_raw
```

For configuration conflicts, inspect the effective stanza on the search head. Adjust the installation path as needed.

```bash
/opt/splunk/bin/splunk btool props list 'kerio:syslog' --debug
```

## Roll back

Disable or remove only `TA-kerio` through the same app-management workflow, or restore the previous version and overrides. For a cluster use the deployer. Reload or restart if required. Repeat a fresh search over the same fixed window and confirm the removed objects are inactive or the previous configuration is restored. Leave indexed data, routing and other apps unchanged.

## Troubleshooting

- **No fields** — Confirm the sourcetype, search context and effective stanza. Compare the payload after the syslog header with the example above.
- **Unexpected values** — Compare the seven native captures with fields populated by other knowledge objects. A raw dash is a valid unknown identity or missing byte value.
- **Reporting a problem** — Use a synthetic event, expected fields, actual fields and the installed versions. Remove real usernames, addresses, tokens and URL query strings before sharing. Access to proxy events may reveal sensitive browsing history.

## Test and build

Use Python 3.9 or later and Bash from the repository root. The source repository contains the tests and packaging scripts. They use the Python standard library. The package includes this README and the license alongside the app files. If your Python 3 executable is named `python`, use that command for tests and set `PYTHON=python` for the build.

```bash
python3 -B -m unittest discover -s tests -v
bash scripts/package.sh
(cd dist && sha256sum -c TA-kerio-1.0.1.tar.gz.sha256)
```

With Splunk AppInspect on PATH, run `bash scripts/inspect.sh` to rebuild and run both the full and Cloud checks. Inspect the JSON reports in `dist/` for warnings and skipped checks.

The offline tests read the actual pattern from `default/props.conf` inside the app and translate only the named-group syntax in memory for Python. Six synthetic cases cover CONNECT, zero status, POST, missing bytes, a repeat notice and a diagnostic. The tests check exact directives and model the intended standard field values. Only a Splunk search can validate runtime extraction, alias evaluation, permissions and interactions with existing knowledge objects.

Build from a clean checkout. The script runs the suite and rejects extra files or links inside the app. It writes the archive and checksum under ignored `dist/`. The USTAR entries have fixed order, zero timestamps, numeric owner and group 0, directory mode 0755 and file mode 0644. The gzip header omits the filename and uses time zero. Use the same Python and zlib versions for byte-for-byte comparisons across builds. The verification example needs a compatible `sha256sum` utility.

## Licensing

This version is licensed under the Apache License, Version 2.0 (SPDX: Apache-2.0). See [LICENSE](LICENSE) for the full terms. Kerio Control and Splunk are trademarks of their respective owners. Use of these names identifies the products this add-on works with.
