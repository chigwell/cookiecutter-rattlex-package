"""Validate names before substituting them into source, paths and manifests."""
import json
import re
import sys

# tojson escapes quotes and line breaks before Cookiecutter runs this Python file.
slug, owner, version = json.loads(
    r'''{{ [cookiecutter.project_slug, cookiecutter.github_owner, cookiecutter.version] | tojson }}'''
)

# The folder expression already confines output to a single identifier. Cookiecutter
# creates that directory before calling this hook.
if not re.fullmatch("[a-z][a-z0-9_]*", slug):
    sys.exit("project_slug must start with a lowercase letter and use only a-z, 0-9 and _.")

reserved = set("""
    abstract as async await become box break const continue crate do dyn else ensures
    enum extern false final fn for gen ghost if impl in let loop macro match mod move
    mut override priv pub ref requires return self static struct super trait true try
    type typeof unsafe unsized use virtual where while yield
    access alloc consumer core global heap os rattle rattlex std
""".split())
if slug in reserved:
    sys.exit(f"Choose another project_slug. {slug!r} is a keyword or a reserved crate name.")
if not re.fullmatch("[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", owner):
    sys.exit("github_owner must be a GitHub username or organization name.")
if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
    sys.exit("version must have the form X.Y.Z, for example 0.1.0.")
