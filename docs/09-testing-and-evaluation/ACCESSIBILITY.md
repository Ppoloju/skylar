# Accessibility Audit

The React UI has not been audited for accessibility. This document lists the minimum checks.

## Minimum checks

- All interactive elements are reachable by keyboard (Tab, Enter, Space, Escape).
- Focus is visible on every focusable element.
- Form inputs have labels.
- Images and icons have alt text or aria-label.
- Color contrast meets WCAG AA for text.
- Screen reader announces dynamic content (chat messages, approvals, errors).
- Modals trap focus and restore it on close.

## Tools

- Lighthouse accessibility audit.
- axe DevTools.
- Manual keyboard-only walkthrough.

## Status

Not started. Record findings here when the audit runs.