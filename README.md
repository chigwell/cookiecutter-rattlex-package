# Cookiecutter for Rattlex packages

Generate a Rattlex library with a contract, an AnTT proof, two unit tests and a separate application that consumes the library through [rpack](https://github.com/chigwell/rpack). The generated project includes GitHub Actions for checking pull requests and publishing source releases from version tags.

## Create a package

Run Cookiecutter to render your package. GitHub’s **Use this template** button copies the generator itself.

Use Python 3.11+ and [Cookiecutter](https://github.com/cookiecutter/cookiecutter). In a fresh parent directory run the following commands. Replace `your-account` with your GitHub login or organization.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install cookiecutter==2.6.0
cookiecutter --no-input gh:chigwell/cookiecutter-rattlex-package \
    project_slug=example_math github_owner=your-account
cd example_math
```

Omit `--no-input` to use interactive prompts. Use `--checkout` with a reviewed template commit for repeatable generation.

| Input | Default | Purpose |
| --- | --- | --- |
| `project_slug` | `example_math` | Output directory, GitHub repository, rpack module and library target. Use lowercase letters, digits and underscores, starting with a letter. |
| `github_owner` | `your-account` | GitHub user or organization in the generated install instructions |
| `version` | `0.1.0` | Initial package version in X.Y.Z form |
| `license` | `MIT` | License of the generated library, either MIT or Apache-2.0 |

Keep Cookiecutter hooks enabled. The hooks validate inputs and compute the consumer's lock from the rendered module, entirely offline. Generation leaves Git initialization and publishing to you. Review the selected license before distributing your package.

## Check the result

Rendering works without the compiler. Building requires Linux x86-64 with AVX2, Python 3.11+, Bash, Git, GCC, curl, tar and GNU coreutils. Plan for 16 GiB of RAM, around 10 GB of disk and a network connection for the first build.

```bash
bash scripts/bootstrap.sh
bash scripts/check.sh
```

The compiler installation goes in `../rattlex`. Choose a parent directory where this sibling is absent or already contains the matching release. Bootstrap installs Bazel and rpack under `target/tools/bin` in the generated project. It leaves global tools alone.

| File or directory | What to change |
| --- | --- |
| `src/lib.rt`, `src/tests.rt` | Replace `smaller` and its examples with your API and tests |
| `specs/Lib.antt`, `proofs/Lib.antt` | Define what the API promises and prove the implementation satisfies it |
| `rattle.toml`, `BUILD.bazel` | Add modules with `rpack add` and their target labels to `deps` |
| `examples/consumer/` | Exercise the public API in an independent Bazel module |
| `.github/workflows/package.yml` | Check the library and verify installation from a public tag before publishing a GitHub release |

Both Bazel projects include their own rpack and Bazel locks. The generated README covers dependency upgrades, lock regeneration, proof debugging and releases. [Rattlex v0.0.1](https://github.com/chigwell/rattlex/releases/tag/v0.0.1) is a research preview. Build only trusted packages.

## Test the template

With Cookiecutter on PATH, run these checks from this repository.

```bash
python3 -m unittest discover -s tests -v
cookiecutter --no-input --default-config --output-dir /tmp .
```

The tests render both license options, compare repeated generations, check the two modules and reject invalid inputs. CI also bootstraps the default project and runs its full checks.
