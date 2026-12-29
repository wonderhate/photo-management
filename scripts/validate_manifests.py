#!/usr/bin/env python3
"""Validate synthetic capability and backup manifests without network or user data."""
import argparse
import json
import re
import sys
from pathlib import Path

STATUS = {'available', 'degraded', 'unavailable'}
RUNTIMES = {'desktop', 'browser', 'public-showcase'}
DIRECTORY_CATEGORIES = ('required', 'rebuildable', 'excluded', 'external')
REQUIRED_DIRECTORIES = {
    'desktop': {
        'required': {'library.db', 'imports', 'watermark_previews', 'artworks', 'export-records', 'exports', 'ai-studio', 'removed-records', 'documents', 'assets', 'masks'},
        'rebuildable': {'thumbnails', 'previews', 'cache'},
        'excluded': {'recycle', 'qwen-art-key.dpapi'},
        'external': {'originals', 'custom-export-dirs'},
    },
    'browser': {
        'required': {'library.json', 'photos', 'drafts', 'works', 'exports', 'documents', 'assets', 'masks'},
        'rebuildable': {'thumbnails', 'previews', 'cache'},
        'excluded': {'recycle'},
        'external': {'originals', 'custom-export-dirs', 'directory-handles'},
    },
}


def fail(message):
    raise ValueError(message)


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        fail(f'{label} must be a non-empty string')


def string_list(value, label):
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        fail(f'{label} must be a string list')


def capability(value):
    if not isinstance(value, dict) or value.get('schema_version') != 1:
        fail('schema_version must be 1')
    if value.get('version') != 1:
        fail('version must be 1')
    if value.get('runtime') not in RUNTIMES:
        fail('unknown runtime')
    if value.get('storage_mode') not in {'sqlite', 'directory-handle-json', 'static-readonly'}:
        fail('unknown storage_mode')
    if value.get('backend_mode') not in {'local-fastapi', 'in-browser', 'none'}:
        fail('unknown backend_mode')
    for key in ('import_formats', 'export_formats'):
        string_list(value.get(key), key)
    features, items = value.get('features'), value.get('items')
    if not isinstance(features, dict) or not isinstance(items, dict):
        fail('features and items are required objects')
    expected = {
        'desktop': {'semantic': 'available', 'faces': 'available', 'smartAlbums': 'available', 'offlineMaps': 'available'},
        'browser': {'semantic': 'unavailable', 'faces': 'unavailable', 'smartAlbums': 'unavailable', 'offlineMaps': 'unavailable'},
        'public-showcase': {'semantic': 'unavailable', 'faces': 'unavailable', 'smartAlbums': 'unavailable', 'offlineMaps': 'unavailable'},
    }[value['runtime']]
    for key in ('smartAlbums', 'offlineMaps', 'semantic', 'faces', 'watercolor'):
        item = features.get(key)
        if not isinstance(item, dict):
            fail(f'feature {key} must be an object')
        if item.get('status') not in STATUS:
            fail(f'feature {key} has unknown status')
        if key in expected and item['status'] != expected[key]:
            fail(f'feature {key} has invalid runtime status')
        text(item.get('reason_code'), f'feature {key} reason_code')
        message = item.get('message')
        if not isinstance(message, dict):
            fail(f'feature {key} message is required')
        text(message.get('zh'), f'feature {key} message.zh')
        text(message.get('en'), f'feature {key} message.en')
        if item['status'] == 'unavailable' and (
            '支持' in message['zh'] or re.search(r'\b(?:is|are) available\b', message['en'], re.I)
        ):
            fail(f'feature {key} has contradictory unavailable message')
        text(item.get('desktop_alternative'), f'feature {key} desktop_alternative')
        alternative = item.get('in_browser_alternative')
        if not isinstance(alternative, dict):
            fail(f'feature {key} in_browser_alternative is required')
        text(alternative.get('zh'), f'feature {key} in_browser_alternative.zh')
        text(alternative.get('en'), f'feature {key} in_browser_alternative.en')
        if not isinstance(items.get(key), dict) or items[key].get('status') != item['status']:
            fail(f'items.{key} must map feature status')


def directory_contract(value):
    contract = value.get('directory_contract')
    if not isinstance(contract, dict):
        fail('directory_contract is required')
    for category in DIRECTORY_CATEGORIES:
        string_list(contract.get(category), f'directory_contract.{category}')
        missing = REQUIRED_DIRECTORIES[value['runtime']][category] - set(contract[category])
        if missing:
            fail(f'directory_contract.{category} missing: {",".join(sorted(missing))}')


def backup(value):
    if not isinstance(value, dict) or value.get('schema_version') != 1:
        fail('schema_version must be 1')
    if value.get('runtime') not in {'desktop', 'browser'}:
        fail('unknown backup runtime')
    for key in ('app_version', 'created_at', 'external_originals_policy'):
        text(value.get(key), key)
    for key in ('included_categories', 'excluded_categories'):
        string_list(value.get(key), key)
    if value['external_originals_policy'] != 'reference-only-not-copied':
        fail('external_originals_policy must be reference-only-not-copied')
    directory_contract(value)
    if value['runtime'] == 'desktop':
        if value.get('dpapi_excluded') is not True:
            fail('desktop dpapi_excluded must be true')
        if value.get('db_engine') != 'sqlite':
            fail('desktop db_engine must be sqlite')
        string_list(value.get('managed_dirs'), 'desktop managed_dirs')
        expected = REQUIRED_DIRECTORIES['desktop']['required'] - {'library.db'}
        if set(value['managed_dirs']) != expected:
            fail('desktop managed_dirs must match required directory mapping')
    else:
        if value.get('db_engine') != 'library-json':
            fail('browser db_engine must be library-json')
        if value.get('directory_handles_excluded') is not True:
            fail('browser directory_handles_excluded must be true')
        string_list(value.get('storage_permissions'), 'browser storage_permissions')


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('path', type=Path)
    parser.add_argument('--kind', choices=('capability', 'backup'), required=True)
    args = parser.parse_args(argv)
    try:
        value = json.loads(args.path.read_text(encoding='utf-8'))
        (capability if args.kind == 'capability' else backup)(value)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        print(f'INVALID {error}', file=sys.stderr)
        return 1
    print(f'valid {args.kind} manifest: {args.path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
