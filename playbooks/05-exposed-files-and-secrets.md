# Exposed files and secret response

A successful status for a sensitive path is a prompt to review, not proof that
the response contains sensitive data. AuditCommons does not read or store the
response body for these checks.

## If a file or secret may be exposed

1. Remove the file from the public web root, or restrict the route to the
   people and systems that need it. If the file is tracked in Git, remove it
   from the repository as well.
2. Treat any credential that may have been exposed as compromised. Rotate or
   revoke it, invalidate related sessions or tokens, and check dependent
   services for copies of the credential.
3. Ask the service or repository owner to review access logs for the exposure
   window. Record dates and counts, not secret values or copied response
   contents.
4. Assume repository history, forks, caches, build artifacts, backups, and
   downstream copies may still contain the old value. Deleting a current file
   does not invalidate a credential.
5. Move active secrets to an approved secret manager. Keep only clearly
   fictional examples or documented placeholders in source control.
6. Verify that the path is no longer reachable and that rotated credentials
   no longer work. Review logs again for unexpected use.

Coordinate the response with the system owner. Do not paste secrets into
reports, issues, chat, or this guide.
