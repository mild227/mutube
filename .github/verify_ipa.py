"""Check the main app plist without extracting an IPA to disk."""
import plistlib
import re
import sys
import zipfile


def read_app(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        manifests = [n for n in names if re.fullmatch(r'Payload/[^/]+\.app/Info\.plist', n)]
        if len(manifests) != 1 or archive.testzip() is not None:
            raise ValueError('Expected an intact IPA with one main app')
        name = manifests[0]
        info = plistlib.loads(archive.read(name))
        binary = name.rsplit('/', 1)[0] + '/YouTubeUnstable'
        if names.count(binary) != 1 or not archive.getinfo(binary).file_size:
            raise ValueError('Missing or ambiguous YouTube executable')
        if 'AppleTVOS' not in info.get('CFBundleSupportedPlatforms', []):
            raise ValueError('Expected YouTube for tvOS')
        return name, info


def verify(source, result):
    name, expected = read_app(source)
    expected.pop('UISupportedDevices', None)
    if read_app(result) != (name, expected):
        raise ValueError('UISupportedDevices retained or other plist data changed')
    print('Verified tvOS IPA: UISupportedDevices absent, remaining plist unchanged.')


if __name__ == '__main__':
    try:
        if len(sys.argv) == 2:
            read_app(sys.argv[1])
        else:
            verify(*sys.argv[1:])
    except Exception:
        # Never print arbitrary file metadata in public logs.
        sys.exit('Invalid tvOS IPA or unexpected Info.plist changes.')