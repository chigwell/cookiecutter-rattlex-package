# {{ cookiecutter.project_slug }}

A [Rattlex](https://github.com/chigwell/rattlex) library with a worked example of a total function. `smaller(x, y)` returns the minimum of two unsigned bytes.

```rattlex
use {{ cookiecutter.project_slug }}::smaller;

fn main() {
    assert!(smaller(42, 7) == 7);
}
```

## Build from a clean checkout

Use x86-64 Linux with AVX2, Bash, Python 3.11+, Git, curl, tar, GNU coreutils and GCC. Allow 16 GiB RAM, around 10 GB of disk and network access on the first build. Run these commands in the project root.

```bash
bash scripts/bootstrap.sh
bash scripts/check.sh
```

Bootstrap downloads [Rattlex v0.0.1](https://github.com/chigwell/rattlex/releases/tag/v0.0.1) to `../rattlex`. It preserves an existing directory and checks the compiler digest and key release files. It installs Bazel 9.3.1 and [rpack 0.2.0](https://github.com/chigwell/rpack) under `target/tools/bin`. Both project roots point to the inner `rattlex/rattlex` Bazel module.

The check script validates both rpack locks, builds the library, executes the unit tests and runs a standalone consumer. Its final output should include `smaller(42, 7) = 7`. The first run checks the standard library and can take several minutes. The script shares a disk cache under `target/bazel-cache` across its two Bazel roots. Keep this cache private to trusted builds.

## Work on the library

The [contract](src/lib.rt) requires the return value to equal the [mathematical minimum](specs/Lib.antt). The [AnTT proof](proofs/Lib.antt) checks both branches. The [tests](src/tests.rt) cover equal arguments and both orderings of the smallest and largest bytes.

```bash
export PATH="$PWD/target/tools/bin:$PATH"
bazel run //:{{ cookiecutter.project_slug }}.dev
bazel build --lockfile_mode=error //:{{ cookiecutter.project_slug }}
bazel test --lockfile_mode=error --test_output=errors //:{{ cookiecutter.project_slug }}_test
(cd examples/consumer && bazel run --lockfile_mode=error //:consumer)
```

Use `.dev` for feedback on open proof goals. Run the regular build for a proof check. For a quick experiment, swap the return values in `smaller`, keep the contract intact and confirm the build fails. Restore the function before continuing.

Rattlex is a research preview. Review its [assumptions and limitations](https://github.com/chigwell/rattlex/blob/v0.0.1/rattlex/docs/THREAT_MODEL.md) and only build code from trusted sources.

## Use this package

The [consumer](examples/consumer) has its own `rattle.toml` and `MODULE.bazel`. It imports the local library with `path = "../.."`. Once the public tag exists, other projects can install the released source from their own rpack root.

```bash
rpack add {{ cookiecutter.project_slug }} --git https://github.com/{{ cookiecutter.github_owner }}/{{ cookiecutter.project_slug }}.git --tag v{{ cookiecutter.version }}
rpack tree
```

Add `"@{{ cookiecutter.project_slug }}//:{{ cookiecutter.project_slug }}"` to the importing target's `deps` in `BUILD.bazel`. Rpack manages Bazel modules. Each target still needs explicit labels for its direct imports.

## Add and update dependencies

Try version selection with a public Bazel module. This exercise only inspects the dependency graph and removes the temporary dependency before a build.

```bash
rpack add bazel_skylib --git https://github.com/bazelbuild/bazel-skylib.git --version '^1.2.3'
rpack tree
(cd examples/consumer && rpack install && rpack tree)
rpack remove bazel_skylib
(cd examples/consumer && rpack install)
```

The consumer should show `bazel_skylib` below `{{ cookiecutter.project_slug }}`. The range accepts stable releases from 1.2.3 up to, but excluding, 2.0.0. Substitute a Rattlex library's module name and URL to add it to your project. Use `rpack update` when you want to resolve again. Check the selected commits in both roots before building. To publish the package, use Git dependencies in its library manifest. Local paths are for development.

When dependencies or the package version change, refresh both sets of locks.

```bash
rpack install
bazel build --lockfile_mode=update //:{{ cookiecutter.project_slug }}
bazel test --lockfile_mode=update //:{{ cookiecutter.project_slug }}_test
(cd examples/consumer && rpack install && bazel run --lockfile_mode=update //:consumer)
bash scripts/check.sh
```

Commit the updated `rattle.toml`, `rattle.lock`, `MODULE.bazel` and `MODULE.bazel.lock` files. A clean `rpack check` only confirms agreement of dependency metadata. The source is checked by Bazel and Rattlex.

## Release

1. Keep the version in the root `rattle.toml` and the first line of `MODULE.bazel` in sync. Update the install example, regenerate locks and push the verified commit.
2. Push a matching tag, for example `git tag v{{ cookiecutter.version }} && git push origin v{{ cookiecutter.version }}` for the initial version.
3. The [workflow](.github/workflows/package.yml) repeats the checks and installs the actual public Git tag into an independent project. The tag must resolve to the checkout's commit. Only then does a separate job create a GitHub source release. The pushed Git tag itself is visible immediately.

Follow the [Rattlex guide](https://github.com/chigwell/rattlex/blob/v0.0.1/rattlex/docs/GUIDE.md) when extending the example.

## License

[{{ cookiecutter.license }}](LICENSE)
