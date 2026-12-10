#!/usr/bin/env python3
"""Sign the four release files in the local draft bundle with an existing GPG key."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile


def sign(archive, fingerprint):
    unsigned_suffix = "-unsigned.zip"
    if not archive.name.endswith(unsigned_suffix):
        raise ValueError("Choose the -unsigned.zip bundle from build.py")
    if not re.fullmatch(r"[a-fA-F0-9]{40}", fingerprint):
        raise ValueError("Provide the full 40-character fingerprint of the signing key")
    destination = archive.with_name(archive.name[:-len(unsigned_suffix)] + "-signed.zip")
    if destination.exists():
        raise FileExistsError(destination)

    with zipfile.ZipFile(archive) as source, tempfile.TemporaryDirectory(dir=archive.parent) as temp:
        work = Path(temp)
        originals = {name: source.read(name) for name in source.namelist()}
        signed_files = [name for name in originals if name.endswith((".jar", ".pom"))]
        if len(signed_files) != 4 or len(originals) != 12:
            raise ValueError("The unsigned bundle must hold a POM, three JARs and their checksums")
        for name in signed_files:
            for algorithm in ("md5", "sha1"):
                expected = hashlib.new(algorithm, originals[name]).hexdigest().encode("ascii")
                if originals.get(f"{name}.{algorithm}") != expected:
                    raise ValueError(f"{algorithm} checksum did not match for {name}")

        with zipfile.ZipFile(work / "signed.zip", "w", zipfile.ZIP_DEFLATED) as result:
            for name, material in originals.items():
                result.writestr(name, material)
            for position, name in enumerate(signed_files):
                artifact = work / str(position)
                signature = artifact.with_suffix(".asc")
                artifact.write_bytes(originals[name])
                subprocess.run([
                    "gpg", "--local-user", fingerprint + "!", "--armor", "--detach-sign",
                    "--output", signature, artifact,
                ], check=True)
                subprocess.run(["gpg", "--verify", signature, artifact], check=True)
                result.writestr(name + ".asc", signature.read_bytes())

        # A concurrent signing run cannot replace a bundle that has already been created.
        os.link(work / "signed.zip", destination)
    print(f"Signed bundle: {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--key", required=True, help="fingerprint of the existing GPG signing key")
    args = parser.parse_args()
    sign(args.archive.resolve(), args.key)
