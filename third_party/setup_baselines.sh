#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd -- "$root"

repos=(rc cabeza)
urls=(https://github.com/IanYHWu/rc.git https://github.com/qhjqhj00/cabeza.git)
revisions=(c1ce61e7c027992c2c049cfaa1416a252d92baf4 ac23445a44b6c2eee586ab32f52c8cf98df8f8bf)

if [[ ${1-} == --help && $# == 1 ]]; then
    printf '%s\n' 'Usage: bash third_party/setup_baselines.sh [--register]' \
        'Prepare the pinned checkouts. --register adds them as Git submodules in the parent repository.'
    exit
fi
if (( $# > 1 )) || [[ $# == 1 && $1 != --register ]]; then
    printf 'Usage: bash third_party/setup_baselines.sh [--register]\n' >&2
    exit 2
fi

parent=$(git rev-parse --show-toplevel 2>/dev/null || true)
if [[ ${1-} == --register && $parent != "$root" ]]; then
    printf 'Submodule registration requires Git metadata for %s.\n' "$root" >&2
    exit 1
fi

for index in "${!repos[@]}"; do
    path="third_party/${repos[index]}"
    revision=${revisions[index]}
    url=${urls[index]}
    tracked=
    if [[ $parent == "$root" ]]; then
        tracked=$(git ls-files --stage -- "$path")
    fi

    if [[ $tracked == "160000 $revision "* ]]; then
        git submodule update --init --recursive -- "$path"
    elif [[ -n $tracked ]]; then
        printf '%s already has a different entry in the Git index.\n' "$path" >&2
        exit 1
    elif [[ ! -e $path ]]; then
        git clone --no-checkout -- "$url" "$path"
        git -C "$path" checkout --detach "$revision"
    fi

    if [[ $(git -C "$path" rev-parse --show-toplevel 2>/dev/null) != "$root/$path" ||
          $(git -C "$path" rev-parse HEAD 2>/dev/null) != "$revision" ||
          $(git -C "$path" remote get-url origin 2>/dev/null) != "$url" ]]; then
        printf 'Expected %s at %s (%s). Existing files were preserved.\n' "$url" "$path" "$revision" >&2
        exit 1
    fi
    git -C "$path" submodule update --init --recursive
    printf '%s %s\n' "$path" "$revision"
done

if [[ ${1-} == --register ]]; then
    for index in "${!repos[@]}"; do
        path="third_party/${repos[index]}"
        if [[ -z $(git ls-files --stage -- "$path") ]]; then
            git submodule add -- "${urls[index]}" "$path"
        fi
    done
fi
