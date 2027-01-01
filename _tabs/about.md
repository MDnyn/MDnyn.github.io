---
# the default layout is 'page'
icon: fas fa-info-circle
order: 4
---

I'm Adnin Ali, a penetration tester at [NetbyteSEC](https://www.netbytesec.com). I work mostly on web
applications and APIs, with mobile and red team engagements alongside. I also look for vulnerabilities
in software that companies use every day, and report them to the vendor. This blog is where those
findings are written up once they are fixed.

I am also studying for a Master of Computing at Universiti Sains Islam Malaysia (USIM), where my
research is on how agencies work together to handle cybercrime.

## Certifications

- Burp Suite Certified Practitioner (BSCP), PortSwigger
- Certified Red Team Operator (CRTO), Zero-Point Security
- Certified Ethical Hacker (CEH), EC-Council

## Education

- Master of Computing, Universiti Sains Islam Malaysia (USIM), in progress
- Bachelor of Computer Science (Hons), Information Security and Assurance, USIM, 2020 to 2024, First
  Class Honours

## Published CVEs

| CVE | Product | Vulnerability |
|-----|---------|---------------|
| [CVE-2026-142256]({% post_url 2026-12-03-cve-2026-142256-osticket-ticket-unlink-authorization %}) | osTicket | Missing authorization when unlinking tickets |
| [CVE-2026-116219]({% post_url 2026-10-26-cve-2026-116219-dolibarr-backup-command-injection %}) | Dolibarr | OS command injection in the backup tool |
| [CVE-2026-116218]({% post_url 2026-10-26-cve-2026-116218-dolibarr-bankaccount-api-sqli %}) | Dolibarr | SQL injection in the bank accounts REST API |
| [CVE-2026-116217]({% post_url 2026-10-26-cve-2026-116217-rosariosis-menureports-xss %}) | RosarioSIS | Reflected cross-site scripting in the menu reports page |

## Other Findings

These were fixed by the vendor, but have no CVE ID.

| Product | Vulnerability | Reference |
|---------|---------------|-----------|
| GrowthBook | Secrets readable in the audit history | [Credited in the fix](https://github.com/growthbook/growthbook/pull/8208) |
| PRTG Network Monitor | OS command injection and reflected cross-site scripting | [Advisory]({% post_url 2026-12-16-prtg-command-injection-xss %}) |

## Research Paper

Adnin Ali Huddin, Madihah Mohd Saudi and Azuan Ahmad, "Towards Integrated Coordination for Handling
Cyber-Enabled Crime (CEC): A State-of-the-Art Review". Presented at the 6th International Cyber
Resilience Conference (CRC 2026), September 2026. Accepted for publication by IEEE.

## Disclosure

Every advisory here is published after the vendor has released a fix. Proofs of concept run against
local labs only.

## Elsewhere

- LinkedIn: [Adnin Ali](https://www.linkedin.com/in/adnin-ali-039092187/)
- GitHub: [MDnyn](https://github.com/MDnyn)
- Feed: [RSS]({{ '/feed.xml' | relative_url }})
