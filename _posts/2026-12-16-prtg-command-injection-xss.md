---
title: "OS Command Injection and Reflected Cross-site Scripting in PRTG Network Monitor"
date: 2026-12-16 20:00:00 +0800
categories: [Advisory, PRTG]
tags: [command-injection, xss, prtg]
media_subpath: /assets/img/posts/prtg-command-injection-xss
description: Two vulnerabilities in PRTG Network Monitor. One runs commands as SYSTEM, and the other runs JavaScript in a logged-in user's session.
---

- **Title**: OS Command Injection via the Execute Program parameter; Reflected Cross-site Scripting via
  the table filter parameter
- **Advisory ID**: NBS-2026-0006 (command injection), NBS-2026-0007 (cross-site scripting)
- **Product**: Paessler PRTG Network Monitor
- **Affected Version**: 26.2.116.1542 to 26.3.122.1665
- **Fixed Version**: 26.4.126.1836
- **CVE ID**: Not assigned yet
- **CVSS v4.0**: 7.2 (High) for the command injection, 8.6 (High) for the cross-site scripting
- **Author**: AdninAli, Muhammad Shariff (NetbyteSEC)

## Product Description

PRTG Network Monitor is a commercial network monitoring product for Windows. IT teams use it to watch
their devices, servers and services from a web interface.

Source: <https://www.paessler.com/prtg>

## Vulnerability Overview

We reported two vulnerabilities in PRTG Network Monitor to Paessler:

- **OS command injection**: an administrator who can edit notification templates can run commands on
  the PRTG server as `NT AUTHORITY\SYSTEM`, the highest level of access on Windows.
- **Reflected cross-site scripting**: a crafted link can run JavaScript in the session of a logged-in
  user. It runs when the user moves the mouse over the table on the page.

Both are fixed in PRTG 26.4.126.1836, which we tested again ourselves.

![PRTG welcome page with version 26.3.122.1665+ shown in the footer](01-version.png){: width="2000" height="1209" }
_Figure 1: The affected version as installed_

## Technical Details

### OS command injection

A PRTG notification can run a script, and the administrator can type a parameter for it. PRTG puts that
parameter into a PowerShell command. It escapes special characters such as pipes, but it does not escape
a line break. Anything after a line break runs as a second command.

### Reflected cross-site scripting

The page `/controls/table.htm` places the `filters` value from the URL into the page without encoding
it. PRTG tries to block attacks with a list of known JavaScript event names. Names that are not on the
list still work.

CVE-2025-67834 was reported earlier for the same parameter, and the list was added as its fix.

## Proof of Concept

### OS command injection

We used the following parameter in an Execute Program notification. The second line writes the current
account name to a file:

```text
[%sitename] %device
Start-Process whoami -RedirectStandardOutput 'C:\Users\Public\poc.txt' -NoNewWindow -Wait
```

The web form only accepts one line, so the line break is sent directly in the request as `%0A`:

![Burp Suite: the request with the line break sent as %0A, accepted with 200 OK](02-request.png){: width="1600" height="480" }
_Figure 2: PRTG accepts the parameter with the line break_

When the notification runs, the file is created on the server and shows the account in use:

![Notepad showing nt authority\system in poc.txt](03-system.png){: width="720" height="170" }
_Figure 3: The command runs as NT AUTHORITY\SYSTEM_

### Reflected cross-site scripting

The script in the crafted link reads a PRTG page as the logged-in user and shows its content:

![Browser alert on the PRTG table page showing the content of the welcome page and version 26.3.122.1665](04-xss.png){: width="3584" height="1084" }
_Figure 4: The script runs in the logged-in user's session_

With an administrator's session, the attacker can change settings across the whole PRTG installation.

## Detection

- **OS command injection**: the line break is stored in `PRTG Configuration.dat`, but the web interface
  does not show it. A PowerShell script that checks for it is available in the
  [NetbyteSEC advisory](https://notes.netbytesec.com/2026/12/os-command-injection-via-execute.html).
- **Reflected cross-site scripting**: look in the web server or proxy logs for requests to `table.htm`
  with an event name in the `filters` value:

```bash
grep -Ei 'table\.htm.*filters=.*on[a-z]+(%3D|=)' access.log
```

## Mitigation

At this time, both vulnerabilities have been addressed in PRTG Network Monitor 26.4.126.1836. Users are
advised to upgrade to that version or newer.

Until the upgrade is possible, give notification template rights only to people who are trusted with
full access to the server, and allow access to the PRTG web interface only from trusted networks.

## Conclusion

In both cases, PRTG blocked the inputs it knew about and missed the ones it did not. On a monitoring
server, either issue can lead to full control of the PRTG installation.

## Vendor Contact Timeline

- 2026-07-29: Reported the cross-site scripting to Paessler
- 2026-07-31: Reported the command injection to Paessler
- 2026-12-07: Tested 26.4.126.1836 and confirmed both issues are fixed
- 2026-12-16: Advisory published on the NetbyteSEC blog

## References

- <https://notes.netbytesec.com/2026/12/os-command-injection-via-execute.html>
- <https://www.paessler.com/prtg/history/stable>
- <https://www.cve.org/CVERecord?id=CVE-2025-67834>
