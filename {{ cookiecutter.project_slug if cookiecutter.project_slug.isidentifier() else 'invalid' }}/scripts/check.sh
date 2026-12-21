#!/usr/bin/env bash
# Validate both projects before asking Bazel to build anything.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/target/tools/bin:$PATH"
for project in . examples/consumer; do
    (cd "$project" && rpack check && rpack install --locked && rpack tree)
done

# Reuse trusted compiler outputs between the two independent Bazel roots.
cache="$PWD/target/bazel-cache"
run_bazel() {
    local action=$1
    shift
    bazel --batch --host_jvm_args=-Xmx1536m "$action" --jobs="${RATTLEX_JOBS:-2}" \
        --disk_cache="$cache" --lockfile_mode=error "$@"
}
run_bazel build //:{{ cookiecutter.project_slug }}
run_bazel test --test_output=errors //:{{ cookiecutter.project_slug }}_test
cd examples/consumer
run_bazel run //:consumer
