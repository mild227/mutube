"""Publish only a verified WinZip AES-256 archive."""
import hashlib
import os
from pathlib import Path

import pyzipper

password = os.environ.pop('ZIP_PASSWORD', '').encode()
if len(password) < 20:
    raise SystemExit('Missing or short ZIP_PASSWORD')
source = Path('mutube.ipa')
archive = 'mutube-aes.zip'
with pyzipper.AESZipFile(archive, 'x', compression=pyzipper.ZIP_STORED) as out:
    out.setpassword(password)
    out.setencryption(pyzipper.WZ_AES, nbits=256)
    out.write(source, source.name)

with pyzipper.AESZipFile(archive) as check:
    member, = check.infolist()
    if member.filename != source.name or not member.flag_bits & 1 or member.wz_aes_strength != 3:
        raise SystemExit('Archive encryption check failed')
    with check.open(member, pwd=password) as decoded, source.open('rb') as original:
        if hashlib.file_digest(decoded, 'sha256').digest() != hashlib.file_digest(original, 'sha256').digest():
            raise SystemExit('Archive verification failed')
