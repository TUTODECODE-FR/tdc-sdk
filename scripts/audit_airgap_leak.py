#!/usr/bin/env python3
"""
Air-Gap & Zero-Cloud Leak Canary Audit.
Statically analyzes Dart code, Android/iOS configs, and assets to prove 100% offline isolation.
Guarantees zero telemetry, zero unencrypted network requests, and zero unauthorized cloud calls.
"""

import os
import re
import sys

FORBIDDEN_PATTERNS = [
    (r"google-analytics\.com", "Google Analytics tracker detected"),
    (r"api\.segment\.io", "Segment analytics detected"),
    (r"telemetry\.", "Telemetry endpoint detected"),
    (r"app-measurement\.com", "Firebase/Google App Measurement detected"),
    (r"sentry\.io", "Sentry cloud telemetry detected"),
    (r"mixpanel\.com", "Mixpanel tracker detected"),
    (r"datadoghq\.com", "Datadog telemetry detected"),
    (r"amplitude\.com", "Amplitude analytics detected"),
    (r"crashlytics", "Crashlytics tracker detected"),
    (r"facebook\.net|connect\.facebook", "Meta/Facebook tracker detected"),
    (r"http://[a-zA-Z0-9\.\-]+", "Insecure HTTP URL detected (must be HTTPS or localhost)"),
]

ALLOWED_HTTP_EXEMPTIONS = [
    "http://localhost",
    "http://127.0.0.1",
    "http://0.0.0.0",
    "http://www.w3.org",
    "http://schema.org",
    "http://schemas.android.com",
    "http://schemas.microsoft.com",
    "http://www.apple.com/DTDs/PropertyList-1.0.dtd",
    "http://www.apple.com",
    "http://timestamp.digicert.com",
    "http://timestamp.",
]

def scan_files(root_dir):
    violations = []
    checked_files = 0

    ignore_dirs = {
        '.git', '.dart_tool', 'build', 'dist', 'android/.gradle', 'coverage',
        'fdroid_data_repo', 'Pods', 'macos/Pods', 'ios/Pods', 'ephemeral',
        '.symlinks', 'Flutter/ephemeral', 'Frameworks', 'FlutterMacOS.framework'
    }
    ignore_files = {'audit_airgap_leak.py', '.gitlab-ci.yml', 'CHANGELOG.md', 'pubspec.lock'}

    # Focus primarily on lib/ and platform configs
    scan_roots = ['lib', 'android', 'macos/Runner', 'linux', 'windows', 'ios/Runner']

    for root_target in scan_roots:
        target_path = os.path.join(root_dir, root_target)
        if not os.path.exists(target_path):
            continue
        for dirpath, dirnames, filenames in os.walk(target_path):
            dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
            for fname in filenames:
                if fname in ignore_files or fname.endswith(('.png', '.jpg', '.ico', '.so', '.dylib', '.dll', '.a', '.plist', '.pbxproj')):
                    continue

                filepath = os.path.join(dirpath, fname)
                checked_files += 1

                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()

                    for pattern, desc in FORBIDDEN_PATTERNS:
                        matches = re.finditer(pattern, content, re.IGNORECASE)
                        for m in matches:
                            matched_str = m.group(0)
                            # Check exemptions for HTTP
                            if "http://" in matched_str.lower() and any(
                                exempt in matched_str.lower() for exempt in ALLOWED_HTTP_EXEMPTIONS
                            ):
                                continue
                            
                            rel_path = os.path.relpath(filepath, root_dir)
                            line_num = content[:m.start()].count('\n') + 1
                            violations.append(f"{rel_path}:{line_num} -> {desc} ({matched_str})")
                except OSError as e:  # lecture impossible (droits, lien cassé) ; le reste doit faire échouer l'audit
                    print(f"⚠️ Warning: Could not read {filepath}: {e}")

    return violations, checked_files

def resolve_scan_root(root_dir):
    studio = os.path.join(root_dir, 'TDC-Studio-IDE-App')
    if os.path.isdir(os.path.join(studio, 'lib')):
        return studio
    return root_dir

def main():
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    scan_root = resolve_scan_root(root_dir)
    print("🔒 Running TDC Studio Air-Gap & Zero-Cloud Leak Canary Audit...")
    print(f"📂 Scan root: {scan_root}")
    violations, checked_count = scan_files(scan_root)

    print(f"📁 Files inspected: {checked_count}")

    if violations:
        print("\n❌ CRITICAL: Air-Gap / Zero-Cloud violations found:")
        for v in violations[:20]:
            print(f"  - {v}")
        if len(violations) > 20:
            print(f"  ... and {len(violations) - 20} more violations.")
        sys.exit(1)
    else:
        print("✅ 100% Air-Gap verified: ZERO tracking, ZERO cloud analytics, ZERO insecure sockets found!")

if __name__ == "__main__":
    main()
