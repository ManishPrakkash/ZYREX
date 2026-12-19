# Governance

Audio Engine is a self-hosted species identification service built on Perch 2.0.
It is open source under the license in [LICENSE](LICENSE). This document
describes the project's default decision-making process.

## Roles

- **Maintainers:** People designated by the repository owner review and merge
  pull requests, handle security reports, cut releases and set the roadmap.
- **Contributors:** anyone who opens an issue, reviews changes, improves documentation or submits a pull request.
- **Committers:** contributors who have made sustained, high-quality contributions can be invited to get merge rights for one or more areas.

## How decisions are made

- Day-to-day changes are decided in pull requests. A change needs one approving review from a maintainer or committer, plus passing CI where CI exists.
- Larger changes, such as a model or classifier change, a breaking API change, or a change to how uploaded audio is retained, start as a GitHub issue labelled `proposal`. It stays open for at least 7 days so users can comment before work is merged.
- The maintainers make the final call when consensus is not reached and record
  the reasoning in the issue.

## Security decisions

Security issues follow [SECURITY.md](SECURITY.md). Security fixes may be merged without the 7-day comment period.

## Releases

Releases follow semantic versioning. Each release is tagged on GitHub with a changelog entry for every change that users will notice.

## Becoming a committer

A contributor can be nominated by a maintainer or existing committer after
several merged contributions and constructive reviews. Committers who are
inactive for 12 months may move to emeritus status, which can be reversed on
request.

## Changing this document

Changes to this document follow the proposal process above.
