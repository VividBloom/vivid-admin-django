# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.0] - 2026-03-02

### Added
- **Bilibili API**: Added new RESTful API endpoints for Bilibili video download.
    - `POST /api/download/bilibili/`: Parse video URL and get download link.
    - `GET /api/download/bilibili/callback/`: Handle OAuth login callback.
- **Login Support**: Implemented Bilibili OAuth login flow to support 1080P+ quality.
- **Security**: Added IP-based rate limiting (10 requests/minute) and `X-Robots-Tag` header.
- **Tests**: Added comprehensive unit tests for the new API endpoints.

## [1.0.0] - 2026-03-01

### Added
- Initial release of the Downloader app.
- Command-line interface `download_bilibili` for downloading videos.
- Support for Wbi signature calculation.
- Support for DASH format video streams (1080P/720P).
- Multi-threaded segmented downloading and breakpoint resumption.
- Automatic merging of audio and video streams using FFmpeg.
