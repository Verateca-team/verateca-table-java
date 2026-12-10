#!/usr/bin/env python3
"""Build and check the library, then assemble an unsigned Maven Central bundle."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parent
RELEASE_DATE = "2026-12-10T00:00:00Z"
MAVEN_XML = "{http://maven.apache.org/POM/4.0.0}"


def build(jdk, output):
    pom = ET.parse(ROOT / "pom.xml").getroot()
    group, artifact, version = (
        pom.findtext(MAVEN_XML + field) for field in ("groupId", "artifactId", "version")
    )
    release = pom.findtext(f"{MAVEN_XML}properties/{MAVEN_XML}maven.compiler.release")
    basename = f"{artifact}-{version}"
    coordinate_path = Path(*group.split("."), artifact, version)
    main = ROOT / "src/main/java"
    resources = ROOT / "src/main/resources"
    sources = sorted(main.rglob("*.java"))
    checks = sorted((ROOT / "src/test/java").rglob("*.java"))

    def run(tool, *args):
        executable = jdk / "bin" / tool if jdk else tool
        subprocess.run([executable, *args], check=True)

    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        bundle = work / "bundle"
        artifacts = bundle / coordinate_path
        artifacts.mkdir(parents=True)
        classes = work / "classes"
        tests = work / "checks"
        docs = work / "javadoc"
        sources_tree = work / "sources"
        jar = artifacts / f"{basename}.jar"

        run("javac", "--release", release, "-Xlint:all", "-Werror",
            "-encoding", "UTF-8", "-d", classes, *sources)
        shutil.copytree(resources, classes, dirs_exist_ok=True)
        shutil.copytree(main, sources_tree)
        shutil.copytree(resources, sources_tree, dirs_exist_ok=True)
        for folder in (classes, sources_tree):
            licenses = folder / "META-INF"
            licenses.mkdir()
            for name in ("LICENSE.md", "LICENSE-DATA.txt"):
                shutil.copyfile(ROOT / name, licenses / name)

        run("jar", "--create", "--date=" + RELEASE_DATE, "--file", jar, "-C", classes, ".")
        run("javac", "--release", release, "-Xlint:all", "-Werror",
            "-encoding", "UTF-8", "-cp", jar, "-d", tests, *checks)
        run("java", "-cp", os.pathsep.join(map(str, (jar, tests))),
            "com.verateca.table.IngredientIndexCheck")
        run("javadoc", "--release", release, "-encoding", "UTF-8", "-quiet",
            "-notimestamp", "-Werror", "-d", docs, *sources)
        run("jar", "--create", "--date=" + RELEASE_DATE, "--file",
            artifacts / f"{basename}-sources.jar", "-C", sources_tree, ".")
        run("jar", "--create", "--date=" + RELEASE_DATE, "--file",
            artifacts / f"{basename}-javadoc.jar", "-C", docs, ".")
        shutil.copyfile(ROOT / "pom.xml", artifacts / f"{basename}.pom")

        for file in sorted(artifacts.iterdir()):
            material = file.read_bytes()
            for algorithm in ("md5", "sha1"):
                checksum = hashlib.new(algorithm, material).hexdigest()
                file.with_name(f"{file.name}.{algorithm}").write_text(checksum, encoding="ascii")

        archive = work / "unsigned.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
            for file in sorted(artifacts.iterdir()):
                entry = zipfile.ZipInfo(file.relative_to(bundle).as_posix(), (2026, 12, 10, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                entry.external_attr = 0o644 << 16
                zipped.writestr(entry, file.read_bytes())

        artifacts_output = output / "artifacts"
        shutil.copytree(artifacts, artifacts_output, dirs_exist_ok=True)
        shutil.copytree(docs, output / "javadoc", dirs_exist_ok=True)
        bundle_path = output / f"{basename}-unsigned.zip"
        archive.replace(bundle_path)
        print(f"Unsigned bundle: {bundle_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jdk", type=Path, help="directory containing the JDK bin folder")
    parser.add_argument("--output", type=Path, default=ROOT / "target",
                        help="destination for local artifacts")
    options = parser.parse_args()
    build(options.jdk, options.output.resolve())
