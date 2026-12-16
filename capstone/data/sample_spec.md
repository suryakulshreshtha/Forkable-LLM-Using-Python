# Acorn Desk - Product Requirements (sample)

Acorn Desk is a made-up help-desk application used for practice.

## REQ-001 Sign in
A user signs in with an email address and password. Passwords must be at least 12 characters long.

## REQ-002 Account lockout
After 5 failed sign-in attempts in a row, the account is locked for 15 minutes.

## REQ-003 Password reset
A password reset link is sent by email and expires after 30 minutes. A link can be used only once.

## REQ-004 Ticket creation
A ticket needs a title of 5 to 120 characters and a description. New tickets start with status Open.

## REQ-005 Attachments
A ticket accepts up to 3 attachments. Each file must be 10 MB or smaller. Allowed types are PNG, JPG and PDF.

## REQ-006 Priority and response time
Priority is Low, Medium or High. A High ticket must receive a first reply within 4 hours.

## REQ-007 Closing tickets
A ticket that stays in Resolved for 7 days is closed automatically. A closed ticket cannot be reopened.

## REQ-008 Audit trail
Every status change records who made it and when. Audit records are kept for 365 days.
