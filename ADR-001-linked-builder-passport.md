# ADR-001: Link credentials to projects through three small Knowledge Assets

**Status:** Accepted
**Date:** 2026-07-22
**Deciders:** OriginTrail Korea maintainers

## Context

OriginTrail Korea already issues learning credentials as DKG Knowledge Assets. A credential proves that learning occurred, but it does not show what the holder subsequently built, who contributed to a project, or which evidence supports a milestone. Korean builders and companies need a small reference implementation they can understand, fork, query, and adapt without moving private keys into the community bot.

The design must:

- start from an existing certificate UAL;
- avoid publishing Telegram identity, email, phone number, or secrets;
- support both people and organizations;
- work with the current DKG Node Essentials create/get/SPARQL tools;
- keep public/private visibility explicit;
- remain useful without a custom smart contract or central database; and
- avoid duplicate named root entities when the same credential is referenced by many projects.

## Decision

Publish three single-root JSON-LD Knowledge Assets in dependency order:

1. **Builder Passport** — pseudonymous person or organization, skills, and a reference to the certificate UAL.
2. **Project** — `SoftwareSourceCode`, creator reference, repository, license, and the certificate it builds upon.
3. **Milestone** — immutable project evidence containing an evidence URL and SHA-256 digest.

Only the top-level entity in each asset carries content and an `@id`. Cross-asset links are reference-only objects containing `@id`, so a certificate or builder is not redeclared as another owned root.

The generator defaults to `private`. A public bundle requires `public_consent=true`; including a public wallet requires a second `public_wallet_consent=true`. Publishing remains a separate, human-reviewed action through the DKG Node Agent or an authorized MCP client.

## Options Considered

### Option A: Add more fields to the existing certificate KA

| Dimension | Assessment |
|---|---|
| Complexity | Low initially |
| Reuse | Low |
| History | Weak; mutable certificate becomes a project database |
| Privacy | Harder to reason about over time |

**Pros:** One asset and one viewer.
**Cons:** Couples learning credentials to every future project and makes provenance/history unclear.

### Option B: One combined passport + project + milestone KA

| Dimension | Assessment |
|---|---|
| Complexity | Medium |
| Reuse | Medium |
| Queryability | Good for one snapshot |
| Root safety | Higher risk from repeated named nodes |

**Pros:** One publish action.
**Cons:** Repeats identity and project data for every milestone, grows quickly, and is harder to update or reuse.

### Option C: Three linked, single-root KAs

| Dimension | Assessment |
|---|---|
| Complexity | Medium |
| Reuse | High |
| Queryability | High through SPARQL |
| Privacy | Clear per asset |

**Pros:** Composable, independently reviewable, queryable, and safe to reference from future apps or agents.
**Cons:** Requires ordered publishing and saving three UALs.

## Trade-off Analysis

Option C adds two publish operations compared with a monolithic asset, but turns the certificate into reusable infrastructure instead of a terminal badge. It also allows a company to keep a passport private while publishing a project or milestone publicly, provided references and disclosure choices are reviewed.

## Consequences

- A certificate UAL becomes the first link in a verifiable portfolio rather than the final output.
- Builders can add projects and evidence without republishing the credential.
- Companies can query capabilities, projects, and evidence using standard schema.org predicates.
- Public replication is never implied by generation; visibility must be chosen at publish time.
- UALs returned after publication must be recorded in a deployment manifest or product database.
- A future DKG Agent plugin can wrap the same pure builder functions without changing the data model.

## Action Items

1. [x] Publish a standard-library JSON-LD generator and validator.
2. [x] Provide sample input, SPARQL queries, and an interactive viewer.
3. [x] Link the viewer from the post-certificate `/brain` experience.
4. [ ] Publish one non-personal testnet sample through the current DKG Node Agent.
5. [ ] After three real projects, evaluate a Korea Builder discovery plugin or dedicated Context Graph/Paranet.
