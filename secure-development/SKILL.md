---
name: secure-development
description: Incorporate defensive security requirements, secure coding controls and read-only review throughout ordinary development.
---

# Secure development

Start with the project's actual data, roles, and trust boundaries. For a
small change, review the controls it touches. For a new web app or API, map
applicable requirements from [OWASP ASVS](https://asvs.owasp.org/) to the
project's acceptance cases. Record the ASVS version with any requirement ID.

| Boundary | What to verify |
| --- | --- |
| Identity and access | The server enforces role, ownership and tenant boundaries on reads, writes and exports. Include allowed and refused cases in ordinary tests. |
| Inputs and state | Validate at the server, preserve invariants on failure and retry, and verify persisted state for integration claims. |
| Secrets and evidence | Use synthetic data and test accounts. Keep credentials, raw private logs and machine-local state out of briefs, handoffs and commits. Check exported artifacts for unintended disclosure. |
| Dependencies and agents | Review the source, license, version, dependencies, requested tools and install-time actions before adopting an extension, skill or package. Give each agent the smallest tool set its role needs. |
| Environment and destructive actions | Use disposable data and isolated services. Review reset, migration, import and cleanup scripts for a preview, explicit target and confirmation where needed. |

For a change touching these boundaries, give the read-only security reviewer
the exact diff, baseline and applicable controls. Record the evidence, affected
source lines, remediation and any unverified behavior. Use source review and
ordinary defensive tests in approved environments. Record checks that need a
real integration or deployment environment as pending. [NIST SSDF](https://csrc.nist.gov/projects/ssdf)

Use [Trail of Bits' security catalog](https://github.com/trailofbits/skills)
to find defensive review practices for a specific technology. Use
[Cloudflare's platform guides](https://github.com/cloudflare/skills) when the
project actually uses that platform. Review only the relevant source
material when deciding whether a reviewed practice belongs in this workflow.
