# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.7.0] - 2026-12-10

### Added
- ed25519 DKIM support on `DomainsApi`
  - `get_ed25519_status(domain)` - Read whether a keypair exists, plus the selector and TXT record to publish
  - `generate_ed25519_keys(domain)` - Generate (or return the existing) keypair, returning `selector` and `record`
- Tests for both ed25519 methods

## [1.6.0] - 2026-12-02

### Added
- `ApiKeysApi` for domain API keys: `get_api_key()`, `create_api_key()`, `update_api_key_scopes()`, `revoke_api_key()`
- User API token management on `UserApi`: `list_api_tokens()`, `create_api_token()`, `update_api_token_scopes()`, `regenerate_api_token()`, `revoke_api_token()`
- `DomainApiKey` and `UserApiToken` models with `has_scope()` / `allows_domain()` helpers
- Permission scope support (`messages:write`, `logs:read`) with `available_scopes` discovery
- Domain allowlists and expiry timestamps for user API tokens
- Tests for `ApiKeysApi` and the `UserApi` token methods

### Changed
- DNS verification responses now include optional `a` and `dmarc` records; MX validation is optional
- DNS verification endpoints may return `503` when the DNS lookup temporarily fails
- Adding a domain may return `409 DomainConflict`

### Note
- `update_api_token_scopes()` raises `ValueError` when neither `scopes` nor `domains` is
  supplied, so an empty body cannot silently leave a token unchanged

## [1.3.0] - 2026-03-29

### Added
- `event_type` filter support for log retrieval
- `tags` filter support for log retrieval
- `get_logs_by_event_type()` method for filtering logs by event type
- `get_logs_by_tags()` method for filtering logs by tags
- Event type validation in LogsApi
- Event type constants in LogEntry model (SMTP_EVENT_QUEUED, SMTP_EVENT_DELIVERED, etc.)
- `subject` filter parameter for log retrieval

## [Unreleased]

### Changed
- **BREAKING**: Updated minimum Python version from 3.8 to 3.9+
- Modernized type hints to use built-in `dict` and `list` instead of `typing.Dict` and `typing.List`
- Updated ruff configuration to use modern `lint` section format
- Improved exception chaining with proper `from` syntax

### Added
- Publishing documentation and version management guide

## [1.0.0] - 2024-10-07

### Added
- Initial release of Kirim.Email SMTP Python SDK
- Full API compatibility with Node.js SDK
- Support for Credentials, Domains, Logs, Messages, and Suppressions APIs
- Async/await support throughout
- Comprehensive test suite (100% pass rate - 53/53 tests)
- Full documentation and examples
- Pydantic models for data validation
- Type hints throughout the codebase
- Async generator support for streaming logs
- Comprehensive exception handling

### Fixed
- All API endpoint mismatches with Node.js SDK
- Credentials API password reset endpoint: `POST /reset` → `PUT /reset-password`
- Domains API auth setup endpoint: `POST /auth` → `POST /setup-auth-domain`
- Domains API mandatory verification: `GET /verify/mandatory` → `POST /verify-mandatory`
- Domains API auth verification: `GET /verify/auth` → `POST /verify-auth-domain`
- Domains API tracklink setup: `POST /tracklink` → `POST /setup-tracklink`
- Domains API tracklink verification: `GET /verify/tracklink` → `POST /verify-tracklink`
- Logs API endpoint paths: `/logs` → `/log` for consistency

### Changed
- Removed 3 extra Python methods that didn't exist in Node.js SDK
- Added missing `get_logs_by_date_range()` method to match Node.js SDK
- Updated all tests to match corrected API endpoints
- Improved error messages and exception handling

### Features
- HTTP client with proper authentication and error handling
- Support for all Kirim.Email SMTP API endpoints
- Streaming support for log retrieval
- Pagination support for list endpoints
- Comprehensive filtering options for logs
- Domain verification and setup workflows
- Credential management with password reset
- Message sending with attachments and templates
- Suppression list management

### Security
- Secure API key handling
- Proper HTTP header management
- Input validation with Pydantic models
- Safe async/await patterns

### Documentation
- Complete API documentation
- Usage examples
- Installation guide
- Publishing and version management guide
- Troubleshooting section

### Testing
- 100% test pass rate (53/53 tests)
- 67% code coverage
- Unit tests for all API classes
- Integration tests for client functionality
- Mock-based testing for external API calls

### Dependencies
- httpx>=0.25.0 for HTTP client functionality
- pydantic>=2.0.0 for data validation
- pytest>=7.0.0 for testing framework
- pytest-asyncio>=0.21.0 for async test support

### Python Support
- Python 3.8+
- Type hints throughout
- Async/await patterns
- Modern Python features

## [Previous Versions]

No previous versions - this is the initial release.